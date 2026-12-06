"""
REST API Endpoints for Acoustic Xylem Cavitation & Vibro-Pest Detection.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.acoustic_cavitation import (
    AcousticCavitationEngine,
    AcousticCavitationResult,
)
from backend.core.vibro_pest_detector import VibroPestDetectorEngine, VibroPestResult

router = APIRouter(prefix="/acoustic-sensing", tags=["Acoustic Cavitation & Vibro-Pest"])

_cav_engine = AcousticCavitationEngine()
_vibro_engine = VibroPestDetectorEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_acoustic_sensing_telemetry() -> dict[str, Any]:
    """Retrieves live ultrasonic xylem cavitation, vibro-pest SNR, and protection ROI."""
    cav = _cav_engine.evaluate_cavitation(ultrasonic_events_per_hour=12)
    vibro = _vibro_engine.analyze_stem_vibrations(chewing_band_power_db=-62.0, wind_noise_floor_db=-65.0)
    economics = _market.evaluate_acoustic_sensing_roi()
    return {
        "system_status": "ACOUSTIC_VIBRO_MONITORING",
        "cavitation": cav.model_dump(),
        "vibro_pest": vibro.model_dump(),
        "economics": economics,
    }


@router.post("/evaluate-cavitation", response_model=AcousticCavitationResult)
def evaluate_cavitation(ultrasonic_events_per_hour: int = 12) -> AcousticCavitationResult:
    """Evaluates ultrasonic xylem embolism and PLC loss."""
    return _cav_engine.evaluate_cavitation(ultrasonic_events_per_hour=ultrasonic_events_per_hour)


@router.post("/analyze-vibrations", response_model=VibroPestResult)
def analyze_vibrations(chewing_band_power_db: float = -48.0, wind_noise_floor_db: float = -65.0) -> VibroPestResult:
    """Evaluates stem-borer chewing SNR vs wind noise."""
    return _vibro_engine.analyze_stem_vibrations(
        chewing_band_power_db=chewing_band_power_db,
        wind_noise_floor_db=wind_noise_floor_db,
    )
