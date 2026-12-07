"""
REST API Endpoints for Magneto-Hydrodynamic (MHD) Descaling & Magnetic Bio-Stimulation.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.magnetic_biostim import MagneticBiostimEngine, MagneticBiostimResult
from backend.core.mhd_descaling import MHDDescalingEngine, MHDDescalingResult

router = APIRouter(prefix="/mhd-irrigation", tags=["MHD Descaling & Magnetic Bio-Stimulation"])

_mhd_engine = MHDDescalingEngine()
_biostim_engine = MagneticBiostimEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_mhd_irrigation_telemetry() -> dict[str, Any]:
    """Retrieves live MHD aragonite descaling, magnetic bio-stimulation, and ROI."""
    descaling = _mhd_engine.evaluate_descaling()
    biostim = _biostim_engine.stimulate_crop()
    economics = _market.evaluate_mhd_irrigation_roi(
        clog_reduction_pct=descaling.emitter_clog_reduction_pct,
        water_uptake_gain_pct=biostim.water_uptake_gain_pct,
    )
    return {
        "system_status": "MHD_IRRIGATION_ACTIVE",
        "mhd_descaling": descaling.model_dump(),
        "magnetic_biostim": biostim.model_dump(),
        "economics": economics,
    }


@router.post("/evaluate-descaling", response_model=MHDDescalingResult)
def evaluate_descaling(
    magnetic_flux_tesla: float = 0.65,
    flow_velocity_m_s: float = 1.8,
    water_hardness_ppm: float = 320.0,
) -> MHDDescalingResult:
    """Computes Lorentz-force CaCO3 aragonite conversion and clog reduction."""
    return _mhd_engine.evaluate_descaling(
        magnetic_flux_tesla=magnetic_flux_tesla,
        flow_velocity_m_s=flow_velocity_m_s,
        water_hardness_ppm=water_hardness_ppm,
    )


@router.post("/stimulate-crop", response_model=MagneticBiostimResult)
def stimulate_crop(
    magnetic_flux_mt: float = 180.0,
    exposure_minutes: float = 12.0,
) -> MagneticBiostimResult:
    """Evaluates magnetized irrigation water bio-stimulation."""
    return _biostim_engine.stimulate_crop(
        magnetic_flux_mt=magnetic_flux_mt,
        exposure_minutes=exposure_minutes,
    )
