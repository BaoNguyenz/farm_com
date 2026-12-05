"""
REST API Endpoints for Supercritical CO2 Botanical Extraction & HPLC Purity.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.phytochemical_purity import (
    PhytochemicalGradeResult,
    PhytochemicalPurityEngine,
)
from backend.core.supercritical_co2 import (
    SupercriticalCO2Engine,
    SupercriticalCO2Result,
)

router = APIRouter(prefix="/supercritical-extraction", tags=["Supercritical CO2 Extraction"])

_sc_engine = SupercriticalCO2Engine()
_purity_engine = PhytochemicalPurityEngine()
_market = MarketAgent()


class ExtractionRequest(BaseModel):
    """Payload to simulate scCO2 extraction."""
    pressure_bar: float = Field(240.0, gt=0.0)
    temperature_c: float = Field(45.0, ge=0.0)
    feedstock_mass_kg: float = Field(10.0, gt=0.0)


class GradeRequest(BaseModel):
    """Payload to grade fractional separator purity."""
    raw_extract_g: float = Field(280.0, ge=0.0)
    separator_pressure_bar: float = Field(45.0, gt=0.0)
    separator_temp_c: float = Field(25.0, ge=0.0)


@router.get("/telemetry")
def get_supercritical_telemetry() -> dict[str, Any]:
    """Retrieves live scCO2 density, extract yield, HPLC purity, and margin."""
    sc = _sc_engine.simulate_extraction()
    grade = _purity_engine.grade_extract(raw_extract_g=sc.extract_yield_g)
    economics = _market.evaluate_supercritical_extraction_roi(purified_active_g=grade.purified_active_g)
    return {
        "system_status": "SUPERCRITICAL_CO2_ACTIVE",
        "extraction": sc.model_dump(),
        "purity_grade": grade.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-extraction", response_model=SupercriticalCO2Result)
def simulate_extraction(req: ExtractionRequest) -> SupercriticalCO2Result:
    """Simulates scCO2 Chrastil solubility extraction."""
    return _sc_engine.simulate_extraction(
        pressure_bar=req.pressure_bar,
        temperature_c=req.temperature_c,
        feedstock_mass_kg=req.feedstock_mass_kg,
    )


@router.post("/grade-extract", response_model=PhytochemicalGradeResult)
def grade_extract(req: GradeRequest) -> PhytochemicalGradeResult:
    """Evaluates fractional separator recovery and HPLC purity."""
    return _purity_engine.grade_extract(
        raw_extract_g=req.raw_extract_g,
        separator_pressure_bar=req.separator_pressure_bar,
        separator_temp_c=req.separator_temp_c,
    )
