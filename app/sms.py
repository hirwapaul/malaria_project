from __future__ import annotations

from datetime import datetime
from pathlib import Path

import requests

from app.config import (
    BASE_DIR,
    RAPIDPRO_API_TOKEN,
    RAPIDPRO_BASE_URL,
    SMS_FROM,
    SMS_PROVIDER,
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN,
)


SMS_LOG_PATH = BASE_DIR / "data" / "sms_alerts.log"


def send_sms_alert(recipient: str, message: str) -> None:
    if SMS_PROVIDER == "twilio":
        if _send_twilio(recipient, message):
            return
    elif SMS_PROVIDER == "rapidpro":
        if _send_rapidpro(recipient, message):
            return
    _log_sms("log", recipient, message)


def _send_twilio(recipient: str, message: str) -> bool:
    if not (TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and SMS_FROM):
        _log_sms("twilio-missing-config", recipient, message)
        return False
    url = (
        f"https://api.twilio.com/2010-04-01/Accounts/"
        f"{TWILIO_ACCOUNT_SID}/Messages.json"
    )
    try:
        response = requests.post(
            url,
            data={"To": recipient, "From": SMS_FROM, "Body": message},
            auth=(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN),
            timeout=15,
        )
        if response.ok:
            _log_sms("twilio-sent", recipient, message)
            return True
        _log_sms("twilio-failed", recipient, f"{message} | status={response.status_code}")
        return False
    except requests.RequestException as exc:
        _log_sms("twilio-error", recipient, f"{message} | error={exc}")
        return False


def _send_rapidpro(recipient: str, message: str) -> bool:
    if not (RAPIDPRO_BASE_URL and RAPIDPRO_API_TOKEN):
        _log_sms("rapidpro-missing-config", recipient, message)
        return False
    url = RAPIDPRO_BASE_URL.rstrip("/") + "/api/v2/broadcasts.json"
    headers = {"Authorization": f"Token {RAPIDPRO_API_TOKEN}"}
    payload = {"text": message, "urns": [f"tel:{recipient}"]}
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        if response.ok:
            _log_sms("rapidpro-sent", recipient, message)
            return True
        _log_sms(
            "rapidpro-failed",
            recipient,
            f"{message} | status={response.status_code}",
        )
        return False
    except requests.RequestException as exc:
        _log_sms("rapidpro-error", recipient, f"{message} | error={exc}")
        return False


def _log_sms(channel: str, recipient: str, message: str) -> None:
    SMS_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    ts = datetime.utcnow().isoformat()
    with SMS_LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(f"time={ts} | channel={channel} | to={recipient} | message={message}\n")


def get_sms_status(
    limit: int = 100,
    channel_filter: str | None = None,
    recipient: str | None = None,
    since: str | None = None,
) -> dict:
    if not SMS_LOG_PATH.exists():
        return {"total": 0, "channels": {}, "records": []}

    lines = SMS_LOG_PATH.read_text(encoding="utf-8").splitlines()
    selected = lines[-limit:]

    records = []
    channels: dict[str, int] = {}
    for line in selected:
        parsed = _parse_log_line(line)
        if not parsed:
            continue
        if channel_filter and parsed.get("channel") != channel_filter:
            continue
        if recipient and parsed.get("to") != recipient:
            continue
        if since and not _record_after_since(parsed, since):
            continue
        channel_name = parsed.get("channel", "unknown")
        channels[channel_name] = channels.get(channel_name, 0) + 1
        records.append(parsed)

    return {"total": len(records), "channels": channels, "records": records}


def _parse_log_line(line: str) -> dict | None:
    # Backward compatibility with the old log format used in earlier MVP revisions.
    if line.startswith("to="):
        try:
            left, message = line.split(" | message=", 1)
            recipient = left.replace("to=", "").strip()
            return {
                "time": "",
                "channel": "legacy-log",
                "to": recipient,
                "message": message.strip(),
            }
        except ValueError:
            return None

    parts = [p.strip() for p in line.split(" | ")]
    data: dict[str, str] = {}
    for part in parts:
        if "=" not in part:
            continue
        key, value = part.split("=", 1)
        data[key] = value
    if not data:
        return None
    return {
        "time": data.get("time", ""),
        "channel": data.get("channel", "unknown"),
        "to": data.get("to", ""),
        "message": data.get("message", ""),
    }


def _record_after_since(record: dict, since: str) -> bool:
    record_time = record.get("time", "")
    if not record_time:
        return False
    try:
        record_dt = datetime.fromisoformat(record_time.replace("Z", "+00:00"))
        since_dt = datetime.fromisoformat(since.replace("Z", "+00:00"))
        return record_dt >= since_dt
    except ValueError:
        return False
