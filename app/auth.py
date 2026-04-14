from __future__ import annotations

import os

from fastapi import Header, HTTPException


API_KEYS = {
    os.getenv("NATIONAL_API_KEY", "national-secret-key"): "national",
    os.getenv("DISTRICT_API_KEY", "district-secret-key"): "district",
}


def require_role(required: str):
    def checker(x_api_key: str | None = Header(default=None)) -> str:
        if not x_api_key or x_api_key not in API_KEYS:
            raise HTTPException(status_code=401, detail="Invalid or missing API key.")
        role = API_KEYS[x_api_key]
        if required == "national" and role != "national":
            raise HTTPException(status_code=403, detail="National role required.")
        return role

    return checker
