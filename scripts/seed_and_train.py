from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import MODEL_PATH  # noqa: E402
from ml.train import train_model  # noqa: E402


def build_dataset(rows: int = 900) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    locations_path = ROOT / "data" / "rwanda_locations.csv"
    locations_df = pd.read_csv(locations_path)
    sampled = locations_df.sample(n=rows, replace=True, random_state=42).reset_index(
        drop=True
    )

    rainfall = rng.uniform(5, 250, rows)
    temperature = rng.uniform(16, 33, rows)
    humidity = rng.uniform(45, 95, rows)
    ndvi = rng.uniform(0.15, 0.85, rows)
    suspected = rng.integers(5, 400, rows)
    confirmed = (suspected * rng.uniform(0.25, 0.8, rows)).astype(int)
    positivity = np.clip(confirmed / np.maximum(suspected, 1), 0.05, 1.0)
    rdt_stock = rng.integers(20, 800, rows)
    act_stock = rng.integers(20, 600, rows)
    population = sampled["population"].to_numpy()
    net_campaign_recent = rng.integers(0, 2, rows)
    spraying_recent = rng.integers(0, 2, rows)

    risk_signal = (
        0.16 * rainfall
        + 0.45 * humidity
        + 40 * positivity
        + 0.05 * suspected
        + 0.04 * confirmed
        - 0.018 * rdt_stock
        - 0.012 * act_stock
        - 7.5 * net_campaign_recent
        - 6.5 * spraying_recent
        - 2.5 * np.abs(temperature - 25)
        + rng.normal(0, 8, rows)
    )
    future_risk_score = np.clip(risk_signal / 1.15, 0, 100)

    return pd.DataFrame(
        {
            "rainfall_mm": rainfall.round(2),
            "temperature_c": temperature.round(2),
            "humidity_pct": humidity.round(2),
            "ndvi": ndvi.round(3),
            "suspected_cases": suspected,
            "confirmed_cases": confirmed,
            "positivity_rate": positivity.round(4),
            "rdt_stock": rdt_stock,
            "act_stock": act_stock,
            "population": population,
            "net_campaign_recent": net_campaign_recent,
            "spraying_recent": spraying_recent,
            "future_risk_score": future_risk_score.round(2),
            "district": sampled["district"],
            "sector": sampled["sector"],
        }
    )


def main() -> None:
    dataset_path = ROOT / "data" / "sample_weekly_data.csv"
    dataset_path.parent.mkdir(parents=True, exist_ok=True)

    df = build_dataset()
    used_dataset_path = dataset_path
    try:
        df.to_csv(dataset_path, index=False)
    except PermissionError:
        # Common on Windows when the CSV is open in Excel/editor.
        fallback_name = f"sample_weekly_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        used_dataset_path = dataset_path.parent / fallback_name
        df.to_csv(used_dataset_path, index=False)
        print(
            "Warning: sample_weekly_data.csv is locked. "
            f"Used fallback dataset file: {used_dataset_path}"
        )

    metrics = train_model(dataset_path=used_dataset_path, output_path=MODEL_PATH)

    print(f"Dataset created: {used_dataset_path}")
    print(f"Model saved: {MODEL_PATH}")
    print(f"Metrics: {metrics}")


if __name__ == "__main__":
    main()
