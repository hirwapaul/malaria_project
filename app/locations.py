from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.config import BASE_DIR


LOCATIONS_PATH = BASE_DIR / "data" / "rwanda_locations.csv"


def load_locations() -> list[dict]:
    if not LOCATIONS_PATH.exists():
        return []
    df = pd.read_csv(LOCATIONS_PATH)
    rows = df.to_dict(orient="records")
    return [
        {
            "district": str(r["district"]),
            "sector": str(r["sector"]),
            "population": int(r["population"]),
        }
        for r in rows
    ]


def grouped_locations() -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for row in load_locations():
        grouped.setdefault(row["district"], []).append(
            {"sector": row["sector"], "population": row["population"]}
        )
    return grouped
