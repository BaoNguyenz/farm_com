"""
REST API Endpoints for Microalgae Photobioreactor (PBR) & Algal Bio-Stimulant.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.algal_biostimulant import (
    AlgalBiostimulantEngine,
    BiostimulantExtractResult,
)
from backend.core.microalgae_pbr import MicroalgaePBREngine, MicroalgaePBRResult

router = APIRouter(prefix="/microalgae-pbr", tags=["Microalgae PBR & Bio-Stimulant"])

_pbr_engine = MicroalgaePBREngine()
_bio_engine = AlgalBiostimulantEngine()
_market = MarketAgent()


class PBRRequest(BaseModel):
    """Payload to simulate tubular PBR growth."""
    reactor_volume_l: float = Field(2000.0, gt=0.0)
    biomass_conc_g_l: float = Field(1.6, gt=0.0)
    incident_par_umol_m2_s: float = Field(450.0, ge=0.0)
    culture_temp_c: float = Field(29.0, ge=0.0, le=50.0)


class ExtractRequest(BaseModel):
    """Payload to simulate ultrasonic algal bio-stimulant extraction."""
    dry_biomass_input_kg: float = Field(2.2, gt=0.0)
    ultrasonic_power_w: float = Field(600.0, gt=0.0)
    sonication_minutes: float = Field(20.0, gt=0.0)


@router.get("/telemetry")
def get_microalgae_telemetry() -> dict[str, Any]:
    """Retrieves live PBR CO2 fixation, bio-stimulant yield, and ROI."""
    pbr = _pbr_engine.simulate_pbr_growth()
    extract = _bio_engine.extract_biostimulant(dry_biomass_input_kg=pbr.daily_biomass_yield_kg)
    economics = _market.evaluate_microalgae_pbr_roi(
        concentrate_liters=extract.concentrate_liters,
        co2_captured_kg_day=pbr.co2_captured_kg_day,
    )
    return {
        "system_status": "MICROALGAE_PBR_ACTIVE",
        "photobioreactor": pbr.model_dump(),
        "biostimulant": extract.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-pbr", response_model=MicroalgaePBRResult)
def simulate_pbr(req: PBRRequest) -> MicroalgaePBRResult:
    """Simulates tubular PBR growth and CO2 capture."""
    return _pbr_engine.simulate_pbr_growth(
        reactor_volume_l=req.reactor_volume_l,
        biomass_conc_g_l=req.biomass_conc_g_l,
        incident_par_umol_m2_s=req.incident_par_umol_m2_s,
        culture_temp_c=req.culture_temp_c,
    )


@router.post("/extract-biostimulant", response_model=BiostimulantExtractResult)
def extract_biostimulant(req: ExtractRequest) -> BiostimulantExtractResult:
    """Simulates ultrasonic algal lysis and bio-stimulant formulation."""
    return _bio_engine.extract_biostimulant(
        dry_biomass_input_kg=req.dry_biomass_input_kg,
        ultrasonic_power_w=req.ultrasonic_power_w,
        sonication_minutes=req.sonication_minutes,
    )
