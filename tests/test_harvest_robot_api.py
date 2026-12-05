"""
Integration test suite for Soft-Gripper Harvesting Robot REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_harvest_robot_telemetry():
    """Verify GET /api/v1/harvest-robot/telemetry returns gripper, vision, packing, and ROI."""
    response = client.get("/api/v1/harvest-robot/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "HARVEST_ROBOT_ACTIVE"
    assert data["soft_gripper"]["bruising_risk"] is False
    assert data["ripeness_vision"]["harvest_ready"] is True
    assert data["field_packing"]["punnets_filled_500g"] >= 220
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_pick():
    """Verify POST /api/v1/harvest-robot/simulate-pick computes Hertzian stress."""
    payload = {"pneumatic_pressure_kpa": 26.0, "contact_area_cm2": 4.5, "arm_speed_factor": 1.2}
    response = client.post("/api/v1/harvest-robot/simulate-pick", json=payload)
    assert response.status_code == 200
    assert response.json()["bruising_risk"] is False


def test_post_evaluate_vision():
    """Verify POST /api/v1/harvest-robot/evaluate-vision grades ripeness."""
    payload = {"cie_lab_a_star": 35.0, "red_surface_coverage_pct": 94.0}
    response = client.post("/api/v1/harvest-robot/evaluate-vision", json=payload)
    assert response.status_code == 200
    assert response.json()["harvest_ready"] is True


def test_agent_council_debate_on_harvest_robot():
    """Verify Agronomist bruising veto and Market labor savings endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "harvest_robot", "action_domain": "harvest"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"bruising_risk": True})
    assert veto.vote.lower() in ("reject", "veto")
    assert "FRUIT BRUISING VETO" in veto.rationale

    ok_ctx = {"bruising_risk": False}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
