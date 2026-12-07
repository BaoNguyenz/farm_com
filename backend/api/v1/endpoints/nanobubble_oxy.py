"""
REST API Endpoints for Ultrafine O2 Nanobubble Irrigation & Root Hypoxia Rescue.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.nanobubble_oxygen import (
    NanobubbleOxygenEngine,
    NanobubbleOxygenResult,
)
from backend.core.root_hypoxia_rescue import (
    RootHypoxiaRescueEngine,
    RootHypoxiaResult,
)

router = APIRouter(prefix="/nanobubble-oxy", tags=["Nanobubble O2 Irrigation & Root Rescue"])

_nano_engine = NanobubbleOxygenEngine()
_rescue_engine = RootHypoxiaRescueEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_nanobubble_oxy_telemetry() -> dict[str, Any]:
    """Retrieves live O2 nanobubble supersaturation, root DO recovery, and ROI."""
    nano = _nano_engine.generate_nanobubbles()
    rescue = _rescue_engine.rescue_root_zone(irrigated_do_mg_l=nano.dissolved_oxygen_mg_l)
    economics = _market.evaluate_nanobubble_oxy_roi(
        pythium_suppression_pct=rescue.pythium_suppression_pct,
        root_respiration_gain_pct=rescue.root_respiration_gain_pct,
    )
    return {
        "system_status": "NANOBUBBLE_OXY_OPTIMAL",
        "nanobubble_generator": nano.model_dump(),
        "root_hypoxia_rescue": rescue.model_dump(),
        "economics": economics,
    }


@router.post("/generate-nanobubbles", response_model=NanobubbleOxygenResult)
def generate_nanobubbles(
    oxygen_flow_l_min: float = 2.4,
    water_flow_l_min: float = 40.0,
    pump_pressure_bar: float = 4.2,
) -> NanobubbleOxygenResult:
    """Simulates O2 nanobubble injection."""
    return _nano_engine.generate_nanobubbles(
        oxygen_flow_l_min=oxygen_flow_l_min,
        water_flow_l_min=water_flow_l_min,
        pump_pressure_bar=pump_pressure_bar,
    )


@router.post("/rescue-root-zone", response_model=RootHypoxiaResult)
def rescue_root_zone(
    baseline_root_do_mg_l: float = 2.8,
    irrigated_do_mg_l: float = 28.0,
    substrate_porosity: float = 0.58,
) -> RootHypoxiaResult:
    """Simulates rhizosphere DO recovery and Pythium suppression."""
    return _rescue_engine.rescue_root_zone(
        baseline_root_do_mg_l=baseline_root_do_mg_l,
        irrigated_do_mg_l=irrigated_do_mg_l,
        substrate_porosity=substrate_porosity,
    )
