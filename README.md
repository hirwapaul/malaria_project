# National AI Early-Warning MVP (Rwanda Malaria Pilot)

This project is a full runnable MVP for a sector-level malaria early-warning system.

## What is included

- FastAPI backend for malaria risk prediction (`/predict`) and alert history (`/alerts`)
- Built-in browser frontend served from the same FastAPI app (`/`)
- Role-based API access using `X-API-Key` headers (district and national)
- SMS alert hook for ORANGE/RED alerts (logged to file in MVP)
- ML training pipeline seeded with Rwanda district/sector location data
- SQLite alert store for operational tracking
- Streamlit dashboard for district/public health users

## Project structure

- `app/main.py` - API server and endpoints
- `app/static/index.html` - integrated frontend (single-page UI)
- `app/risk.py` - risk banding and recommendations
- `app/database.py` - alert persistence
- `ml/train.py` - model training function
- `scripts/seed_and_train.py` - dataset generation + model training entry point
- `dashboard/streamlit_app.py` - interactive dashboard

## Quick start (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/seed_and_train.py
uvicorn app.main:app --reload --port 8010
```

Open:
- `http://127.0.0.1:8010/` (full frontend)
- `http://127.0.0.1:8010/docs` (Swagger API docs)

## API examples

Health check:

```powershell
curl http://127.0.0.1:8010/health
```

Prediction:

```powershell
curl -X POST "http://127.0.0.1:8010/predict" `
  -H "X-API-Key: district-secret-key" `
  -H "Content-Type: application/json" `
  -d "{\"district\":\"Bugesera\",\"sector\":\"Nyamata\",\"week_start\":\"2026-04-13\",\"rainfall_mm\":140,\"temperature_c\":24,\"humidity_pct\":82,\"ndvi\":0.56,\"suspected_cases\":220,\"confirmed_cases\":130,\"positivity_rate\":0.59,\"rdt_stock\":160,\"act_stock\":150,\"population\":24500,\"net_campaign_recent\":0,\"spraying_recent\":0}"
```

National alerts endpoint (national role only):

```powershell
curl "http://127.0.0.1:8010/admin/alerts?limit=50" `
  -H "X-API-Key: national-secret-key"
```

SMS status endpoint (national role only):

```powershell
curl "http://127.0.0.1:8010/sms/status?limit=50" `
  -H "X-API-Key: national-secret-key"
```

Analytics summary endpoint (national role only):

```powershell
curl "http://127.0.0.1:8010/analytics/summary?limit=500" `
  -H "X-API-Key: national-secret-key"
```

SMS status filters:

```powershell
curl "http://127.0.0.1:8010/sms/status?limit=100&channel=twilio-failed&recipient=+250788000001&since=2026-04-14T07:00:00" `
  -H "X-API-Key: national-secret-key"
```

SMS behavior:

- Add `X-Alert-Phone` header to `/predict`.
- If risk is ORANGE or RED, the API attempts SMS delivery using provider settings.
- If provider is not configured or request fails, it safely falls back to `data/sms_alerts.log`.

### Configure real SMS delivery

PowerShell example (Twilio):

```powershell
$env:SMS_PROVIDER="twilio"
$env:SMS_FROM="+1XXXXXXXXXX"
$env:TWILIO_ACCOUNT_SID="ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
$env:TWILIO_AUTH_TOKEN="your_auth_token"
uvicorn app.main:app --reload --port 8010
```

PowerShell example (RapidPro):

```powershell
$env:SMS_PROVIDER="rapidpro"
$env:RAPIDPRO_BASE_URL="https://your-rapidpro-host"
$env:RAPIDPRO_API_TOKEN="your_rapidpro_token"
uvicorn app.main:app --reload --port 8010
```

Default local mode:

```powershell
$env:SMS_PROVIDER="log"
```

### Run tests

```powershell
pytest -q
```

## Next upgrades for production

- Replace synthetic data with real facility and weather feeds
- Add model monitoring and drift checks
- Add district-level geospatial map layers
