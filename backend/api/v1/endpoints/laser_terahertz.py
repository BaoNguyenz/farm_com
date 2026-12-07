"""
REST API Endpoints for Autonomous Laser Weeding & Terahertz Leaf Hydration.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.laser_weeding import LaserWeedingEngine, LaserWeedingResult
from backend.core.terahertz_hydration import (
    TerahertzHydrationEngine,
    TerahertzHydrationResult,
)

router = APIRouter(prefix="/laser-terahertz", tags=["Laser Weeding & Terahertz Sensing"])

_laser_engine = LaserWeedingEngine()
_thz_engine = TerahertzHydrationEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_laser_terahertz_telemetry() -> dict[str, Any]:
    """Retrieves live laser meristem ablation, THz leaf hydration, and herbicide-free ROI."""
    laser = _laser_engine.ablate_weed()
    thz = _thz_engine.measure_leaf_hydration()
    economics = _market.evaluate_laser_terahertz_roi(
        ablation_efficiency_pct=laser.ablation_efficiency_pct,
        weeds_ablated_count=1250,
    )
    return {
        "system_status": "LASER_THZ_ACTIVE",
        "laser_weeding": laser.model_dump(),
        "terahertz_hydration": thz.model_dump(),
        "economics": economics,
    }


@router.post("/ablate-weed", response_model=LaserWeedingResult)
def ablate_weed(
    laser_power_w: float = 150.0,
    pulse_duration_ms: float = 180.0,
    weed_stem_diameter_mm: float = 2.8,
    crop_clearance_mm: float = 24.0,
) -> LaserWeedingResult:
    """Computes laser meristem ablation energy and crop clearance safety."""
    return _laser_engine.ablate_weed(
        laser_power_w=laser_power_w,
        pulse_duration_ms=pulse_duration_ms,
        weed_stem_diameter_mm=weed_stem_diameter_mm,
        crop_clearance_mm=crop_clearance_mm,
    )


@router.post("/measure-hydration", response_model=TerahertzHydrationResult)
def measure_hydration(
    frequency_thz: float = 0.52,
    transmission_ratio: float = 0.24,
) -> TerahertzHydrationResult:
    """Measures non-contact leaf relative water content via THz spectroscopy."""
    return _thz_engine.measure_leaf_hydration(
        frequency_thz=frequency_thz,
        transmission_ratio=transmission_ratio,
    )
