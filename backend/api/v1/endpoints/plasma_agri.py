"""
REST API Endpoints for Plasma-Activated Water (PAW) & Cold Atmospheric Plasma Seed Priming.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.paw_generator import PAWGenerationResult, PAWGeneratorEngine
from backend.core.plasma_seed_primer import PlasmaSeedPrimerEngine, SeedPrimingResult

router = APIRouter(prefix="/plasma-agri", tags=["Plasma Agriculture & Seed Priming"])

_paw_engine = PAWGeneratorEngine()
_primer_engine = PlasmaSeedPrimerEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_plasma_agri_telemetry() -> dict[str, Any]:
    """Retrieves live PAW RONS chemistry, CAP seed priming, and chemical-savings ROI."""
    paw = _paw_engine.activate_water()
    seed = _primer_engine.prime_seeds()
    economics = _market.evaluate_plasma_agri_roi(
        germination_boost_pct=seed.germination_boost_pct,
        pathogen_log_reduction=paw.pathogen_log_reduction,
    )
    return {
        "system_status": "PLASMA_AGRI_OPTIMAL",
        "paw_telemetry": paw.model_dump(),
        "seed_priming": seed.model_dump(),
        "economics": economics,
    }


@router.post("/activate-water", response_model=PAWGenerationResult)
def activate_water(
    discharge_power_w: float = 180.0,
    treatment_time_min: float = 15.0,
    water_volume_l: float = 20.0,
) -> PAWGenerationResult:
    """Simulates DBD Plasma-Activated Water generation."""
    return _paw_engine.activate_water(
        discharge_power_w=discharge_power_w,
        treatment_time_min=treatment_time_min,
        water_volume_l=water_volume_l,
    )


@router.post("/prime-seeds", response_model=SeedPrimingResult)
def prime_seeds(
    crop_species: str = "Fragaria_ananassa",
    exposure_seconds: float = 45.0,
    gas_temperature_c: float = 31.5,
) -> SeedPrimingResult:
    """Simulates Cold Atmospheric Plasma seed priming."""
    return _primer_engine.prime_seeds(
        crop_species=crop_species,
        exposure_seconds=exposure_seconds,
        gas_temperature_c=gas_temperature_c,
    )
