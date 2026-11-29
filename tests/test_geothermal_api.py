"""
Integration test suite for Closed-Loop Geothermal & Greenhouse Heat Pump REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_geothermal_telemetry():
    """Verify GET /api/v1/geothermal/telemetry returns borehole, GSHP COP, and savings."""
    response = client.get("/api/v1/geothermal/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "GEOTHERMAL_GSHP_ACTIVE"
    assert data["borehole"]["ground_freeze_risk"] is False
    assert data["heat_pump"]["heat_pump_cop"] >= 3.5
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_borehole():
    """Verify POST /api/v1/geothermal/simulate-borehole calculates fluid temp."""
    payload = {"borehole_depth_m": 100.0, "num_boreholes": 2, "heat_extraction_w": 8500.0, "undisturbed_ground_temp_c": 18.5}
    response = client.post("/api/v1/geothermal/simulate-borehole", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["ground_freeze_risk"] is False


def test_post_evaluate_heat_pump():
    """Verify POST /api/v1/geothermal/evaluate-heat-pump computes savings."""
    payload = {"outside_temp_c": 3.0, "target_greenhouse_temp_c": 14.0, "source_fluid_temp_c": 11.5}
    response = client.post("/api/v1/geothermal/evaluate-heat-pump", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["electricity_savings_pct"] >= 70.0


def test_agent_council_debate_on_geothermal():
    """Verify Agronomist freeze veto and Market GSHP endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "geothermal_heating", "action_domain": "energy"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"ground_freeze_risk": True})
    assert veto.vote.lower() in ("reject", "veto")
    assert "GEOTHERMAL LOOP FREEZE VETO" in veto.rationale

    ok_ctx = {"ground_freeze_risk": False}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
