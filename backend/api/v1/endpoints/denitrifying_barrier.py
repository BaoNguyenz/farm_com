"""
REST API Endpoints for Woodchip Denitrifying Bioreactor & Nitrate Runoff Barrier.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.n2o_incomplete_guard import N2OGuardResult, N2OIncompleteGuardEngine
from backend.core.woodchip_denitrifier import (
    WoodchipDenitrifierEngine,
    WoodchipDenitrifierResult,
)

router = APIRouter(prefix="/denitrifying-barrier", tags=["Woodchip Denitrifying Runoff Barrier"])

_denit_engine = WoodchipDenitrifierEngine()
_n2o_engine = N2OIncompleteGuardEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_denitrifying_barrier_telemetry() -> dict[str, Any]:
    """Retrieves live woodchip nitrate removal, N2O safety, and watershed ROI."""
    denit = _denit_engine.denitrify_runoff()
    n2o = _n2o_engine.check_n2o_safety()
    economics = _market.evaluate_denitrifying_barrier_roi(
        nitrate_removal_pct=denit.nitrate_removal_pct,
        complete_n2_reduction=n2o.complete_n2_reduction,
    )
    return {
        "system_status": "DENITRIFYING_BARRIER_COMPLIANT",
        "woodchip_denitrifier": denit.model_dump(),
        "n2o_guard": n2o.model_dump(),
        "economics": economics,
    }


@router.post("/denitrify", response_model=WoodchipDenitrifierResult)
def denitrify(
    influent_no3_n_mg_l: float = 34.0,
    hydraulic_retention_hours: float = 10.5,
) -> WoodchipDenitrifierResult:
    """Simulates anaerobic woodchip denitrification of drainage runoff."""
    return _denit_engine.denitrify_runoff(
        influent_no3_n_mg_l=influent_no3_n_mg_l,
        hydraulic_retention_hours=hydraulic_retention_hours,
    )


@router.post("/check-n2o", response_model=N2OGuardResult)
def check_n2o(
    bioreactor_orp_mv: float = -125.0,
    dissolved_oxygen_mg_l: float = 0.35,
) -> N2OGuardResult:
    """Evaluates ORP & DO window for complete N2 reduction."""
    return _n2o_engine.check_n2o_safety(
        bioreactor_orp_mv=bioreactor_orp_mv,
        dissolved_oxygen_mg_l=dissolved_oxygen_mg_l,
    )
