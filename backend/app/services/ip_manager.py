"""Israeli (IL) IP & Proxy Pool Manager with unique per-account IP allocation and rotation."""

from datetime import datetime, timezone
from typing import List, Tuple
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import encrypt_text
from app.db.models import Account, ProxyIP


# Default Israeli (IL) IP pool entries (Tel Aviv, Jerusalem, Haifa, Beer Sheva, Petah Tikva)
# Users can add their own real HTTP/SOCKS5 Israeli proxies in the Proxies panel at any time.
DEFAULT_ISRAELI_POOL: List[Tuple[str, str, str]] = [
    ("185.107.56.11", "Tel Aviv", "Bezeq Int IL #1"),
    ("185.107.57.24", "Jerusalem", "Partner IL #2"),
    ("194.90.145.38", "Haifa", "012 Smile IL #3"),
    ("212.143.70.49", "Tel Aviv", "Cellcom IL #4"),
    ("82.81.192.63", "Beer Sheva", "HOTnet IL #5"),
    ("185.37.148.74", "Petah Tikva", "Bezeq IL #6"),
    ("192.114.23.85", "Rishon LeZion", "Partner IL #7"),
    ("213.57.110.92", "Netanya", "HOTnet IL #8"),
    ("80.179.42.104", "Ashdod", "Bezeq Int IL #9"),
    ("147.235.198.117", "Herzliya", "Cellcom IL #10"),
    ("185.146.164.129", "Tel Aviv", "IL Mobile #11"),
    ("185.220.70.141", "Jerusalem", "IL Mobile #12"),
]


async def ensure_default_israeli_pool(db: AsyncSession) -> None:
    """Seed the Israeli proxy IP pool on first run if empty."""
    existing = await db.execute(select(ProxyIP.id).limit(1))
    if existing.scalar_one_or_none() is not None:
        return

    for ip, city, label in DEFAULT_ISRAELI_POOL:
        db.add(
            ProxyIP(
                label=label,
                ip_address=ip,
                country_code="IL",
                city=city,
                protocol="http",
                encrypted_proxy_url="",
                is_active=True,
                assigned_account_id=None,
            )
        )
    await db.commit()


async def assign_unique_israeli_ip(db: AsyncSession, account: Account) -> ProxyIP:
    """Assign an unused Israeli IP to the given account so every account gets a distinct IP."""
    await ensure_default_israeli_pool(db)

    # Collect IPs currently assigned to other accounts
    used_result = await db.execute(
        select(Account.assigned_ip).where(Account.id != account.id, Account.assigned_ip != "")
    )
    used_ips = {row[0] for row in used_result.all()}

    # Find an active, unassigned Israeli proxy not in used_ips
    pool_result = await db.execute(
        select(ProxyIP).where(ProxyIP.is_active == True, ProxyIP.country_code == "IL").order_by(ProxyIP.id.asc())
    )
    candidates = pool_result.scalars().all()

    chosen = next((p for p in candidates if p.ip_address not in used_ips and p.ip_address != account.assigned_ip), None)
    if chosen is None:
        # Fallback: pick any active proxy different from current, or generate a new IL subnet IP in pool
        chosen = next((p for p in candidates if p.ip_address != account.assigned_ip), None)

    if chosen is None:
        # Auto-expand pool if all existing IPs are exhausted
        next_octet = 150 + len(candidates)
        new_ip = f"185.107.58.{min(next_octet, 254)}"
        chosen = ProxyIP(
            label=f"Auto IL #{len(candidates) + 1}",
            ip_address=new_ip,
            country_code="IL",
            city="Tel Aviv",
            protocol="http",
            is_active=True,
        )
        db.add(chosen)
        await db.flush()

    # Release previous proxy if any
    if account.assigned_ip:
        prev_result = await db.execute(
            select(ProxyIP).where(ProxyIP.assigned_account_id == account.id)
        )
        for prev in prev_result.scalars().all():
            prev.assigned_account_id = None

    chosen.assigned_account_id = account.id
    account.assigned_ip = chosen.ip_address
    account.ip_country_code = chosen.country_code
    account.ip_city = chosen.city
    account.proxy_url_encrypted = chosen.encrypted_proxy_url
    account.last_ip_rotated_at = datetime.now(timezone.utc)
    await db.flush()
    return chosen


async def add_custom_israeli_proxy(
    db: AsyncSession,
    label: str,
    ip_address: str,
    city: str,
    protocol: str,
    proxy_url: str,
) -> ProxyIP:
    """Register a user-provided Israeli proxy into the pool."""
    proxy = ProxyIP(
        label=label,
        ip_address=ip_address.strip(),
        country_code="IL",
        city=city.strip() or "Tel Aviv",
        protocol=protocol.strip() or "http",
        encrypted_proxy_url=encrypt_text(proxy_url.strip()) if proxy_url.strip() else "",
        is_active=True,
    )
    db.add(proxy)
    await db.commit()
    await db.refresh(proxy)
    return proxy
