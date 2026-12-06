"""Base booking provider interface and shared result types."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class SessionCheckResult:
    valid: bool
    status: str  # valid, expired, not_configured, challenge
    message: str


@dataclass
class SlotInfo:
    date: str
    time: str
    center: str
    category: str
    slot_id: str = ""


@dataclass
class AvailabilityResult:
    available: bool
    slots: List[SlotInfo] = field(default_factory=list)
    message: str = ""


@dataclass
class BookingResult:
    success: bool
    confirmation_code: str = ""
    slot: Optional[SlotInfo] = None
    message: str = ""


class BaseBookingProvider(ABC):
    provider_id: str

    @abstractmethod
    async def verify_session(
        self,
        cookies: List[Dict[str, str]],
        headers: Dict[str, str],
        proxy_url: str = "",
    ) -> SessionCheckResult:
        """Verify whether the account session/cookies are valid."""

    @abstractmethod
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
        """Check for available appointment/permit slots."""

    @abstractmethod
    async def book_slot(
        self,
        slot: SlotInfo,
        national_id: str,
        full_name: str,
        cookies: List[Dict[str, str]],
        headers: Dict[str, str],
        proxy_url: str = "",
    ) -> BookingResult:
        """Attempt to book a discovered slot."""
