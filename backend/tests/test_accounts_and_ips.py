"""Integration tests for Accounts API, 5 unique Israeli IPs, and MonitorEngine."""

import pytest
from httpx import ASGITransport, AsyncClient
from app.db.session import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
async def reset_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


async def test_five_accounts_get_five_distinct_israeli_ips():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        samples = [
            ("أحمد منصور", "401112221", "east_jerusalem", "myvisit", "East Jerusalem (PIA)", "ID Renewal (For Checkpoint Crossing)", ""),
            ("سارة خليل", "402223332", "palestine", "almunasseq", "Ramallah / Qalandia DCO", "Checkpoint Crossing Permit", "sid=aaa; tok=bbb"),
            ("محمد عودة", "403334443", "palestine", "almunasseq", "Bethlehem (300) DCO", "Work Permit", "sid=ccc; tok=ddd"),
            ("يوسف داود", "404445554", "israel", "myvisit", "Tel Aviv (PIA)", "Population Registry Services", ""),
            ("ليلى ناصر", "405556665", "israel", "almunasseq", "Gaza / Erez Crossing", "Medical Permit", "sid=eee; tok=fff"),
        ]
        assigned_ips = []
        for name, nid, origin, prov, center, cat, cookies in samples:
            resp = await client.post(
                "/api/v1/accounts",
                json={
                    "full_name": name,
                    "national_id": nid,
                    "origin_country": origin,
                    "provider": prov,
                    "center": center,
                    "category": cat,
                    "cookies_raw": cookies,
                },
            )
            assert resp.status_code == 201, resp.text
            data = resp.json()
            assert data["ip_country_code"] == "IL"
            assert data["assigned_ip"]
            assert len(data["notes"]) > 5
            assigned_ips.append(data["assigned_ip"])

        # Every one of the 5 accounts must have a distinct Israeli IP
        assert len(set(assigned_ips)) == 5

        # Rotate IP on account #1 and verify it gets a new distinct IL IP
        rot_resp = await client.post("/api/v1/accounts/1/rotate-ip")
        assert rot_resp.status_code == 200
        new_ip = rot_resp.json()["assigned_ip"]
        assert new_ip != assigned_ips[0]
        assert new_ip not in assigned_ips[1:]


async def test_reject_mismatched_country_provider():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/v1/accounts",
            json={
                "full_name": "Invalid Combo",
                "national_id": "99999999",
                "origin_country": "east_jerusalem",
                "provider": "almunasseq",
                "center": "Ramallah / Qalandia DCO",
                "category": "Work Permit",
            },
        )
        assert resp.status_code == 422
