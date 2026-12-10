"""
REST API Endpoints for Piezoelectric Raindrop Energy Harvesting & Hail Kinetic Shield.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.hail_kinetic_shield import HailKineticShieldEngine, HailShieldResult
from backend.core.piezo_rain_harvester import PiezoRainHarvesterEngine, PiezoRainResult

router = APIRouter(prefix="/piezo-weather", tags=["Piezoelectric Rain & Hail Shield"])

_rain_engine = PiezoRainHarvesterEngine()
_hail_engine = HailKineticShieldEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_piezo_weather_telemetry() -> dict[str, Any]:
    """Retrieves live raindrop kinetic harvest, hail glazing protection, and ROI."""
    rain = _rain_engine.harvest_rain_energy()
    hail = _hail_engine.assess_hail_impact()
    economics = _market.evaluate_piezo_weather_roi(
        harvested_power_w=rain.harvested_power_w,
        glazing_intact=hail.glazing_intact,
    )
    return {
        "system_status": "PIEZO_WEATHER_ACTIVE",
        "piezo_rain": rain.model_dump(),
        "hail_shield": hail.model_dump(),
        "economics": economics,
    }


@router.post("/harvest-rain", response_model=PiezoRainResult)
def harvest_rain(
    rain_rate_mm_h: float = 28.0,
    roof_area_m2: float = 120.0,
) -> PiezoRainResult:
    """Simulates PVDF raindrop kinetic energy harvesting."""
    return _rain_engine.harvest_rain_energy(rain_rate_mm_h=rain_rate_mm_h, roof_area_m2=roof_area_m2)


@router.post("/assess-hail", response_model=HailShieldResult)
def assess_hail(
    hail_diameter_mm: float = 8.0,
    impacts_per_m2_min: int = 15,
    shield_armed: bool = True,
) -> HailShieldResult:
    """Assesses hailstone kinetic energy and automated shield deployment."""
    return _hail_engine.assess_hail_impact(
        hail_diameter_mm=hail_diameter_mm,
        impacts_per_m2_min=impacts_per_m2_min,
        shield_armed=shield_armed,
    )
