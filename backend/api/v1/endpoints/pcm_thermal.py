"""
REST API Endpoints for Phase-Change Material (PCM) Thermal Battery & Frost Guard.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.diurnal_heat_shifter import (
    DiurnalHeatShifterEngine,
    DiurnalShiftResult,
)
from backend.core.nighttime_frost_guard import (
    FrostGuardResult,
    NighttimeFrostGuardEngine,
)
from backend.core.pcm_thermal_battery import PCMBatteryResult, PCMThermalBatteryEngine

router = APIRouter(prefix="/pcm-thermal", tags=["PCM Thermal Battery & Frost Guard"])

_pcm_engine = PCMThermalBatteryEngine()
_frost_engine = NighttimeFrostGuardEngine()
_shift_engine = DiurnalHeatShifterEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_pcm_thermal_telemetry() -> dict[str, Any]:
    """Retrieves live PCM latent heat SoC, nighttime frost guard, diurnal shift, and ROI."""
    pcm = _pcm_engine.evaluate_pcm_battery()
    frost = _frost_engine.guard_nighttime_temp(stored_latent_kwh=pcm.stored_latent_kwh)
    shift = _shift_engine.compute_diurnal_shift(
        stored_latent_kwh=pcm.stored_latent_kwh,
        peak_temp_shaved_c=pcm.peak_temp_shaved_c,
    )
    economics = _market.evaluate_pcm_thermal_roi(
        grid_electricity_saved_kwh=shift.grid_electricity_saved_kwh,
        chilling_injury_prevented=frost.chilling_injury_prevented,
    )
    return {
        "system_status": "PCM_THERMAL_BUFFER_ACTIVE",
        "pcm_battery": pcm.model_dump(),
        "frost_guard": frost.model_dump(),
        "diurnal_shift": shift.model_dump(),
        "economics": economics,
    }


@router.post("/evaluate-pcm", response_model=PCMBatteryResult)
def evaluate_pcm(
    pcm_mass_kg: float = 1200.0,
    melt_temp_c: float = 24.0,
    ambient_temp_c: float = 28.5,
    initial_soc_pct: float = 40.0,
) -> PCMBatteryResult:
    """Simulates PCM melting/freezing latent heat storage."""
    return _pcm_engine.evaluate_pcm_battery(
        pcm_mass_kg=pcm_mass_kg,
        melt_temp_c=melt_temp_c,
        ambient_temp_c=ambient_temp_c,
        initial_soc_pct=initial_soc_pct,
    )


@router.post("/guard-frost", response_model=FrostGuardResult)
def guard_frost(
    outside_night_temp_c: float = 9.5,
    stored_latent_kwh: float = 50.8,
) -> FrostGuardResult:
    """Evaluates nighttime passive PCM heating autonomy."""
    return _frost_engine.guard_nighttime_temp(
        outside_night_temp_c=outside_night_temp_c,
        stored_latent_kwh=stored_latent_kwh,
    )


@router.post("/compute-shift", response_model=DiurnalShiftResult)
def compute_shift(
    stored_latent_kwh: float = 50.8,
    peak_temp_shaved_c: float = 2.8,
) -> DiurnalShiftResult:
    """Computes daily HVAC electricity & CO2 savings."""
    return _shift_engine.compute_diurnal_shift(
        stored_latent_kwh=stored_latent_kwh,
        peak_temp_shaved_c=peak_temp_shaved_c,
    )
