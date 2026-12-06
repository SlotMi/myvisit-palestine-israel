"""Catalog endpoint exposing Origin Countries, Providers, Centers, Categories, and Notes."""

from dataclasses import asdict
from fastapi import APIRouter
from app.registry.portals import ORIGIN_COUNTRIES, PROVIDERS

router = APIRouter(prefix="/catalog", tags=["Catalog"])


@router.get("")
async def get_catalog():
    """Return full origin-country and provider catalog for dynamic UI forms."""
    return {
        "origin_countries": [asdict(c) for c in ORIGIN_COUNTRIES.values()],
        "providers": {pid: asdict(p) for pid, p in PROVIDERS.items()},
    }
