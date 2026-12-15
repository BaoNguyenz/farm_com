"""
REST API Endpoints for Enhanced Rock Weathering (ERW) Basalt & Bicarbonate CDR.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.basalt_rock_weathering import (
    BasaltRockWeatheringEngine,
    BasaltWeatheringResult,
)
from backend.core.bicarbonate_carbon_sink import (
    BicarbonateCarbonSinkEngine,
    BicarbonateSinkResult,
)
from backend.core.soil_ph_silicate_buffer import (
    SoilPHSilicateBufferEngine,
    SoilSilicateBufferResult,
)

router = APIRouter(prefix="/basalt-erw", tags=["Enhanced Rock Weathering & Carbon Sink"])

_basalt_engine = BasaltRockWeatheringEngine()
_cdr_engine = BicarbonateCarbonSinkEngine()
_ph_engine = SoilPHSilicateBufferEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_basalt_erw_telemetry() -> dict[str, Any]:
    """Retrieves live basalt ERW weathering, bicarbonate CDR, soil pH buffer, and ROI."""
    basalt = _basalt_engine.weather_basalt()
    cdr = _cdr_engine.compute_cdr_sink(
        basalt_dose_t_ha=basalt.basalt_dose_t_ha,
        annual_weathering_pct=basalt.annual_weathering_pct,
    )
    ph_buf = _ph_engine.buffer_soil_ph(weathered_basalt_t_ha=cdr.weathered_basalt_t_ha)
    economics = _market.evaluate_basalt_erw_roi(
        net_cdr_tco2_ha=cdr.net_cdr_tco2_ha,
        silica_released_kg_ha=basalt.silica_released_kg_ha,
        heavy_metal_safe=ph_buf.heavy_metal_safe,
    )
    return {
        "system_status": "BASALT_ERW_CDR_VERIFIED",
        "basalt_weathering": basalt.model_dump(),
        "bicarbonate_cdr": cdr.model_dump(),
        "soil_ph_buffer": ph_buf.model_dump(),
        "economics": economics,
    }


@router.post("/weather-basalt", response_model=BasaltWeatheringResult)
def weather_basalt(
    basalt_dose_t_ha: float = 25.0,
    particle_p80_um: float = 85.0,
) -> BasaltWeatheringResult:
    """Simulates crushed basalt silicate dissolution."""
    return _basalt_engine.weather_basalt(
        basalt_dose_t_ha=basalt_dose_t_ha,
        particle_p80_um=particle_p80_um,
    )


@router.post("/compute-cdr", response_model=BicarbonateSinkResult)
def compute_cdr(
    basalt_dose_t_ha: float = 25.0,
    annual_weathering_pct: float = 16.2,
    haul_distance_km: float = 35.0,
) -> BicarbonateSinkResult:
    """Calculates net bicarbonate CDR after grinding & haul emissions."""
    return _cdr_engine.compute_cdr_sink(
        basalt_dose_t_ha=basalt_dose_t_ha,
        annual_weathering_pct=annual_weathering_pct,
        haul_distance_km=haul_distance_km,
    )


@router.post("/buffer-ph", response_model=SoilSilicateBufferResult)
def buffer_ph(
    initial_soil_ph: float = 5.2,
    weathered_basalt_t_ha: float = 4.05,
    nickel_ppm: float = 38.0,
) -> SoilSilicateBufferResult:
    """Evaluates acid-soil pH buffering and trace-metal safety."""
    return _ph_engine.buffer_soil_ph(
        initial_soil_ph=initial_soil_ph,
        weathered_basalt_t_ha=weathered_basalt_t_ha,
        nickel_ppm=nickel_ppm,
    )
