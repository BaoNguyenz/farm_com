"""
Integration test suite for E-Nose VOC & Ethylene Ripening REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_enose_ripening_telemetry():
    """Verify GET /api/v1/enose-ripening/telemetry returns ethylene, VOC, and ROI."""
    response = client.get("/api/v1/enose-ripening/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["storage_status"] == "ENOSE_1MCP_MONITORING"
    assert data["ethylene"]["firmness_newtons"] >= 15.0
    assert data["enose_voc"]["early_rot_detected"] is False
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_ethylene():
    """Verify POST /api/v1/enose-ripening/simulate-ethylene calculates 1-MCP suppression."""
    payload = {"storage_temp_c": 4.0, "storage_days": 6.0, "one_mcp_treated": True}
    response = client.post("/api/v1/enose-ripening/simulate-ethylene", json=payload)
    assert response.status_code == 200
    assert response.json()["ripening_accelerated_risk"] is False


def test_post_evaluate_voc_rot_alarm():
    """Verify POST /api/v1/enose-ripening/evaluate-voc detects early rot."""
    payload = {"ethanol_ppm": 4.0, "acetaldehyde_ppm": 1.5, "ethyl_acetate_ppm": 1.2}
    response = client.post("/api/v1/enose-ripening/evaluate-voc", json=payload)
    assert response.status_code == 200
    assert response.json()["early_rot_detected"] is True


def test_agent_council_debate_on_enose():
    """Verify Agronomist spoilage veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "enose_ripening", "action_domain": "postharvest"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"early_rot_detected": True})
    assert veto.vote.lower() in ("reject", "veto")
    assert "E-NOSE SPOILAGE VETO" in veto.rationale

    ok_ctx = {"early_rot_detected": False}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
