"""
REST API Endpoints for Struvite Phosphorus Recovery & Ammonia Stripping Loop.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.ammonia_stripping_loop import (
    AmmoniaStrippingLoopEngine,
    AmmoniaStrippingResult,
)
from backend.core.circular_npk_ledger import CircularNPKLedgerEngine, CircularNPKResult
from backend.core.struvite_crystallizer import (
    StruviteCrystallizerEngine,
    StruviteRecoveryResult,
)

router = APIRouter(prefix="/struvite-recovery", tags=["Struvite & Ammonia Nutrient Loop"])

_struvite_engine = StruviteCrystallizerEngine()
_nh3_engine = AmmoniaStrippingLoopEngine()
_npk_engine = CircularNPKLedgerEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_struvite_recovery_telemetry() -> dict[str, Any]:
    """Retrieves live struvite harvest, NH3 stripping, circular NPK balance, and ROI."""
    st = _struvite_engine.crystallize_struvite()
    nh3 = _nh3_engine.strip_ammonia()
    npk = _npk_engine.compute_npk_balance(
        struvite_harvest_kg_day=st.struvite_harvest_kg_day,
        ammonium_sulfate_kg_day=nh3.ammonium_sulfate_kg_day,
    )
    economics = _market.evaluate_struvite_recovery_roi(
        mineral_p_replaced_kg_day=npk.mineral_p_replaced_kg_day,
        mineral_n_replaced_kg_day=npk.mineral_n_replaced_kg_day,
    )
    return {
        "system_status": "STRUVITE_NPK_LOOP_ACTIVE",
        "struvite_crystallizer": st.model_dump(),
        "ammonia_stripping": nh3.model_dump(),
        "circular_npk": npk.model_dump(),
        "economics": economics,
    }


@router.post("/crystallize", response_model=StruviteRecoveryResult)
def crystallize(
    reactor_ph: float = 8.6,
    mg_p_molar_ratio: float = 1.3,
    influent_po4_mg_l: float = 420.0,
) -> StruviteRecoveryResult:
    """Simulates struvite crystallization from anaerobic digestate."""
    return _struvite_engine.crystallize_struvite(
        reactor_ph=reactor_ph,
        mg_p_molar_ratio=mg_p_molar_ratio,
        influent_po4_mg_l=influent_po4_mg_l,
    )


@router.post("/strip-ammonia", response_model=AmmoniaStrippingResult)
def strip_ammonia(
    digestate_tan_mg_l: float = 1650.0,
    stripper_temp_c: float = 42.0,
) -> AmmoniaStrippingResult:
    """Simulates hollow-fiber membrane NH3 capture."""
    return _nh3_engine.strip_ammonia(
        digestate_tan_mg_l=digestate_tan_mg_l,
        stripper_temp_c=stripper_temp_c,
    )


@router.post("/compute-npk-balance", response_model=CircularNPKResult)
def compute_npk_balance(
    struvite_harvest_kg_day: float = 11.0,
    ammonium_sulfate_kg_day: float = 84.0,
) -> CircularNPKResult:
    """Computes closed-loop N+P recovery mass balance."""
    return _npk_engine.compute_npk_balance(
        struvite_harvest_kg_day=struvite_harvest_kg_day,
        ammonium_sulfate_kg_day=ammonium_sulfate_kg_day,
    )
