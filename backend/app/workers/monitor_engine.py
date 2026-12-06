"""Async background monitoring and auto-booking engine with IP rotation and live log streaming."""

import asyncio
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Set
from sqlalchemy import select
from app.core.security import decrypt_json, decrypt_text
from app.db.models import Account, AppSettings, BookingLog
from app.db.session import AsyncSessionLocal
from app.providers.almunasseq import get_provider_adapter
from app.services.ip_manager import assign_unique_israeli_ip
from app.services.notifier import send_telegram_alert


class MonitorEngine:
    def __init__(self) -> None:
        self._tasks: Dict[int, asyncio.Task] = {}
        self._subscribers: Set[asyncio.Queue] = set()

    def subscribe(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue(maxsize=100)
        self._subscribers.add(q)
        return q

    def unsubscribe(self, q: asyncio.Queue) -> None:
        self._subscribers.discard(q)

    async def _broadcast(self, event: dict) -> None:
        for q in list(self._subscribers):
            if q.full():
                try:
                    q.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            await q.put(event)

    async def log_event(
        self,
        account_id: int | None,
        account_name: str,
        provider: str,
        level: str,
        message: str,
        ip_used: str = "",
    ) -> None:
        async with AsyncSessionLocal() as db:
            entry = BookingLog(
                account_id=account_id,
                account_name=account_name,
                provider=provider,
                level=level,
                message=message,
                ip_used=ip_used,
            )
            db.add(entry)
            await db.commit()
            await db.refresh(entry)
            await self._broadcast({
                "id": entry.id,
                "account_id": account_id,
                "account_name": account_name,
                "provider": provider,
                "level": level,
                "message": message,
                "ip_used": ip_used,
                "created_at": entry.created_at.isoformat(),
            })

    def is_running(self, account_id: int) -> bool:
        task = self._tasks.get(account_id)
        return task is not None and not task.done()

    async def start_account(self, account_id: int) -> None:
        if self.is_running(account_id):
            return
        async with AsyncSessionLocal() as db:
            account = await db.get(Account, account_id)
            if not account:
                return
            account.monitor_enabled = True
            account.monitor_status = "running"
            await db.commit()
            name = account.full_name
            provider = account.provider
            ip_used = account.assigned_ip

        await self.log_event(
            account_id,
            name,
            provider,
            "info",
            f"Started auto-monitor on {provider.upper()} using IL IP {ip_used}",
            ip_used=ip_used,
        )
        self._tasks[account_id] = asyncio.create_task(self._run_loop(account_id))

    async def stop_account(self, account_id: int, status: str = "paused") -> None:
        task = self._tasks.pop(account_id, None)
        if task and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

        async with AsyncSessionLocal() as db:
            account = await db.get(Account, account_id)
            if account:
                account.monitor_enabled = False
                account.monitor_status = status
                await db.commit()
                await self.log_event(
                    account_id,
                    account.full_name,
                    account.provider,
                    "warning",
                    f"Stopped auto-monitor ({status}).",
                    ip_used=account.assigned_ip,
                )

    async def stop_all(self) -> None:
        for account_id in list(self._tasks.keys()):
            await self.stop_account(account_id, status="paused")

    async def run_once(self, account_id: int) -> dict:
        """Execute a single check-and-book cycle for an account."""
        async with AsyncSessionLocal() as db:
            account = await db.get(Account, account_id)
            if not account:
                return {"status": "missing"}

            # Auto-rotate Israeli IP if interval elapsed
            now = datetime.now(timezone.utc)
            if account.last_ip_rotated_at is None or (
                now - account.last_ip_rotated_at >= timedelta(minutes=account.rotate_interval_minutes)
            ):
                new_proxy = await assign_unique_israeli_ip(db, account)
                await db.commit()
                await self.log_event(
                    account.id,
                    account.full_name,
                    account.provider,
                    "info",
                    f"Auto-rotated Israeli IP to 🇮🇱 {new_proxy.ip_address} ({new_proxy.city})",
                    ip_used=new_proxy.ip_address,
                )

            cookies: List[dict] = []
            headers: Dict[str, str] = {}
            if account.encrypted_cookies:
                bundle = decrypt_json(account.encrypted_cookies) or {}
                cookies = bundle.get("cookies", [])
                headers = bundle.get("headers", {})

            proxy_url = decrypt_text(account.proxy_url_encrypted) if account.proxy_url_encrypted else ""
            adapter = get_provider_adapter(account.provider)
            result = await adapter.check_availability(
                center=account.center,
                category=account.category,
                date_from=account.target_date_from,
                date_to=account.target_date_to,
                cookies=cookies,
                headers=headers,
                proxy_url=proxy_url,
            )

            account.last_checked_at = now
            if result.available and result.slots:
                slot = result.slots[0]
                booking = await adapter.book_slot(
                    slot=slot,
                    national_id=account.national_id,
                    full_name=account.full_name,
                    cookies=cookies,
                    headers=headers,
                    proxy_url=proxy_url,
                )
                if booking.success:
                    account.monitor_status = "booked"
                    account.monitor_enabled = False
                    account.booked_slot_info = f"{slot.date} {slot.time} ({booking.confirmation_code})"
                    await db.commit()
                    await self.log_event(
                        account.id,
                        account.full_name,
                        account.provider,
                        "success",
                        f"AUTO-BOOKED: {booking.message} Ref: {booking.confirmation_code}",
                        ip_used=account.assigned_ip,
                    )
                    app_cfg = (await db.execute(select(AppSettings).limit(1))).scalar_one_or_none()
                    if app_cfg and app_cfg.telegram_bot_token_encrypted and app_cfg.telegram_chat_id:
                        token = decrypt_text(app_cfg.telegram_bot_token_encrypted)
                        await send_telegram_alert(
                            token,
                            app_cfg.telegram_chat_id,
                            f"✅ <b>Booked!</b>\nAccount: {account.full_name}\nProvider: {account.provider}\nCenter: {account.center}\nSlot: {account.booked_slot_info}",
                        )
                    return {"status": "booked", "confirmation": booking.confirmation_code}

            await db.commit()
            await self.log_event(
                account.id,
                account.full_name,
                account.provider,
                "info",
                result.message,
                ip_used=account.assigned_ip,
            )
            return {"status": "checked", "message": result.message}

    async def _run_loop(self, account_id: int) -> None:
        try:
            while True:
                outcome = await self.run_once(account_id)
                if outcome.get("status") in ("booked", "missing"):
                    self._tasks.pop(account_id, None)
                    break

                poll_seconds = 30
                async with AsyncSessionLocal() as db:
                    acc = await db.get(Account, account_id)
                    if not acc or not acc.monitor_enabled:
                        break
                    poll_seconds = max(5, acc.poll_interval_seconds)

                await asyncio.sleep(poll_seconds)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            async with AsyncSessionLocal() as db:
                acc = await db.get(Account, account_id)
                if acc:
                    acc.monitor_status = "error"
                    acc.monitor_enabled = False
                    await db.commit()
                    await self.log_event(
                        acc.id,
                        acc.full_name,
                        acc.provider,
                        "error",
                        f"Worker error: {exc}",
                        ip_used=acc.assigned_ip,
                    )
            self._tasks.pop(account_id, None)


monitor_engine = MonitorEngine()
