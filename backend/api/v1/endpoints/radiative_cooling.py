"""
REST API Endpoints for Passive Radiative Sky Cooling & Sub-Ambient Dew Condenser.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.radiative_sky_cooling import (
    RadiativeCoolingResult,
    RadiativeSkyCoolingEngine,
)
from backend.core.subambient_dew_condenser import (
    DewCondenserResult,
    SubambientDewCondenserEngine,
)

router = APIRouter(prefix="/radiative-cooling", tags=["Passive Radiative Cooling & Dew"])

_sky_engine = RadiativeSkyCoolingEngine()
_dew_engine = SubambientDewCondenserEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_radiative_cooling_telemetry() -> dict[str, Any]:
    """Retrieves live 8-13 um radiative cooling flux, dew yield, and HVAC savings ROI."""
    sky = _sky_engine.compute_sky_cooling()
    dew = _dew_engine.harvest_dew()
    economics = _market.evaluate_radiative_cooling_roi(
        net_cooling_power_w_m2=sky.net_cooling_power_w_m2,
        total_harvested_liters=dew.total_harvested_liters,
    )
    return {
        "system_status": "RADIATIVE_COOLING_ACTIVE",
        "radiative_cooling": sky.model_dump(),
        "dew_condenser": dew.model_dump(),
        "economics": economics,
    }


@router.post("/compute-sky-cooling", response_model=RadiativeCoolingResult)
def compute_sky_cooling(
    ambient_air_temp_c: float = 31.0,
    cloud_cover_pct: float = 15.0,
    solar_reflectance_pct: float = 96.5,
) -> RadiativeCoolingResult:
    """Computes passive 8-13 um radiative cooling power."""
    return _sky_engine.compute_sky_cooling(
        ambient_air_temp_c=ambient_air_temp_c,
        cloud_cover_pct=cloud_cover_pct,
        solar_reflectance_pct=solar_reflectance_pct,
    )


@router.post("/harvest-dew", response_model=DewCondenserResult)
def harvest_dew(
    panel_surface_temp_c: float = 16.5,
    dew_point_temp_c: float = 20.8,
    condenser_area_m2: float = 150.0,
) -> DewCondenserResult:
    """Computes passive sub-ambient dew condensation yield."""
    return _dew_engine.harvest_dew(
        panel_surface_temp_c=panel_surface_temp_c,
        dew_point_temp_c=dew_point_temp_c,
        condenser_area_m2=condenser_area_m2,
    )
