"""
REST API Endpoints for Quantum-Dot Spectrum-Shifting Film & Photonic PAR Optimizer.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.photonic_par_optimizer import (
    PhotonicPAROptimizerEngine,
    PhotonicPARResult,
)
from backend.core.quantum_dot_film import QuantumDotFilmEngine, QuantumDotFilmResult

router = APIRouter(prefix="/quantum-photonics", tags=["Quantum-Dot Film & Photonic PAR"])

_qd_engine = QuantumDotFilmEngine()
_par_engine = PhotonicPAROptimizerEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_quantum_photonics_telemetry() -> dict[str, Any]:
    """Retrieves live QD 660nm conversion, canopy DLI optimization, and LED kWh savings."""
    qd = _qd_engine.convert_spectrum()
    par = _par_engine.optimize_ppfd(qd_converted_umol=qd.converted_red_660nm_umol)
    economics = _market.evaluate_quantum_photonics_roi(
        led_energy_saved_pct=par.led_energy_saved_pct,
        par_gain_pct=qd.par_gain_pct,
    )
    return {
        "system_status": "QUANTUM_PHOTONICS_ACTIVE",
        "quantum_dot_film": qd.model_dump(),
        "photonic_par": par.model_dump(),
        "economics": economics,
    }


@router.post("/convert-spectrum", response_model=QuantumDotFilmResult)
def convert_spectrum(
    incident_uv_green_umol: float = 340.0,
    quantum_yield_pct: float = 82.0,
    incident_blue_umol: float = 180.0,
) -> QuantumDotFilmResult:
    """Simulates CuInS2/ZnS quantum-dot UV/green -> 660nm red conversion."""
    return _qd_engine.convert_spectrum(
        incident_uv_green_umol=incident_uv_green_umol,
        quantum_yield_pct=quantum_yield_pct,
        incident_blue_umol=incident_blue_umol,
    )


@router.post("/optimize-ppfd", response_model=PhotonicPARResult)
def optimize_ppfd(
    solar_par_umol: float = 310.0,
    qd_converted_umol: float = 117.1,
) -> PhotonicPARResult:
    """Optimizes supplemental LED PPFD and Daily Light Integral."""
    return _par_engine.optimize_ppfd(
        solar_par_umol=solar_par_umol,
        qd_converted_umol=qd_converted_umol,
    )
