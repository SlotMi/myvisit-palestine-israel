"""Central registry of Origin Countries, Booking Providers, Visa Centers, Categories, and Notes."""

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class ProviderSpec:
    id: str
    name: str
    url: str
    requires_cookies: bool
    centers: List[str]
    categories: List[str]
    notes: str


@dataclass(frozen=True)
class OriginCountrySpec:
    id: str
    name: str
    name_ar: str
    flag: str
    destination_country: str
    providers: List[str]
    notes: str


PROVIDERS: Dict[str, ProviderSpec] = {
    "myvisit": ProviderSpec(
        id="myvisit",
        name="MyVisit",
        url="https://myvisit.com/#!/home/signin",
        requires_cookies=False,
        centers=[
            "East Jerusalem (PIA)",
            "Jerusalem (PIA)",
            "Tel Aviv (PIA)",
            "Haifa (PIA)",
            "Beer Sheva (PIA)",
        ],
        categories=[
            "ID Renewal (For Checkpoint Crossing)",
            "Population Registry Services",
            "Passport / Travel Document",
        ],
        notes=(
            "بوابة MyVisit مخصصة لمواعيد سلطة السكان والهجرة (PIA) — تجديد الهوية، "
            "السجل السكاني، وجوازات السفر لسكان القدس الشرقية وإسرائيل."
        ),
    ),
    "almunasseq": ProviderSpec(
        id="almunasseq",
        name="COGAT / Almunasseq",
        url="https://www.gov.il/en/departments/coordination-of-government-activities-in-the-territories/govil-landing-page",
        requires_cookies=True,
        centers=[
            "Ramallah / Qalandia DCO",
            "Bethlehem (300) DCO",
            "Hebron DCO",
            "Nablus DCO",
            "Jenin DCO",
            "Gaza / Erez Crossing",
        ],
        categories=[
            "Checkpoint Crossing Permit",
            "Work Permit",
            "Medical Permit",
            "Family Visit Permit",
        ],
        notes=(
            "بوابة المنسق (COGAT / Almunasseq) مخصصة لتصاريح العبور ومكاتب الارتباط (DCO). "
            "يتطلب رفع كوكيز/جلسة تطبيق الأندرويد (المنسق) بصيغة JSON أو Netscape أو HAR أو Raw Cookie."
        ),
    ),
}

ORIGIN_COUNTRIES: Dict[str, OriginCountrySpec] = {
    "east_jerusalem": OriginCountrySpec(
        id="east_jerusalem",
        name="East Jerusalem",
        name_ar="القدس الشرقية",
        flag="📍",
        destination_country="Israel",
        providers=["myvisit"],
        notes=(
            "سكان القدس الشرقية: يتم الحجز حصرياً عبر بوابة MyVisit لمواعيد سلطة السكان والهجرة (PIA) "
            "وتجديد الهوية للعبور."
        ),
    ),
    "palestine": OriginCountrySpec(
        id="palestine",
        name="Palestine",
        name_ar="فلسطين (الضفة الغربية وغزة)",
        flag="🇵🇸",
        destination_country="Israel",
        providers=["almunasseq"],
        notes=(
            "سكان الضفة الغربية وقطاع غزة: يتم التقديم عبر بوابة المنسق (COGAT / Almunasseq) "
            "لمكاتب الارتباط (DCO) وتصاريح العبور. تأكد من رفع كوكيز تطبيق المنسق."
        ),
    ),
    "israel": OriginCountrySpec(
        id="israel",
        name="Israel",
        name_ar="إسرائيل",
        flag="🇮🇱",
        destination_country="Israel",
        providers=["myvisit", "almunasseq"],
        notes=(
            "ملاحظة إرشادية: هذا المسار يدعم كلا المزودين معاً — اختر MyVisit لمواعيد سلطة السكان والهجرة (PIA)، "
            "أو COGAT / Almunasseq لتصاريح العبور ومكاتب الارتباط (مع رفع كوكيز تطبيق المنسق)."
        ),
    ),
}


def validate_selection(
    origin_country: str,
    provider_id: str,
    center: str,
    category: str,
) -> Optional[str]:
    """Validate that origin_country, provider_id, center, and category form a valid combination."""
    country = ORIGIN_COUNTRIES.get(origin_country)
    if not country:
        return f"Unsupported origin country: {origin_country}"
    if provider_id not in country.providers:
        return f"Provider '{provider_id}' is not supported for origin country '{origin_country}'"
    provider = PROVIDERS.get(provider_id)
    if not provider:
        return f"Unknown provider: {provider_id}"
    if center not in provider.centers:
        return f"Center '{center}' is not valid for provider '{provider_id}'"
    if category not in provider.categories:
        return f"Category '{category}' is not valid for provider '{provider_id}'"
    return None
