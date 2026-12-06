"""
REST API Endpoints for Granier Sap Flow & Leaf Turgor Patch Sensing.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.leaf_turgor_patch import LeafTurgorPatchEngine, LeafTurgorResult
from backend.core.sap_flow_granier import SapFlowGranierEngine, SapFlowResult

router = APIRouter(prefix="/sap-flow", tags=["Granier Sap Flow & Leaf Turgor"])

_sap_engine = SapFlowGranierEngine()
_turgor_engine = LeafTurgorPatchEngine()
_market = MarketAgent()


class SapFlowRequest(BaseModel):
    """Payload to compute Granier sap flux."""
    delta_t_max_c: float = Field(12.5, gt=0.0)
    delta_t_measured_c: float = Field(7.2, gt=0.0)
    sapwood_area_cm2: float = Field(18.0, gt=0.0)


@router.get("/telemetry")
def get_sap_flow_telemetry() -> dict[str, Any]:
    """Retrieves live sap flux, leaf turgor, and water savings."""
    sap = _sap_engine.compute_sap_flow()
    turgor = _turgor_engine.evaluate_leaf_turgor()
    economics = _market.evaluate_sap_flow_irrigation_roi()
    return {
        "system_status": "SAP_FLOW_TURGOR_ACTIVE",
        "sap_flow": sap.model_dump(),
        "leaf_turgor": turgor.model_dump(),
        "economics": economics,
    }


@router.post("/compute-sap-flow", response_model=SapFlowResult)
def compute_sap_flow(req: SapFlowRequest) -> SapFlowResult:
    """Calculates Granier sap flux density and transpiration."""
    return _sap_engine.compute_sap_flow(
        delta_t_max_c=req.delta_t_max_c,
        delta_t_measured_c=req.delta_t_measured_c,
        sapwood_area_cm2=req.sapwood_area_cm2,
    )


@router.post("/evaluate-turgor", response_model=LeafTurgorResult)
def evaluate_turgor(patch_pressure_pp_kpa: float = 32.0) -> LeafTurgorResult:
    """Evaluates leaf patch clamp pressure and drought urgency."""
    return _turgor_engine.evaluate_leaf_turgor(patch_pressure_pp_kpa=patch_pressure_pp_kpa)
