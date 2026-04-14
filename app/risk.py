from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RiskBand:
    level: str
    recommendation: str


def risk_band(score: float) -> RiskBand:
    if score >= 80:
        return RiskBand(
            level="RED",
            recommendation=(
                "Immediate district response: deploy CHWs, pre-position RDT/ACT, "
                "and start sector-level awareness campaign this week."
            ),
        )
    if score >= 60:
        return RiskBand(
            level="ORANGE",
            recommendation=(
                "Pre-position supplies, schedule CHW household visits, and monitor facilities daily."
            ),
        )
    if score >= 40:
        return RiskBand(
            level="YELLOW",
            recommendation="Prepare response teams and verify stocks in high-risk cells.",
        )
    return RiskBand(level="GREEN", recommendation="Continue routine monitoring.")
