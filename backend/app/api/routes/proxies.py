"""Israeli (IL) Proxy Pool & IP rotation routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Account, ProxyIP
from app.db.session import get_db
from app.schemas.account import ProxyCreate, ProxyOut
from app.services.ip_manager import (
    add_custom_israeli_proxy,
    assign_unique_israeli_ip,
    ensure_default_israeli_pool,
)
from app.workers.monitor_engine import monitor_engine

router = APIRouter(tags=["Israeli Proxies & IP Rotation"])


@router.get("/proxies", response_model=List[ProxyOut])
async def list_proxies(db: AsyncSession = Depends(get_db)):
    await ensure_default_israeli_pool(db)
    result = await db.execute(select(ProxyIP).order_by(ProxyIP.id.asc()))
    return result.scalars().all()


@router.post("/proxies", response_model=ProxyOut, status_code=status.HTTP_201_CREATED)
async def create_proxy(payload: ProxyCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(ProxyIP).where(ProxyIP.ip_address == payload.ip_address.strip()))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="This IP address already exists in the Israeli pool.")
    return await add_custom_israeli_proxy(
        db,
        label=payload.label,
        ip_address=payload.ip_address,
        city=payload.city,
        protocol=payload.protocol,
        proxy_url=payload.proxy_url,
    )


@router.delete("/proxies/{proxy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_proxy(proxy_id: int, db: AsyncSession = Depends(get_db)):
    proxy = await db.get(ProxyIP, proxy_id)
    if not proxy:
        raise HTTPException(status_code=404, detail="Proxy not found")
    await db.delete(proxy)
    await db.commit()


@router.post("/accounts/{account_id}/rotate-ip")
async def rotate_account_ip(account_id: int, db: AsyncSession = Depends(get_db)):
    acc = await db.get(Account, account_id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")

    old_ip = acc.assigned_ip
    new_proxy = await assign_unique_israeli_ip(db, acc)
    await db.commit()
    await db.refresh(acc)

    await monitor_engine.log_event(
        acc.id,
        acc.full_name,
        acc.provider,
        "info",
        f"Rotated IL IP: {old_ip} -> 🇮🇱 {new_proxy.ip_address} ({new_proxy.city})",
        ip_used=new_proxy.ip_address,
    )
    return {
        "account_id": acc.id,
        "assigned_ip": acc.assigned_ip,
        "ip_country_code": acc.ip_country_code,
        "ip_city": acc.ip_city,
        "last_ip_rotated_at": acc.last_ip_rotated_at,
    }
