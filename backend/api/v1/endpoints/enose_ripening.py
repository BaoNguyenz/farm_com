"""
REST API Endpoints for Electronic Nose (E-Nose) VOC & Ethylene Ripening Control.
"""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.agents.market import MarketAgent
from backend.core.enose_voc_array import ENoseTelemetry, ENoseVOCArrayEngine
from backend.core.ethylene_kinetics import (
    EthyleneKineticsEngine,
    EthyleneRipeningResult,
)

router = APIRouter(prefix="/enose-ripening", tags=["E-Nose VOC & Ethylene Ripening"])

_eth_engine = EthyleneKineticsEngine()
_enose_engine = ENoseVOCArrayEngine()
_market = MarketAgent()


class EthyleneRequest(BaseModel):
    """Payload to simulate ethylene ripening and 1-MCP protection."""
    storage_temp_c: float = Field(4.0, ge=-2.0, le=35.0)
    storage_days: float = Field(5.0, ge=0.0, le=60.0)
    one_mcp_treated: bool = True


class ENoseRequest(BaseModel):
    """Payload to evaluate E-Nose MOS VOC channels."""
    ethanol_ppm: float = Field(0.8, ge=0.0)
    acetaldehyde_ppm: float = Field(0.3, ge=0.0)
    ethyl_acetate_ppm: float = Field(0.2, ge=0.0)


@router.get("/telemetry")
def get_enose_ripening_telemetry() -> dict[str, Any]:
    """Retrieves live ethylene 1-MCP state, E-Nose VOC score, and storage ROI."""
    eth = _eth_engine.simulate_ethylene_state()
    voc = _enose_engine.evaluate_voc_signature()
    economics = _market.evaluate_enose_storage_roi(stored_lot_kg=1500.0)
    return {
        "storage_status": "ENOSE_1MCP_MONITORING",
        "ethylene": eth.model_dump(),
        "enose_voc": voc.model_dump(),
        "economics": economics,
    }


@router.post("/simulate-ethylene", response_model=EthyleneRipeningResult)
def simulate_ethylene(req: EthyleneRequest) -> EthyleneRipeningResult:
    """Simulates ethylene synthesis and firmness retention."""
    return _eth_engine.simulate_ethylene_state(
        storage_temp_c=req.storage_temp_c,
        storage_days=req.storage_days,
        one_mcp_treated=req.one_mcp_treated,
    )


@router.post("/evaluate-voc", response_model=ENoseTelemetry)
def evaluate_voc(req: ENoseRequest) -> ENoseTelemetry:
    """Evaluates E-Nose MOS sensor readings for early spoilage."""
    return _enose_engine.evaluate_voc_signature(
        ethanol_ppm=req.ethanol_ppm,
        acetaldehyde_ppm=req.acetaldehyde_ppm,
        ethyl_acetate_ppm=req.ethyl_acetate_ppm,
    )
