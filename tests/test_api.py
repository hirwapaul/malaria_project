from __future__ import annotations

import sys
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import app


@pytest.mark.asyncio
async def test_health_endpoint() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "sms_provider" in body


@pytest.mark.asyncio
async def test_alerts_requires_auth() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/alerts")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_sms_status_requires_national_role() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/sms/status",
            headers={"X-API-Key": "district-secret-key"},
        )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_sms_status_with_national_role() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/sms/status?limit=5",
            headers={"X-API-Key": "national-secret-key"},
        )
    assert response.status_code == 200
    body = response.json()
    assert "records" in body


@pytest.mark.asyncio
async def test_analytics_summary_with_national_role() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(
            "/analytics/summary?limit=10",
            headers={"X-API-Key": "national-secret-key"},
        )
    assert response.status_code == 200
    body = response.json()
    assert "totals" in body
    assert "risk_distribution" in body
