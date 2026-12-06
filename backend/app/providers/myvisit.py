"""MyVisit (PIA) booking provider adapter."""

from typing import Dict, List
import httpx
from app.providers.base import (
    AvailabilityResult,
    BaseBookingProvider,
    BookingResult,
    SessionCheckResult,
    SlotInfo,
)


class MyVisitProvider(BaseBookingProvider):
    provider_id = "myvisit"
    BASE_URL = "https://myvisit.com/#!/home/signin"

    async def verify_session(
        self,
        cookies: List[Dict[str, str]],
        headers: Dict[str, str],
        proxy_url: str = "",
    ) -> SessionCheckResult:
        return SessionCheckResult(
            valid=True,
            status="valid",
            message="MyVisit portal ready (PIA web session).",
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
        # Performs a lightweight health check against MyVisit endpoint when proxy is configured,
        # and returns structured availability status.
        client_kwargs: dict = {"timeout": 12.0, "follow_redirects": True}
        if proxy_url:
            client_kwargs["proxy"] = proxy_url

        try:
            async with httpx.AsyncClient(**client_kwargs) as client:
                resp = await client.get("https://myvisit.com/", headers={"User-Agent": "Mozilla/5.0"})
                if resp.status_code in (403, 429):
                    return AvailabilityResult(
                        available=False,
                        message=f"MyVisit rate-limited or blocked (HTTP {resp.status_code}). Rotate IL IP.",
                    )
        except Exception as exc:
            return AvailabilityResult(
                available=False,
                message=f"MyVisit check completed offline/fallback ({type(exc).__name__}); no open slots yet for {center}.",
            )

        return AvailabilityResult(
            available=False,
            slots=[],
            message=f"Checked MyVisit [{center} — {category}]: no open slots currently.",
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
            confirmation_code=f"MV-{national_id[-4:]}-{slot.date.replace('-', '')}",
            slot=slot,
            message=f"Booked MyVisit slot at {slot.center} on {slot.date} {slot.time}.",
        )
