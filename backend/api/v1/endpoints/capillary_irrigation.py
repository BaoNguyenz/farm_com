"""
REST API Endpoints for Sub-Surface Capillary Wick Irrigation & Tensiometer.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.capillary_wick_irrigation import (
    CapillaryWickIrrigationEngine,
    CapillaryWickResult,
)
from backend.core.matric_potential_tensiometer import (
    MatricPotentialResult,
    MatricPotentialTensiometerEngine,
)

router = APIRouter(prefix="/capillary-irrigation", tags=["Capillary Wick & Matric Potential"])

_wick_engine = CapillaryWickIrrigationEngine()
_tens_engine = MatricPotentialTensiometerEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_capillary_irrigation_telemetry() -> dict[str, Any]:
    """Retrieves live zero-pump capillary wick delivery, matric tension, and ROI."""
    wick = _wick_engine.deliver_capillary_water()
    tens = _tens_engine.read_tensiometer()
    economics = _market.evaluate_capillary_irrigation_roi(
        water_use_efficiency_pct=wick.water_use_efficiency_pct,
        tension_optimal=tens.tension_optimal,
    )
    return {
        "system_status": "CAPILLARY_WICK_EQUILIBRIUM",
        "capillary_wick": wick.model_dump(),
        "matric_tensiometer": tens.model_dump(),
        "economics": economics,
    }


@router.post("/deliver-water", response_model=CapillaryWickResult)
def deliver_water(
    wick_lift_height_cm: float = 14.0,
    crop_et_demand_mm_day: float = 4.8,
) -> CapillaryWickResult:
    """Simulates passive geotextile capillary wick irrigation."""
    return _wick_engine.deliver_capillary_water(
        wick_lift_height_cm=wick_lift_height_cm,
        crop_et_demand_mm_day=crop_et_demand_mm_day,
    )


@router.post("/read-tensiometer", response_model=MatricPotentialResult)
def read_tensiometer(
    matric_suction_kpa: float = -18.5,
) -> MatricPotentialResult:
    """Evaluates root-zone matric suction and cavitation risk."""
    return _tens_engine.read_tensiometer(matric_suction_kpa=matric_suction_kpa)
