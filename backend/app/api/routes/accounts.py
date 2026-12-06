"""Accounts CRUD and unique Israeli IP auto-assignment routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import encrypt_json, encrypt_text
from app.db.models import Account
from app.db.session import get_db
from app.registry.portals import ORIGIN_COUNTRIES, PROVIDERS, validate_selection
from app.schemas.account import AccountCreate, AccountOut, AccountUpdate
from app.services.cookie_parser import parse_cookies_input
from app.services.ip_manager import assign_unique_israeli_ip
from app.workers.monitor_engine import monitor_engine

router = APIRouter(prefix="/accounts", tags=["Accounts"])


def _to_out(acc: Account) -> AccountOut:
    return AccountOut(
        id=acc.id,
        full_name=acc.full_name,
        national_id=acc.national_id,
        phone=acc.phone,
        email=acc.email,
        origin_country=acc.origin_country,
        provider=acc.provider,
        destination_country=acc.destination_country,
        center=acc.center,
        category=acc.category,
        notes=acc.notes,
        cookie_format=acc.cookie_format,
        cookie_count=acc.cookie_count,
        has_cookies=bool(acc.encrypted_cookies),
        session_status=acc.session_status,
        assigned_ip=acc.assigned_ip,
        ip_country_code=acc.ip_country_code,
        ip_city=acc.ip_city,
        rotate_interval_minutes=acc.rotate_interval_minutes,
        last_ip_rotated_at=acc.last_ip_rotated_at,
        monitor_enabled=acc.monitor_enabled,
        monitor_status=acc.monitor_status,
        poll_interval_seconds=acc.poll_interval_seconds,
        target_date_from=acc.target_date_from,
        target_date_to=acc.target_date_to,
        last_checked_at=acc.last_checked_at,
        booked_slot_info=acc.booked_slot_info,
        created_at=acc.created_at,
    )


@router.get("", response_model=List[AccountOut])
async def list_accounts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Account).order_by(Account.id.desc()))
    return [_to_out(acc) for acc in result.scalars().all()]


@router.post("", response_model=AccountOut, status_code=status.HTTP_201_CREATED)
async def create_account(payload: AccountCreate, db: AsyncSession = Depends(get_db)):
    err = validate_selection(payload.origin_country, payload.provider, payload.center, payload.category)
    if err:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=err)

    country_spec = ORIGIN_COUNTRIES[payload.origin_country]
    provider_spec = PROVIDERS[payload.provider]

    auto_notes = payload.notes.strip() or f"{country_spec.notes}\n{provider_spec.notes}".strip()

    encrypted_cookies = ""
    cookie_format = ""
    cookie_count = 0
    session_status = "valid" if payload.provider == "myvisit" else "not_configured"

    if payload.cookies_raw.strip():
        try:
            bundle = parse_cookies_input(payload.cookies_raw)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
        encrypted_cookies = encrypt_json(bundle.to_storage_dict())
        cookie_format = bundle.format
        cookie_count = bundle.count
        session_status = "valid"

    acc = Account(
        full_name=payload.full_name.strip(),
        national_id=payload.national_id.strip(),
        phone=payload.phone.strip(),
        email=payload.email.strip(),
        origin_country=payload.origin_country,
        provider=payload.provider,
        destination_country=country_spec.destination_country,
        center=payload.center,
        category=payload.category,
        notes=auto_notes,
        encrypted_password=encrypt_text(payload.password) if payload.password else "",
        encrypted_cookies=encrypted_cookies,
        cookie_format=cookie_format,
        cookie_count=cookie_count,
        session_status=session_status,
        poll_interval_seconds=payload.poll_interval_seconds,
        rotate_interval_minutes=payload.rotate_interval_minutes,
        target_date_from=payload.target_date_from,
        target_date_to=payload.target_date_to,
        monitor_enabled=False,
        monitor_status="idle",
    )
    db.add(acc)
    await db.flush()

    # Every newly added account gets its own unique Israeli (IL) IP
    await assign_unique_israeli_ip(db, acc)
    await db.commit()
    await db.refresh(acc)

    await monitor_engine.log_event(
        acc.id,
        acc.full_name,
        acc.provider,
        "info",
        f"Added account ({acc.origin_country} -> {acc.provider}) with unique IL IP 🇮🇱 {acc.assigned_ip}",
        ip_used=acc.assigned_ip,
    )

    if payload.monitor_enabled:
        await monitor_engine.start_account(acc.id)
        await db.refresh(acc)

    return _to_out(acc)


@router.patch("/{account_id}", response_model=AccountOut)
async def update_account(account_id: int, payload: AccountUpdate, db: AsyncSession = Depends(get_db)):
    acc = await db.get(Account, account_id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    new_origin = payload.origin_country or acc.origin_country
    new_provider = payload.provider or acc.provider
    new_center = payload.center or acc.center
    new_category = payload.category or acc.category
    err = validate_selection(new_origin, new_provider, new_center, new_category)
    if err:
        raise HTTPException(status_code=422, detail=err)

    for field in ("full_name", "national_id", "phone", "email", "notes", "poll_interval_seconds", "rotate_interval_minutes", "target_date_from", "target_date_to"):
        val = getattr(payload, field)
        if val is not None:
            setattr(acc, field, val)

    acc.origin_country = new_origin
    acc.provider = new_provider
    acc.center = new_center
    acc.category = new_category
    if payload.password is not None:
        acc.encrypted_password = encrypt_text(payload.password) if payload.password else ""

    await db.commit()
    await db.refresh(acc)
    return _to_out(acc)


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(account_id: int, db: AsyncSession = Depends(get_db)):
    acc = await db.get(Account, account_id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    await monitor_engine.stop_account(account_id, status="stopped")
    await db.delete(acc)
    await db.commit()
