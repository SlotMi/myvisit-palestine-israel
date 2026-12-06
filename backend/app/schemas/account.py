"""Pydantic schemas for Accounts, Cookies, Proxies, and Settings."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class AccountCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    national_id: str = Field(..., min_length=4, max_length=64)
    phone: str = ""
    email: str = ""
    origin_country: str
    provider: str
    center: str
    category: str
    notes: str = ""
    password: str = ""
    cookies_raw: str = ""
    poll_interval_seconds: int = Field(default=30, ge=5, le=3600)
    rotate_interval_minutes: int = Field(default=15, ge=1, le=1440)
    target_date_from: str = ""
    target_date_to: str = ""
    monitor_enabled: bool = False


class AccountUpdate(BaseModel):
    full_name: Optional[str] = None
    national_id: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    origin_country: Optional[str] = None
    provider: Optional[str] = None
    center: Optional[str] = None
    category: Optional[str] = None
    notes: Optional[str] = None
    password: Optional[str] = None
    poll_interval_seconds: Optional[int] = Field(default=None, ge=5, le=3600)
    rotate_interval_minutes: Optional[int] = Field(default=None, ge=1, le=1440)
    target_date_from: Optional[str] = None
    target_date_to: Optional[str] = None


class AccountOut(BaseModel):
    id: int
    full_name: str
    national_id: str
    phone: str
    email: str
    origin_country: str
    provider: str
    destination_country: str
    center: str
    category: str
    notes: str
    cookie_format: str
    cookie_count: int
    has_cookies: bool
    session_status: str
    assigned_ip: str
    ip_country_code: str
    ip_city: str
    rotate_interval_minutes: int
    last_ip_rotated_at: Optional[datetime]
    monitor_enabled: bool
    monitor_status: str
    poll_interval_seconds: int
    target_date_from: str
    target_date_to: str
    last_checked_at: Optional[datetime]
    booked_slot_info: str
    created_at: datetime

    model_config = {"from_attributes": True}


class CookieUploadPayload(BaseModel):
    raw_content: str = Field(..., min_length=2)
    android_headers: Optional[dict[str, str]] = None


class ProxyCreate(BaseModel):
    label: str = "Israel Residential Proxy"
    ip_address: str = Field(..., min_length=7, max_length=64)
    city: str = "Tel Aviv"
    protocol: str = "http"
    proxy_url: str = ""


class ProxyOut(BaseModel):
    id: int
    label: str
    ip_address: str
    country_code: str
    city: str
    protocol: str
    is_active: bool
    assigned_account_id: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}


class TelegramSettingsPayload(BaseModel):
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    auto_rotate_ips: bool = True
    default_rotate_minutes: int = Field(default=15, ge=1, le=1440)


class LogOut(BaseModel):
    id: int
    account_id: Optional[int]
    account_name: str
    provider: str
    level: str
    message: str
    ip_used: str
    created_at: datetime

    model_config = {"from_attributes": True}
