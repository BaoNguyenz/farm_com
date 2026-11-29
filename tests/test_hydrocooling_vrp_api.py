"""
Integration test suite for Post-Harvest Hydrocooling & Cold-Chain VRP REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_hydrocooling_vrp_telemetry():
    """Verify GET /api/v1/hydrocooling-vrp/telemetry returns hydrocooling, route, and ROI."""
    response = client.get("/api/v1/hydrocooling-vrp/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["logistics_status"] == "HYDROCOOLING_VRP_ACTIVE"
    assert data["hydrocooling"]["field_heat_removed_pct"] >= 87.5
    assert data["route_plan"]["arrives_grade_aaa"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_hydrocooling():
    """Verify POST /api/v1/hydrocooling-vrp/simulate-hydrocooling computes t_7/8."""
    payload = {"produce_mass_kg": 600.0, "initial_pulp_temp_c": 26.0, "water_temp_c": 1.0, "immersion_time_min": 28.0}
    response = client.post("/api/v1/hydrocooling-vrp/simulate-hydrocooling", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["final_pulp_temp_c"] < 4.5


def test_post_evaluate_route():
    """Verify POST /api/v1/hydrocooling-vrp/evaluate-route evaluates Dalat-HCMC transit."""
    payload = {
        "stops": [{"stop_id": "SGN-CARGO", "distance_km": 300.0, "demand_kg": 1000.0, "ambient_temp_c": 31.0}],
        "setpoint_temp_c": 2.0,
    }
    response = client.post("/api/v1/hydrocooling-vrp/evaluate-route", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["arrives_grade_aaa"] is True


def test_agent_council_debate_on_hydrocooling_vrp():
    """Verify Agronomist cold-chain veto on drift and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "cold_chain_dispatch", "action_domain": "logistics"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"arrives_grade_aaa": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "HYDROCOOLING & VRP VETO" in veto.rationale

    ok_ctx = {"arrives_grade_aaa": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
