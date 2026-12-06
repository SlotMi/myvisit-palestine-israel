"""Auto-Monitor controls, live SSE log stream, and Telegram/Settings routes."""

import asyncio
import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import encrypt_text
from app.db.models import Account, AppSettings, BookingLog
from app.db.session import get_db
from app.schemas.account import LogOut, TelegramSettingsPayload
from app.workers.monitor_engine import monitor_engine

router = APIRouter(tags=["Monitors & Logs"])


@router.post("/accounts/{account_id}/monitor/start")
async def start_monitor(account_id: int, db: AsyncSession = Depends(get_db)):
    acc = await db.get(Account, account_id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    await monitor_engine.start_account(account_id)
    return {"account_id": account_id, "monitor_status": "running"}


@router.post("/accounts/{account_id}/monitor/stop")
async def stop_monitor(account_id: int, db: AsyncSession = Depends(get_db)):
    acc = await db.get(Account, account_id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    await monitor_engine.stop_account(account_id, status="paused")
    return {"account_id": account_id, "monitor_status": "paused"}


@router.post("/accounts/{account_id}/monitor/check-now")
async def check_now(account_id: int, db: AsyncSession = Depends(get_db)):
    acc = await db.get(Account, account_id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    return await monitor_engine.run_once(account_id)


@router.get("/logs", response_model=List[LogOut])
async def list_logs(limit: int = 80, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(BookingLog).order_by(BookingLog.id.desc()).limit(limit))
    return result.scalars().all()


@router.get("/logs/stream")
async def stream_logs():
    """Server-Sent Events stream for real-time worker logs."""
    queue = monitor_engine.subscribe()

    async def event_generator():
        try:
            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=15.0)
                    yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                except asyncio.TimeoutError:
                    yield ": keepalive\n\n"
        finally:
            monitor_engine.unsubscribe(queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/settings")
async def get_settings(db: AsyncSession = Depends(get_db)):
    cfg = (await db.execute(select(AppSettings).limit(1))).scalar_one_or_none()
    if not cfg:
        return {
            "has_telegram_token": False,
            "telegram_chat_id": "",
            "auto_rotate_ips": True,
            "default_rotate_minutes": 15,
        }
    return {
        "has_telegram_token": bool(cfg.telegram_bot_token_encrypted),
        "telegram_chat_id": cfg.telegram_chat_id,
        "auto_rotate_ips": cfg.auto_rotate_ips,
        "default_rotate_minutes": cfg.default_rotate_minutes,
    }


@router.put("/settings")
async def update_settings(payload: TelegramSettingsPayload, db: AsyncSession = Depends(get_db)):
    cfg = (await db.execute(select(AppSettings).limit(1))).scalar_one_or_none()
    if not cfg:
        cfg = AppSettings(id=1)
        db.add(cfg)
    if payload.telegram_bot_token.strip():
        cfg.telegram_bot_token_encrypted = encrypt_text(payload.telegram_bot_token.strip())
    cfg.telegram_chat_id = payload.telegram_chat_id.strip()
    cfg.auto_rotate_ips = payload.auto_rotate_ips
    cfg.default_rotate_minutes = payload.default_rotate_minutes
    await db.commit()
    return {"saved": True}
