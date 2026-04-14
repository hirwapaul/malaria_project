from pydantic import BaseModel, Field


class WeeklySectorData(BaseModel):
    district: str = Field(..., examples=["Bugesera"])
    sector: str = Field(..., examples=["Nyarugenge"])
    week_start: str = Field(..., examples=["2026-04-06"])
    rainfall_mm: float
    temperature_c: float
    humidity_pct: float
    ndvi: float
    suspected_cases: int
    confirmed_cases: int
    positivity_rate: float
    rdt_stock: int
    act_stock: int
    population: int
    net_campaign_recent: int = Field(0, description="1 if campaign in last 6 weeks.")
    spraying_recent: int = Field(0, description="1 if spraying in last 8 weeks.")


class RiskResponse(BaseModel):
    district: str
    sector: str
    week_start: str
    risk_score: float
    risk_level: str
    recommendation: str
    model_version: str
