"""Almunasseq Android App Cookie upload and session verification routes."""

import json
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import decrypt_json, decrypt_text, encrypt_json
from app.db.models import Account
from app.db.session import get_db
from app.providers.almunasseq import get_provider_adapter
from app.schemas.account import CookieUploadPayload
from app.services.cookie_parser import parse_cookies_input
from app.workers.monitor_engine import monitor_engine

router = APIRouter(prefix="/accounts", tags=["Cookies"])


@router.post("/{account_id}/cookies")
async def upload_cookies_json(
    account_id: int,
    payload: CookieUploadPayload,
    db: AsyncSession = Depends(get_db),
):
    acc = await db.get(Account, account_id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    try:
        bundle = parse_cookies_input(payload.raw_content, extra_headers=payload.android_headers)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    acc.encrypted_cookies = encrypt_json(bundle.to_storage_dict())
    acc.cookie_format = bundle.format
    acc.cookie_count = bundle.count
    acc.session_status = "valid"
    await db.commit()

    await monitor_engine.log_event(
        acc.id,
        acc.full_name,
        acc.provider,
        "success",
        f"Uploaded {bundle.count} Almunasseq cookies ({bundle.format.upper()}).",
        ip_used=acc.assigned_ip,
    )
    return {
        "account_id": acc.id,
        "cookie_format": acc.cookie_format,
        "cookie_count": acc.cookie_count,
        "session_status": acc.session_status,
    }


@router.post("/{account_id}/cookies/file")
async def upload_cookies_file(
    account_id: int,
    file: UploadFile = File(...),
    android_headers_json: str = Form(default=""),
    db: AsyncSession = Depends(get_db),
):
    acc = await db.get(Account, account_id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    raw_bytes = await file.read()
    try:
        raw_text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=422, detail="Cookie file must be UTF-8 text.") from exc

    extra_headers = None
    if android_headers_json.strip():
        try:
            extra_headers = json.loads(android_headers_json)
        except json.JSONDecodeError as exc:
            raise HTTPException(status_code=422, detail="Invalid android_headers_json.") from exc

    try:
        bundle = parse_cookies_input(raw_text, extra_headers=extra_headers)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    acc.encrypted_cookies = encrypt_json(bundle.to_storage_dict())
    acc.cookie_format = bundle.format
    acc.cookie_count = bundle.count
    acc.session_status = "valid"
    await db.commit()

    await monitor_engine.log_event(
        acc.id,
        acc.full_name,
        acc.provider,
        "success",
        f"Uploaded cookie file '{file.filename}' ({bundle.count} cookies, {bundle.format}).",
        ip_used=acc.assigned_ip,
    )
    return {
        "account_id": acc.id,
        "filename": file.filename,
        "cookie_format": acc.cookie_format,
        "cookie_count": acc.cookie_count,
        "session_status": acc.session_status,
    }


@router.post("/{account_id}/test-session")
async def test_account_session(account_id: int, db: AsyncSession = Depends(get_db)):
    acc = await db.get(Account, account_id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    cookies = []
    headers = {}
    if acc.encrypted_cookies:
        bundle = decrypt_json(acc.encrypted_cookies) or {}
        cookies = bundle.get("cookies", [])
        headers = bundle.get("headers", {})

    proxy_url = decrypt_text(acc.proxy_url_encrypted) if acc.proxy_url_encrypted else ""
    adapter = get_provider_adapter(acc.provider)
    res = await adapter.verify_session(cookies=cookies, headers=headers, proxy_url=proxy_url)
    acc.session_status = res.status
    await db.commit()

    await monitor_engine.log_event(
        acc.id,
        acc.full_name,
        acc.provider,
        "success" if res.valid else "warning",
        res.message,
        ip_used=acc.assigned_ip,
    )
    return {"valid": res.valid, "status": res.status, "message": res.message}
