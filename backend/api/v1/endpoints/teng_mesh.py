"""
REST API Endpoints for Leaf-Sway TENG & Self-Powered Canopy Sensor Mesh.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.canopy_teng import CanopyTENGEngine, CanopyTENGResult
from backend.core.supercap_sensor_node import (
    SupercapNodeResult,
    SupercapSensorNodeEngine,
)

router = APIRouter(prefix="/teng-mesh", tags=["Triboelectric Canopy TENG Mesh"])

_teng_engine = CanopyTENGEngine()
_node_engine = SupercapSensorNodeEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_teng_mesh_telemetry() -> dict[str, Any]:
    """Retrieves live TENG power harvesting, supercap LoRaWAN budget, and battery-replacement ROI."""
    teng = _teng_engine.harvest_energy()
    node = _node_engine.evaluate_node_budget(harvested_power_mw=teng.harvested_power_mw)
    economics = _market.evaluate_teng_mesh_roi(
        active_leaf_patches=teng.active_leaf_patches,
        mesh_online=node.mesh_online,
    )
    return {
        "system_status": "TENG_MESH_ONLINE",
        "canopy_teng": teng.model_dump(),
        "supercap_node": node.model_dump(),
        "economics": economics,
    }


@router.post("/harvest-energy", response_model=CanopyTENGResult)
def harvest_energy(
    wind_speed_m_s: float = 2.8,
    rain_intensity_mm_h: float = 4.0,
    active_leaf_patches: int = 24,
) -> CanopyTENGResult:
    """Simulates canopy wind & droplet TENG power generation."""
    return _teng_engine.harvest_energy(
        wind_speed_m_s=wind_speed_m_s,
        rain_intensity_mm_h=rain_intensity_mm_h,
        active_leaf_patches=active_leaf_patches,
    )


@router.post("/evaluate-node", response_model=SupercapNodeResult)
def evaluate_node(
    harvested_power_mw: float = 29.9,
    capacitance_f: float = 1.5,
    charge_hours: float = 0.5,
) -> SupercapNodeResult:
    """Evaluates supercapacitor LoRaWAN TX packet budget."""
    return _node_engine.evaluate_node_budget(
        harvested_power_mw=harvested_power_mw,
        capacitance_f=capacitance_f,
        charge_hours=charge_hours,
    )
