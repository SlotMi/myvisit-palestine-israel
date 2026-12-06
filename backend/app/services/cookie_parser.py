"""Almunasseq (Android App) cookie & session parser supporting JSON, Netscape, HAR, and Raw Cookie strings."""

import json
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class ParsedCookieBundle:
    format: str
    cookies: List[Dict[str, str]]
    headers: Dict[str, str] = field(default_factory=dict)

    @property
    def count(self) -> int:
        return len(self.cookies)

    def to_storage_dict(self) -> dict:
        return {
            "format": self.format,
            "cookies": self.cookies,
            "headers": self.headers,
        }


def parse_cookies_input(raw_content: str, extra_headers: Dict[str, str] | None = None) -> ParsedCookieBundle:
    """Auto-detect and parse JSON, HAR, Netscape cookies.txt, or raw Cookie header string."""
    text = (raw_content or "").strip()
    if not text:
        raise ValueError("Cookie content is empty.")

    headers: Dict[str, str] = dict(extra_headers or {})

    # 1. Try JSON (could be cookie list, dict of key->val, or HAR archive)
    if text.startswith("{") or text.startswith("["):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON cookie format: {exc}") from exc

        # HAR archive format
        if isinstance(data, dict) and "log" in data and isinstance(data["log"], dict):
            entries = data["log"].get("entries", [])
            cookies_map: Dict[str, str] = {}
            for entry in entries:
                req = entry.get("request", {})
                for c in req.get("cookies", []):
                    if c.get("name") and c.get("value") is not None:
                        cookies_map[str(c["name"])] = str(c["value"])
                for h in req.get("headers", []):
                    h_name = str(h.get("name", ""))
                    if h_name.lower() in {"user-agent", "authorization", "x-device-id", "device-id"}:
                        headers.setdefault(h_name, str(h.get("value", "")))
            if not cookies_map:
                raise ValueError("HAR file does not contain any request cookies.")
            return ParsedCookieBundle(
                format="har",
                cookies=[{"name": k, "value": v} for k, v in cookies_map.items()],
                headers=headers,
            )

        # JSON array of cookie objects [{"name": ..., "value": ...}]
        if isinstance(data, list):
            parsed: List[Dict[str, str]] = []
            for item in data:
                if isinstance(item, dict) and item.get("name") and item.get("value") is not None:
                    parsed.append({
                        "name": str(item["name"]),
                        "value": str(item["value"]),
                        "domain": str(item.get("domain", "")),
                        "path": str(item.get("path", "/")),
                    })
            if not parsed:
                raise ValueError("JSON array contains no valid {name, value} cookies.")
            return ParsedCookieBundle(format="json", cookies=parsed, headers=headers)

        # JSON object {"cookies": [...]} or {"cookie_name": "cookie_value"}
        if isinstance(data, dict):
            if "cookies" in data and isinstance(data["cookies"], list):
                parsed = [
                    {
                        "name": str(c["name"]),
                        "value": str(c["value"]),
                        "domain": str(c.get("domain", "")),
                        "path": str(c.get("path", "/")),
                    }
                    for c in data["cookies"]
                    if isinstance(c, dict) and c.get("name") and c.get("value") is not None
                ]
                if isinstance(data.get("headers"), dict):
                    for k, v in data["headers"].items():
                        headers.setdefault(str(k), str(v))
                if not parsed:
                    raise ValueError("JSON 'cookies' list is empty or invalid.")
                return ParsedCookieBundle(format="json", cookies=parsed, headers=headers)

            # Flat key-value JSON dict
            parsed = [
                {"name": str(k), "value": str(v)}
                for k, v in data.items()
                if isinstance(v, (str, int, float, bool))
            ]
            if not parsed:
                raise ValueError("JSON object contains no valid cookie key-value pairs.")
            return ParsedCookieBundle(format="json", cookies=parsed, headers=headers)

    # 2. Try Netscape cookies.txt format (tab-separated, 7 columns)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    netscape_cookies: List[Dict[str, str]] = []
    for ln in lines:
        parts = ln.split("\t")
        if len(parts) >= 7:
            netscape_cookies.append({
                "domain": parts[0],
                "path": parts[2],
                "name": parts[5],
                "value": parts[6],
            })
    if netscape_cookies:
        return ParsedCookieBundle(format="netscape", cookies=netscape_cookies, headers=headers)

    # 3. Try Raw Cookie header string: "k1=v1; k2=v2"
    raw_cookies: List[Dict[str, str]] = []
    cleaned = text.removeprefix("Cookie:").removeprefix("cookie:").strip()
    for pair in cleaned.split(";"):
        pair = pair.strip()
        if "=" in pair:
            k, v = pair.split("=", 1)
            k, v = k.strip(), v.strip()
            if k:
                raw_cookies.append({"name": k, "value": v})
    if raw_cookies:
        return ParsedCookieBundle(format="raw", cookies=raw_cookies, headers=headers)

    raise ValueError("Unrecognized cookie format. Supported formats: JSON, Netscape (.txt), HAR, or Raw Cookie header.")
