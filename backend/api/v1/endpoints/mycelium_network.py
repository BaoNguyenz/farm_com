"""
REST API Endpoints for Mycelium Electrophysiology & Mycorrhizal Nutrient Barter.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.mycelium_electrophysiology import (
    MyceliumElectrophysiologyEngine,
    MyceliumSignalResult,
)
from backend.core.phosphorus_mycorrhizal_barter import (
    MycorrhizalBarterResult,
    PhosphorusMycorrhizalBarterEngine,
)

router = APIRouter(prefix="/mycelium-network", tags=["Mycelium Electrophysiology & Barter"])

_mycelium_engine = MyceliumElectrophysiologyEngine()
_barter_engine = PhosphorusMycorrhizalBarterEngine()
_market = MarketAgent()


@router.get("/telemetry")
def get_mycelium_network_telemetry() -> dict[str, Any]:
    """Retrieves live hyphal spiking, AMF phosphorus barter, and phosphate-saving ROI."""
    sig = _mycelium_engine.decode_hyphal_spikes()
    barter = _barter_engine.evaluate_barter()
    economics = _market.evaluate_mycelium_network_roi(
        synthetic_p_reduction_pct=barter.synthetic_p_reduction_pct,
        network_healthy=sig.network_healthy,
    )
    return {
        "system_status": "MYCELIUM_NETWORK_HARMONIOUS",
        "hyphal_signaling": sig.model_dump(),
        "mycorrhizal_barter": barter.model_dump(),
        "economics": economics,
    }


@router.post("/decode-spikes", response_model=MyceliumSignalResult)
def decode_spikes(
    spike_amplitude_mv: float = 1.6,
    spike_frequency_hz: float = 0.18,
    hyphal_connectivity_idx: float = 0.84,
) -> MyceliumSignalResult:
    """Decodes fungal hyphal action potentials."""
    return _mycelium_engine.decode_hyphal_spikes(
        spike_amplitude_mv=spike_amplitude_mv,
        spike_frequency_hz=spike_frequency_hz,
        hyphal_connectivity_idx=hyphal_connectivity_idx,
    )


@router.post("/evaluate-barter", response_model=MycorrhizalBarterResult)
def evaluate_barter(
    soil_available_p_ppm: float = 22.0,
    plant_carbon_export_g_day: float = 1.8,
) -> MycorrhizalBarterResult:
    """Evaluates AMF phosphorus-for-carbon barter rate."""
    return _barter_engine.evaluate_barter(
        soil_available_p_ppm=soil_available_p_ppm,
        plant_carbon_export_g_day=plant_carbon_export_g_day,
    )
