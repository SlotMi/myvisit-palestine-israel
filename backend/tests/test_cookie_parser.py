"""Tests for Almunasseq Android cookie parser (JSON, Netscape, HAR, Raw)."""

import json
import pytest
from app.services.cookie_parser import parse_cookies_input


def test_parse_json_array():
    raw = json.dumps([{"name": "SESSION_ID", "value": "abc123", "domain": ".gov.il"}])
    bundle = parse_cookies_input(raw)
    assert bundle.format == "json"
    assert bundle.count == 1
    assert bundle.cookies[0]["name"] == "SESSION_ID"


def test_parse_netscape():
    raw = "# Netscape HTTP Cookie File\n.gov.il\tTRUE\t/\tTRUE\t1893456000\tAUTH_TOK\txyz789\n"
    bundle = parse_cookies_input(raw)
    assert bundle.format == "netscape"
    assert bundle.count == 1
    assert bundle.cookies[0]["value"] == "xyz789"


def test_parse_raw_cookie_header():
    raw = "Cookie: sid=111; csrf=222; lang=ar"
    bundle = parse_cookies_input(raw)
    assert bundle.format == "raw"
    assert bundle.count == 3


def test_parse_har_extracts_cookies_and_android_headers():
    har = {
        "log": {
            "entries": [
                {
                    "request": {
                        "cookies": [{"name": "almunasseq_tok", "value": "mob_999"}],
                        "headers": [
                            {"name": "User-Agent", "value": "Almunasseq/3.4.0 (Android 13)"},
                            {"name": "X-Device-Id", "value": "dev-42"},
                        ],
                    }
                }
            ]
        }
    }
    bundle = parse_cookies_input(json.dumps(har))
    assert bundle.format == "har"
    assert bundle.count == 1
    assert bundle.headers["User-Agent"] == "Almunasseq/3.4.0 (Android 13)"
    assert bundle.headers["X-Device-Id"] == "dev-42"


def test_parse_invalid_raises():
    with pytest.raises(ValueError):
        parse_cookies_input("   ")
    with pytest.raises(ValueError):
        parse_cookies_input("{not valid json")
