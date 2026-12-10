"""
REST API Endpoints for Ultra-Weak Biophoton Emission & PAM Chlorophyll Fluorescence.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.biophoton_emission import (
    BiophotonEmissionEngine,
    BiophotonEmissionResult,
)
from backend.core.chlorophyll_pam_yield import (
    ChlorophyllPAMResult,
    ChlorophyllPAMYieldEngine,
)
from backend.core.photooxidative_ros_guard import (
    PhotooxidativeROSGuardEngine,
    ROSGuardResult,
)

router = APIRouter(prefix="/biophoton-pam", tags=["Biophoton Emission & PAM PSII Yield"])

_upe_engine = BiophotonEmissionEngine()
_pam_engine = ChlorophyllPAMYieldEngine()
_ros_engine = PhotooxidativeROSGuardEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_biophoton_pam_telemetry() -> dict[str, Any]:
    """Retrieves live biophoton UPE, PAM Fv/Fm quantum yield, ROS guard, and ROI."""
    upe = _upe_engine.measure_biophotons()
    pam = _pam_engine.analyze_psii_yield()
    ros = _ros_engine.evaluate_ros_guard(
        photon_flux_cps_cm2=upe.photon_flux_cps_cm2,
        fv_fm_ratio=pam.fv_fm_ratio,
    )
    economics = _market.evaluate_biophoton_pam_roi(
        fv_fm_ratio=pam.fv_fm_ratio,
        chloroplast_safe=ros.chloroplast_safe,
    )
    return {
        "system_status": "BIOPHOTON_PAM_HOMEOSTASIS",
        "biophoton_emission": upe.model_dump(),
        "chlorophyll_pam": pam.model_dump(),
        "ros_guard": ros.model_dump(),
        "economics": economics,
    }


@router.post("/measure-biophotons", response_model=BiophotonEmissionResult)
def measure_biophotons(
    photon_flux_cps_cm2: float = 68.0,
    dark_adaptation_min: float = 20.0,
) -> BiophotonEmissionResult:
    """Measures leaf ultra-weak biophoton emission."""
    return _upe_engine.measure_biophotons(
        photon_flux_cps_cm2=photon_flux_cps_cm2,
        dark_adaptation_min=dark_adaptation_min,
    )


@router.post("/analyze-psii", response_model=ChlorophyllPAMResult)
def analyze_psii(
    fo_minimal_fluo: float = 180.0,
    fm_maximal_fluo: float = 950.0,
    fm_prime_light: float = 620.0,
) -> ChlorophyllPAMResult:
    """Analyzes PAM chlorophyll fluorescence Fv/Fm and NPQ."""
    return _pam_engine.analyze_psii_yield(
        fo_minimal_fluo=fo_minimal_fluo,
        fm_maximal_fluo=fm_maximal_fluo,
        fm_prime_light=fm_prime_light,
    )


@router.post("/evaluate-ros-guard", response_model=ROSGuardResult)
def evaluate_ros_guard(
    photon_flux_cps_cm2: float = 68.0,
    fv_fm_ratio: float = 0.811,
) -> ROSGuardResult:
    """Evaluates composite ROS stress and shade/antioxidant mitigation."""
    return _ros_engine.evaluate_ros_guard(
        photon_flux_cps_cm2=photon_flux_cps_cm2,
        fv_fm_ratio=fv_fm_ratio,
    )
