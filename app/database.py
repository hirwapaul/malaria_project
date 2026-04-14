from __future__ import annotations

from sqlalchemy import create_engine, text

from app.config import DATABASE_PATH


engine = create_engine(f"sqlite:///{DATABASE_PATH}", future=True)


def init_db() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    district TEXT NOT NULL,
                    sector TEXT NOT NULL,
                    week_start TEXT NOT NULL,
                    risk_score REAL NOT NULL,
                    risk_level TEXT NOT NULL,
                    recommendation TEXT NOT NULL,
                    model_version TEXT NOT NULL
                );
                """
            )
        )


def store_alert(
    district: str,
    sector: str,
    week_start: str,
    risk_score: float,
    risk_level: str,
    recommendation: str,
    model_version: str,
) -> None:
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO alerts (
                    district, sector, week_start, risk_score, risk_level, recommendation, model_version
                )
                VALUES (
                    :district, :sector, :week_start, :risk_score, :risk_level, :recommendation, :model_version
                );
                """
            ),
            {
                "district": district,
                "sector": sector,
                "week_start": week_start,
                "risk_score": risk_score,
                "risk_level": risk_level,
                "recommendation": recommendation,
                "model_version": model_version,
            },
        )


def fetch_recent_alerts(limit: int = 50) -> list[dict]:
    with engine.begin() as conn:
        rows = conn.execute(
            text(
                """
                SELECT district, sector, week_start, risk_score, risk_level, recommendation, model_version
                FROM alerts
                ORDER BY id DESC
                LIMIT :limit;
                """
            ),
            {"limit": limit},
        ).mappings()
        return list(rows)


def fetch_analytics_summary(limit: int = 500) -> dict:
    with engine.begin() as conn:
        rows = list(
            conn.execute(
                text(
                    """
                    SELECT district, sector, week_start, risk_score, risk_level
                    FROM alerts
                    ORDER BY id DESC
                    LIMIT :limit;
                    """
                ),
                {"limit": limit},
            ).mappings()
        )

    if not rows:
        return {
            "totals": {"alerts": 0, "avg_risk_score": 0.0},
            "risk_distribution": {},
            "hotspots": [],
            "weekly_trend": [],
        }

    risk_distribution: dict[str, int] = {}
    for r in rows:
        level = str(r["risk_level"])
        risk_distribution[level] = risk_distribution.get(level, 0) + 1

    # Average risk by district/sector to find persistent hotspots.
    sector_agg: dict[tuple[str, str], list[float]] = {}
    weekly_agg: dict[str, list[float]] = {}
    total_score = 0.0
    for r in rows:
        district = str(r["district"])
        sector = str(r["sector"])
        week_start = str(r["week_start"])
        score = float(r["risk_score"])
        total_score += score

        sector_agg.setdefault((district, sector), []).append(score)
        weekly_agg.setdefault(week_start, []).append(score)

    hotspots = []
    for (district, sector), scores in sector_agg.items():
        hotspots.append(
            {
                "district": district,
                "sector": sector,
                "avg_risk_score": round(sum(scores) / len(scores), 2),
                "alerts_count": len(scores),
            }
        )
    hotspots.sort(
        key=lambda x: (x["avg_risk_score"], x["alerts_count"]),
        reverse=True,
    )

    weekly_trend = []
    for week_start, scores in weekly_agg.items():
        weekly_trend.append(
            {
                "week_start": week_start,
                "avg_risk_score": round(sum(scores) / len(scores), 2),
                "alerts_count": len(scores),
            }
        )
    weekly_trend.sort(key=lambda x: x["week_start"])

    return {
        "totals": {
            "alerts": len(rows),
            "avg_risk_score": round(total_score / len(rows), 2),
        },
        "risk_distribution": risk_distribution,
        "hotspots": hotspots[:10],
        "weekly_trend": weekly_trend,
    }
