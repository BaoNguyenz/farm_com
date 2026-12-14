"""
REST API Endpoints for 40 kHz Ultrasonic Dripper Cleaner & Pulse-Flush Manifold.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.pulse_flush_manifold import PulseFlushManifoldEngine, PulseFlushResult
from backend.core.ultrasonic_dripper_cleaner import (
    UltrasonicCleanerResult,
    UltrasonicDripperCleanerEngine,
)

router = APIRouter(prefix="/ultrasonic-manifold", tags=["Ultrasonic Dripper & Pulse Flush"])

_us_engine = UltrasonicDripperCleanerEngine()
_flush_engine = PulseFlushManifoldEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_ultrasonic_manifold_telemetry() -> dict[str, Any]:
    """Retrieves live 40 kHz biofilm detachment, pulse-flush CU, and ROI."""
    us = _us_engine.clean_manifold()
    flush = _flush_engine.flush_laterals()
    economics = _market.evaluate_ultrasonic_manifold_roi(
        biofilm_detachment_pct=us.biofilm_detachment_pct,
        christiansen_uniformity_pct=flush.christiansen_uniformity_pct,
    )
    return {
        "system_status": "ULTRASONIC_MANIFOLD_CLEAN",
        "ultrasonic_cleaner": us.model_dump(),
        "pulse_flush": flush.model_dump(),
        "economics": economics,
    }


@router.post("/clean-manifold", response_model=UltrasonicCleanerResult)
def clean_manifold(
    frequency_khz: float = 40.0,
    power_density_w_l: float = 22.0,
    sonication_minutes: float = 12.0,
) -> UltrasonicCleanerResult:
    """Simulates 40 kHz ultrasonic cavitation biofilm cleaning."""
    return _us_engine.clean_manifold(
        frequency_khz=frequency_khz,
        power_density_w_l=power_density_w_l,
        sonication_minutes=sonication_minutes,
    )


@router.post("/flush-laterals", response_model=PulseFlushResult)
def flush_laterals(
    scour_velocity_m_s: float = 0.85,
    flush_pulses_count: int = 6,
) -> PulseFlushResult:
    """Simulates hydraulic pulse-flushing of drip laterals."""
    return _flush_engine.flush_laterals(
        scour_velocity_m_s=scour_velocity_m_s,
        flush_pulses_count=flush_pulses_count,
    )
