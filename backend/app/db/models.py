"""SQLAlchemy ORM models for accounts, Israeli proxies, logs, and settings."""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    national_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    phone: Mapped[str] = mapped_column(String(40), default="")
    email: Mapped[str] = mapped_column(String(120), default="")

    origin_country: Mapped[str] = mapped_column(String(32), nullable=False)
    provider: Mapped[str] = mapped_column(String(32), nullable=False)
    destination_country: Mapped[str] = mapped_column(String(32), default="Israel")
    center: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(120), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="")

    # Encrypted credentials & Almunasseq Android cookies/headers
    encrypted_password: Mapped[str] = mapped_column(Text, default="")
    encrypted_cookies: Mapped[str] = mapped_column(Text, default="")
    cookie_format: Mapped[str] = mapped_column(String(32), default="")
    cookie_count: Mapped[int] = mapped_column(Integer, default=0)
    session_status: Mapped[str] = mapped_column(String(32), default="not_configured")  # valid, expired, not_configured

    # Assigned Israeli (IL) IP & rotation
    assigned_ip: Mapped[str] = mapped_column(String(64), default="")
    ip_country_code: Mapped[str] = mapped_column(String(8), default="IL")
    ip_city: Mapped[str] = mapped_column(String(64), default="Tel Aviv")
    proxy_url_encrypted: Mapped[str] = mapped_column(Text, default="")
    rotate_interval_minutes: Mapped[int] = mapped_column(Integer, default=15)
    last_ip_rotated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Auto-monitoring & auto-booking state
    monitor_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    monitor_status: Mapped[str] = mapped_column(String(32), default="idle")  # idle, running, paused, booked, error
    poll_interval_seconds: Mapped[int] = mapped_column(Integer, default=30)
    target_date_from: Mapped[str] = mapped_column(String(20), default="")
    target_date_to: Mapped[str] = mapped_column(String(20), default="")
    last_checked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    booked_slot_info: Mapped[str] = mapped_column(Text, default="")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)


class ProxyIP(Base):
    __tablename__ = "proxy_ips"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    label: Mapped[str] = mapped_column(String(80), default="Israel Proxy")
    ip_address: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    country_code: Mapped[str] = mapped_column(String(8), default="IL")
    city: Mapped[str] = mapped_column(String(64), default="Tel Aviv")
    protocol: Mapped[str] = mapped_column(String(16), default="http")
    encrypted_proxy_url: Mapped[str] = mapped_column(Text, default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    assigned_account_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class BookingLog(Base):
    __tablename__ = "booking_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    account_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    account_name: Mapped[str] = mapped_column(String(120), default="System")
    provider: Mapped[str] = mapped_column(String(32), default="")
    level: Mapped[str] = mapped_column(String(16), default="info")  # info, success, warning, error
    message: Mapped[str] = mapped_column(Text, nullable=False)
    ip_used: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class AppSettings(Base):
    __tablename__ = "app_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    telegram_bot_token_encrypted: Mapped[str] = mapped_column(Text, default="")
    telegram_chat_id: Mapped[str] = mapped_column(String(64), default="")
    auto_rotate_ips: Mapped[bool] = mapped_column(Boolean, default=True)
    default_rotate_minutes: Mapped[int] = mapped_column(Integer, default=15)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)
