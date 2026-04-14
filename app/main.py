from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import pandas as pd
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse

from app.auth import require_role
from app.config import MODEL_PATH, SMS_PROVIDER
from app.database import (
    fetch_analytics_summary,
    fetch_recent_alerts,
    init_db,
    store_alert,
)
from app.locations import grouped_locations
from app.risk import risk_band
from app.schemas import RiskResponse, WeeklySectorData
from app.sms import get_sms_status, send_sms_alert


MODEL_VERSION = "v1.0.0"

FEATURE_COLUMNS = [
    "rainfall_mm",
    "temperature_c",
    "humidity_pct",
    "ndvi",
    "suspected_cases",
    "confirmed_cases",
    "positivity_rate",
    "rdt_stock",
    "act_stock",
    "population",
    "net_campaign_recent",
    "spraying_recent",
]
FRONTEND_PATH = Path(__file__).resolve().parent / "static" / "index.html"

@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Rwanda Malaria Early Warning API",
    description="Predicts sector-level malaria risk from weekly health and climate features.",
    lifespan=lifespan,
)


def load_model():
    if not MODEL_PATH.exists():
        raise HTTPException(
            status_code=500,
            detail="Model not found. Run: python scripts/seed_and_train.py",
        )
    return joblib.load(MODEL_PATH)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "model_exists": MODEL_PATH.exists(),
        "auth_header": "X-API-Key",
        "sms_provider": SMS_PROVIDER,
    }


@app.get("/")
def frontend() -> FileResponse:
    if not FRONTEND_PATH.exists():
        raise HTTPException(status_code=404, detail="Frontend page not found.")
    return FileResponse(FRONTEND_PATH)


@app.get("/locations")
def locations() -> dict[str, list[dict]]:
    return grouped_locations()


@app.post("/predict", response_model=RiskResponse)
def predict(
    payload: WeeklySectorData,
    role: str = Depends(require_role("district")),
    x_alert_phone: str | None = Header(default=None),
) -> RiskResponse:
    model = load_model()
    input_df = pd.DataFrame([payload.model_dump()])[FEATURE_COLUMNS]
    score = float(model.predict(input_df)[0])
    band = risk_band(score)

    store_alert(
        district=payload.district,
        sector=payload.sector,
        week_start=payload.week_start,
        risk_score=score,
        risk_level=band.level,
        recommendation=band.recommendation,
        model_version=MODEL_VERSION,
    )
    if x_alert_phone and band.level in {"ORANGE", "RED"}:
        send_sms_alert(
            recipient=x_alert_phone,
            message=(
                f"{payload.district}/{payload.sector} malaria risk {band.level} "
                f"({round(score, 2)}). Action: {band.recommendation}"
            ),
        )

    return RiskResponse(
        district=payload.district,
        sector=payload.sector,
        week_start=payload.week_start,
        risk_score=round(score, 2),
        risk_level=band.level,
        recommendation=band.recommendation,
        model_version=MODEL_VERSION,
    )


@app.get("/alerts")
def alerts(limit: int = 50, _: str = Depends(require_role("district"))) -> list[dict]:
    return fetch_recent_alerts(limit=limit)


@app.get("/admin/alerts")
def national_alerts(limit: int = 200, _: str = Depends(require_role("national"))) -> list[dict]:
    return fetch_recent_alerts(limit=limit)


@app.get("/sms/status")
def sms_status(
    limit: int = 100,
    channel: str | None = None,
    recipient: str | None = None,
    since: str | None = None,
    _: str = Depends(require_role("national")),
) -> dict:
    return get_sms_status(
        limit=limit, channel_filter=channel, recipient=recipient, since=since
    )


@app.get("/analytics/summary")
def analytics_summary(
    limit: int = 500, _: str = Depends(require_role("national"))
) -> dict:
    return fetch_analytics_summary(limit=limit)
