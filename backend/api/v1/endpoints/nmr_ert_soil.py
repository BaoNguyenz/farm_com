"""
REST API Endpoints for NMR Soil Moisture Relaxometry & ERT Root Tomography.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.ert_root_tomography import (
    ERTRootTomographyEngine,
    ERTTomographyResult,
)
from backend.core.irrigation_precision_fusion import (
    IrrigationPrecisionFusionEngine,
    PrecisionFusionResult,
)
from backend.core.nmr_soil_moisture import (
    NMRSoilMoistureEngine,
    NMRSoilMoistureResult,
)

router = APIRouter(prefix="/nmr-ert-soil", tags=["NMR Relaxometry & ERT Tomography"])

_nmr_engine = NMRSoilMoistureEngine()
_ert_engine = ERTRootTomographyEngine()
_fusion_engine = IrrigationPrecisionFusionEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_nmr_ert_soil_telemetry() -> dict[str, Any]:
    """Retrieves live NMR mobile water, ERT bulk EC, fused irrigation depth, and ROI."""
    nmr = _nmr_engine.analyze_nmr_t2()
    ert = _ert_engine.invert_tomogram()
    fusion = _fusion_engine.fuse_nmr_ert(
        mobile_capillary_water_pct=nmr.mobile_capillary_water_pct,
        bulk_ec_ds_m=ert.bulk_ec_ds_m,
    )
    economics = _market.evaluate_nmr_ert_soil_roi(
        water_saved_vs_timer_pct=fusion.water_saved_vs_timer_pct,
        prescription_safe=fusion.prescription_safe,
    )
    return {
        "system_status": "NMR_ERT_FUSION_OPTIMAL",
        "nmr_moisture": nmr.model_dump(),
        "ert_tomography": ert.model_dump(),
        "precision_fusion": fusion.model_dump(),
        "economics": economics,
    }


@router.post("/analyze-nmr", response_model=NMRSoilMoistureResult)
def analyze_nmr(
    t2_mean_ms: float = 68.0,
    total_vwc_pct: float = 28.5,
    clay_fraction: float = 0.22,
) -> NMRSoilMoistureResult:
    """Separates clay-bound vs plant-available capillary water via NMR T2."""
    return _nmr_engine.analyze_nmr_t2(
        t2_mean_ms=t2_mean_ms,
        total_vwc_pct=total_vwc_pct,
        clay_fraction=clay_fraction,
    )


@router.post("/invert-ert", response_model=ERTTomographyResult)
def invert_ert(
    apparent_resistivity_ohm_m: float = 42.0,
    soil_temp_c: float = 22.0,
) -> ERTTomographyResult:
    """Inverts apparent resistivity into bulk EC."""
    return _ert_engine.invert_tomogram(
        apparent_resistivity_ohm_m=apparent_resistivity_ohm_m,
        soil_temp_c=soil_temp_c,
    )


@router.post("/fuse-prescription", response_model=PrecisionFusionResult)
def fuse_prescription(
    mobile_capillary_water_pct: float = 20.1,
    bulk_ec_ds_m: float = 1.26,
) -> PrecisionFusionResult:
    """Computes fused NMR+ERT precision irrigation depth."""
    return _fusion_engine.fuse_nmr_ert(
        mobile_capillary_water_pct=mobile_capillary_water_pct,
        bulk_ec_ds_m=bulk_ec_ds_m,
    )
