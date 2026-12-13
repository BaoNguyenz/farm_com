"""
Integration test suite for Sub-Surface Capillary Wick Irrigation & Tensiometer API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_capillary_irrigation_telemetry():
    """Verify GET /api/v1/capillary-irrigation/telemetry returns wick WUE, tension, and ROI."""
    response = client.get("/api/v1/capillary-irrigation/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "CAPILLARY_WICK_EQUILIBRIUM"
    assert data["capillary_wick"]["wick_hydrated"] is True
    assert data["matric_tensiometer"]["tension_optimal"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_deliver_water_excess_lift():
    """Verify POST /api/v1/capillary-irrigation/deliver-water flags high wick lift."""
    response = client.post("/api/v1/capillary-irrigation/deliver-water?wick_lift_height_cm=30.0&crop_et_demand_mm_day=5.5")
    assert response.status_code == 200
    assert response.json()["wick_hydrated"] is False


def test_post_read_tensiometer_cavitation():
    """Verify POST /api/v1/capillary-irrigation/read-tensiometer flags cavitation."""
    response = client.post("/api/v1/capillary-irrigation/read-tensiometer?matric_suction_kpa=-84.0")
    assert response.status_code == 200
    assert response.json()["cavitation_risk"] is True


def test_agent_council_debate_on_capillary_irrigation():
    """Verify Agronomist capillary veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "capillary_irrigation", "action_domain": "irrigation"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"wick_hydrated": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "CAPILLARY WICK VETO" in veto.rationale

    ok_ctx = {"wick_hydrated": True, "tension_optimal": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
