"""
Integration test suite for Canopy TENG & Self-Powered Sensor Mesh API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_teng_mesh_telemetry():
    """Verify GET /api/v1/teng-mesh/telemetry returns TENG harvest, node budget, and ROI."""
    response = client.get("/api/v1/teng-mesh/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "TENG_MESH_ONLINE"
    assert data["canopy_teng"]["battery_free_sustainable"] is True
    assert data["supercap_node"]["mesh_online"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_harvest_energy_high_wind():
    """Verify POST /api/v1/teng-mesh/harvest-energy triggers shunt protection."""
    response = client.post("/api/v1/teng-mesh/harvest-energy?wind_speed_m_s=18.5")
    assert response.status_code == 200
    assert response.json()["status"] == "HIGH_WIND_SHUNT_PROTECTION"


def test_post_evaluate_node_brown_out():
    """Verify POST /api/v1/teng-mesh/evaluate-node detects brown-out charging."""
    response = client.post("/api/v1/teng-mesh/evaluate-node?harvested_power_mw=1.5&charge_hours=0.2")
    assert response.status_code == 200
    assert response.json()["mesh_online"] is False


def test_agent_council_debate_on_teng_mesh():
    """Verify Agronomist TENG mesh veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "teng_mesh", "action_domain": "iot"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"mesh_online": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "TENG MESH VETO" in veto.rationale

    ok_ctx = {"mesh_online": True, "wind_speed_m_s": 2.8}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
