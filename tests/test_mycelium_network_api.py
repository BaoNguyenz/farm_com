"""
Integration test suite for Mycelium Electrophysiology & Nutrient Barter API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_mycelium_network_telemetry():
    """Verify GET /api/v1/mycelium-network/telemetry returns hyphal signal, P barter, and ROI."""
    response = client.get("/api/v1/mycelium-network/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "MYCELIUM_NETWORK_HARMONIOUS"
    assert data["hyphal_signaling"]["network_healthy"] is True
    assert data["mycorrhizal_barter"]["symbiosis_active"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_decode_spikes_fragmentation():
    """Verify POST /api/v1/mycelium-network/decode-spikes flags fragmentation."""
    response = client.post("/api/v1/mycelium-network/decode-spikes?hyphal_connectivity_idx=0.42")
    assert response.status_code == 200
    assert response.json()["network_healthy"] is False


def test_post_evaluate_barter_excess_p():
    """Verify POST /api/v1/mycelium-network/evaluate-barter flags excess P suppression."""
    response = client.post("/api/v1/mycelium-network/evaluate-barter?soil_available_p_ppm=75.0")
    assert response.status_code == 200
    assert response.json()["symbiosis_active"] is False


def test_agent_council_debate_on_mycelium_network():
    """Verify Agronomist mycelium veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "mycelium_network", "action_domain": "soil_biology"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"symbiosis_active": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "MYCELIUM SYMBIOSIS VETO" in veto.rationale

    ok_ctx = {"network_healthy": True, "symbiosis_active": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
