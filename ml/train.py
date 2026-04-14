from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split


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

TARGET_COLUMN = "future_risk_score"


def train_model(dataset_path: Path, output_path: Path) -> dict:
    df = pd.read_csv(dataset_path)
    x = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.25, random_state=42
    )

    model = RandomForestRegressor(n_estimators=250, random_state=42)
    model.fit(x_train, y_train)

    preds = model.predict(x_test)
    mae = float(mean_absolute_error(y_test, preds))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_path)

    return {"mae": round(mae, 3), "train_rows": len(x_train), "test_rows": len(x_test)}
