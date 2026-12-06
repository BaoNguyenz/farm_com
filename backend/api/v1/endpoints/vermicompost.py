"""
REST API Endpoints for Vermicomposting Bioreactor & Vermiwash Leachate.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.vermicompost_reactor import (
    VermicompostReactorEngine,
    VermicompostResult,
)
from backend.core.vermiwash_leachate import VermiwashLeachateEngine, VermiwashResult

router = APIRouter(prefix="/vermicompost", tags=["Vermicomposting & Vermiwash"])

_vermi_engine = VermicompostReactorEngine()
_wash_engine = VermiwashLeachateEngine()
_market = MarketAgent()


class VermicompostRequest(BaseModel):
    """Payload to simulate vermicompost bed."""
    feedstock_kg: float = Field(300.0, gt=0.0)
    bed_temp_c: float = Field(22.0, ge=0.0, le=50.0)
    bed_moisture_pct: float = Field(75.0, ge=0.0, le=100.0)
    retention_days: int = Field(35, ge=1)


class VermiwashRequest(BaseModel):
    """Payload to evaluate vermiwash foliar dilution."""
    raw_vermiwash_liters: float = Field(45.0, gt=0.0)
    raw_ec_ms_cm: float = Field(6.2, ge=0.0)
    dilution_factor: int = Field(10, ge=1)


@router.get("/telemetry")
def get_vermicompost_telemetry() -> dict[str, Any]:
    """Retrieves live vermicompost maturation, vermiwash EC safety, and ROI."""
    comp = _vermi_engine.simulate_vermicompost()
    wash = _wash_engine.evaluate_vermiwash()
    economics = _market.evaluate_vermicompost_roi(
        vermicast_kg=comp.vermicast_yield_kg,
        worm_biomass_kg=comp.earthworm_biomass_gain_kg,
        vermiwash_l=wash.raw_vermiwash_liters,
    )
    return {
        "system_status": "VERMICOMPOST_ACTIVE",
        "reactor": comp.model_dump(),
        "vermiwash": wash.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-bed", response_model=VermicompostResult)
def simulate_vermicompost_bed(req: VermicompostRequest) -> VermicompostResult:
    """Simulates Eisenia fetida vermicomposting maturation."""
    return _vermi_engine.simulate_vermicompost(
        feedstock_kg=req.feedstock_kg,
        bed_temp_c=req.bed_temp_c,
        bed_moisture_pct=req.bed_moisture_pct,
        retention_days=req.retention_days,
    )


@router.post("/evaluate-vermiwash", response_model=VermiwashResult)
def evaluate_vermiwash(req: VermiwashRequest) -> VermiwashResult:
    """Evaluates vermiwash dilution and foliar EC safety."""
    return _wash_engine.evaluate_vermiwash(
        raw_vermiwash_liters=req.raw_vermiwash_liters,
        raw_ec_ms_cm=req.raw_ec_ms_cm,
        dilution_factor=req.dilution_factor,
    )
