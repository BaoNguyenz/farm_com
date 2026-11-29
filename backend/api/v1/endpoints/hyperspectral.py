"""
REST API Endpoints for Hyperspectral Narrow-Band Indices & Chlorophyll Fluorescence.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.core.chlorophyll_fluorescence import (
    ChlorophyllFluorescenceEngine,
    FluorescenceTelemetry,
)
from backend.core.hyperspectral_indices import (
    HyperspectralAnalysisResult,
    HyperspectralBands,
    HyperspectralIndicesEngine,
)

router = APIRouter(prefix="/hyperspectral", tags=["Hyperspectral & Chlorophyll Fluorescence"])

_hyper_engine = HyperspectralIndicesEngine()
_fluor_engine = ChlorophyllFluorescenceEngine()
_agronomist = AgronomistAgent()
_market = MarketAgent()


class FluorescenceRequest(BaseModel):
    """Payload to evaluate PAM fluorometry and SIF760."""
    f0_dark: float = Field(180.0, gt=0.0)
    fm_dark: float = Field(920.0, gt=0.0)
    fs_steady: float = Field(340.0, gt=0.0)
    fm_prime: float = Field(680.0, gt=0.0)
    par_umol_m2_s: float = Field(850.0, ge=0.0)


@router.get("/telemetry")
def get_hyperspectral_telemetry() -> dict[str, Any]:
    """Retrieves live hyperspectral PRI/NDNI/REIP, PSII Fv/Fm fluorescence, and ROI."""
    spectral = _hyper_engine.analyze_canopy(HyperspectralBands())
    fluor = _fluor_engine.evaluate_fluorescence()
    audit = _agronomist.audit_hyperspectral_fluorescence(
        diagnosis=spectral.diagnosis.value,
        fv_fm=fluor.fv_fm_max_quantum_yield,
        pri=spectral.pri,
        reip_nm=spectral.reip_nm,
    )
    economics = _market.evaluate_hyperspectral_early_detection_roi(farm_area_ha=3.0)

    return {
        "sensor_status": "HYPERSPECTRAL_SIF_ONLINE",
        "spectral_indices": spectral.model_dump(),
        "fluorescence": fluor.model_dump(),
        "stress_audit": audit,
        "economics": economics,
    }


@router.post("/analyze-canopy", response_model=HyperspectralAnalysisResult)
def analyze_hyperspectral_canopy(bands: HyperspectralBands) -> HyperspectralAnalysisResult:
    """Computes PRI, NDNI, PSRI, WBI, and REIP from narrow-band reflectance."""
    return _hyper_engine.analyze_canopy(bands)


@router.post("/evaluate-fluorescence", response_model=FluorescenceTelemetry)
def evaluate_chlorophyll_fluorescence(req: FluorescenceRequest) -> FluorescenceTelemetry:
    """Computes Fv/Fm, Phi_PSII, ETR, NPQ, and SIF760."""
    return _fluor_engine.evaluate_fluorescence(
        f0_dark=req.f0_dark,
        fm_dark=req.fm_dark,
        fs_steady=req.fs_steady,
        fm_prime=req.fm_prime,
        par_umol_m2_s=req.par_umol_m2_s,
    )
