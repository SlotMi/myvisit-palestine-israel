"""Tests for origin country and provider registry."""

from app.registry.portals import ORIGIN_COUNTRIES, PROVIDERS, validate_selection


def test_east_jerusalem_supports_only_myvisit():
    ej = ORIGIN_COUNTRIES["east_jerusalem"]
    assert ej.flag == "📍"
    assert ej.destination_country == "Israel"
    assert ej.providers == ["myvisit"]
    assert validate_selection(
        "east_jerusalem",
        "myvisit",
        "East Jerusalem (PIA)",
        "ID Renewal (For Checkpoint Crossing)",
    ) is None
    assert validate_selection(
        "east_jerusalem",
        "almunasseq",
        "Ramallah / Qalandia DCO",
        "Work Permit",
    ) is not None


def test_palestine_supports_only_almunasseq():
    ps = ORIGIN_COUNTRIES["palestine"]
    assert ps.flag == "🇵🇸"
    assert ps.destination_country == "Israel"
    assert ps.providers == ["almunasseq"]
    assert PROVIDERS["almunasseq"].requires_cookies is True
    assert validate_selection(
        "palestine",
        "almunasseq",
        "Bethlehem (300) DCO",
        "Checkpoint Crossing Permit",
    ) is None
    assert validate_selection(
        "palestine",
        "myvisit",
        "Tel Aviv (PIA)",
        "Passport / Travel Document",
    ) is not None


def test_israel_supports_both_providers_and_has_notes():
    il = ORIGIN_COUNTRIES["israel"]
    assert il.flag == "🇮🇱"
    assert il.providers == ["myvisit", "almunasseq"]
    assert len(il.notes) > 10
    assert validate_selection("israel", "myvisit", "Tel Aviv (PIA)", "Population Registry Services") is None
    assert validate_selection("israel", "almunasseq", "Gaza / Erez Crossing", "Medical Permit") is None
