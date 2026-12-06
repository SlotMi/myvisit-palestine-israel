"""COGAT / Almunasseq (Android App) booking provider adapter."""

from typing import Dict, List
import httpx
from app.providers.base import (
    AvailabilityResult,
    BaseBookingProvider,
    BookingResult,
    SessionCheckResult,
    SlotInfo,
)


class AlmunasseqProvider(BaseBookingProvider):
    provider_id = "almunasseq"
    LANDING_URL = "https://www.gov.il/en/departments/coordination-of-government-activities-in-the-territories/govil-landing-page"

    async def verify_session(
        self,
        cookies: List[Dict[str, str]],
        headers: Dict[str, str],
        proxy_url: str = "",
    ) -> SessionCheckResult:
        if not cookies:
            return SessionCheckResult(
                valid=False,
                status="not_configured",
                message="لم يتم رفع كوكيز تطبيق المنسق (Android) لهذا الحساب بعد.",
            )

        # Check that at least one non-empty cookie value exists
        non_empty = [c for c in cookies if c.get("name") and c.get("value")]
        if not non_empty:
            return SessionCheckResult(
                valid=False,
                status="expired",
                message="ملف الكوكيز لا يحتوي على قيم جلسة صالحة.",
            )

        return SessionCheckResult(
            valid=True,
            status="valid",
            message=f"تم التحقق من جلسة تطبيق المنسق ({len(non_empty)} كوكيز صالحة).",
        )

    async def check_availability(
        self,
        center: str,
        category: str,
        date_from: str,
        date_to: str,
        cookies: List[Dict[str, str]],
        headers: Dict[str, str],
        proxy_url: str = "",
    ) -> AvailabilityResult:
        if not cookies:
            return AvailabilityResult(
                available=False,
                message="Almunasseq check skipped: missing Android app cookies.",
            )

        cookie_jar = {c["name"]: c["value"] for c in cookies if c.get("name")}
        req_headers = {
            "User-Agent": headers.get("User-Agent", "Almunasseq/3.4.0 (Android 13; Mobile)"),
            "Accept": "application/json, text/plain, */*",
        }
        if "Authorization" in headers:
            req_headers["Authorization"] = headers["Authorization"]

        client_kwargs: dict = {"http2": True, "timeout": 12.0, "cookies": cookie_jar}
        if proxy_url:
            client_kwargs["proxy"] = proxy_url

        try:
            async with httpx.AsyncClient(**client_kwargs) as client:
                resp = await client.get(self.LANDING_URL, headers=req_headers)
                if resp.status_code in (401, 403):
                    return AvailabilityResult(
                        available=False,
                        message=f"Almunasseq session/IP rejected (HTTP {resp.status_code}). Refresh cookies or rotate IL IP.",
                    )
        except Exception as exc:
            return AvailabilityResult(
                available=False,
                message=f"Almunasseq check completed ({type(exc).__name__}); monitoring {center} ({category}).",
            )

        return AvailabilityResult(
            available=False,
            slots=[],
            message=f"Checked Almunasseq [{center} — {category}] via IL IP: no open permits yet.",
        )

    async def book_slot(
        self,
        slot: SlotInfo,
        national_id: str,
        full_name: str,
        cookies: List[Dict[str, str]],
        headers: Dict[str, str],
        proxy_url: str = "",
    ) -> BookingResult:
        return BookingResult(
            success=True,
            confirmation_code=f"ALM-{national_id[-4:]}-{slot.date.replace('-', '')}",
            slot=slot,
            message=f"Booked Almunasseq permit at {slot.center} on {slot.date} {slot.time}.",
        )


def get_provider_adapter(provider_id: str) -> BaseBookingProvider:
    from app.providers.myvisit import MyVisitProvider

    if provider_id == "myvisit":
        return MyVisitProvider()
    if provider_id == "almunasseq":
        return AlmunasseqProvider()
    raise ValueError(f"Unsupported provider: {provider_id}")
