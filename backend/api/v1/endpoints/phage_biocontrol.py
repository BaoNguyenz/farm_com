"""
REST API Endpoints for Bacteriophage Biocontrol & Quorum-Sensing Inhibitor.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.bacteriophage_lytic import BacteriophageLyticEngine, PhageLyticResult
from backend.core.quorum_sensing_blocker import (
    QuorumBlockerResult,
    QuorumSensingBlockerEngine,
)

router = APIRouter(prefix="/phage-biocontrol", tags=["Bacteriophage & Quorum-Sensing Biocontrol"])

_phage_engine = BacteriophageLyticEngine()
_quorum_engine = QuorumSensingBlockerEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_phage_biocontrol_telemetry() -> dict[str, Any]:
    """Retrieves live phage MOI lysis, AHL quorum silencing, and antibiotic-free ROI."""
    phage = _phage_engine.dose_phage_cocktail()
    quorum = _quorum_engine.quench_quorum(ahl_lactonase_u_ml=18.0)
    economics = _market.evaluate_phage_biocontrol_roi(
        wilt_bacteria_reduction_pct=phage.wilt_bacteria_reduction_pct,
        biofilm_disruption_pct=quorum.biofilm_disruption_pct,
    )
    return {
        "system_status": "PHAGE_BIOCONTROL_ACTIVE",
        "bacteriophage_lytic": phage.model_dump(),
        "quorum_blocker": quorum.model_dump(),
        "economics": economics,
    }


@router.post("/dose-phage", response_model=PhageLyticResult)
def dose_phage(
    phage_titer_pfu_ml: float = 1.5e8,
    pathogen_load_cfu_ml: float = 5.0e6,
) -> PhageLyticResult:
    """Computes lytic bacteriophage MOI and Ralstonia clearance."""
    return _phage_engine.dose_phage_cocktail(
        phage_titer_pfu_ml=phage_titer_pfu_ml,
        pathogen_load_cfu_ml=pathogen_load_cfu_ml,
    )


@router.post("/quench-quorum", response_model=QuorumBlockerResult)
def quench_quorum(
    ahl_lactonase_u_ml: float = 18.0,
    initial_ahl_nm: float = 140.0,
) -> QuorumBlockerResult:
    """Simulates AHL lactonase biofilm dispersal."""
    return _quorum_engine.quench_quorum(
        ahl_lactonase_u_ml=ahl_lactonase_u_ml,
        initial_ahl_nm=initial_ahl_nm,
    )
