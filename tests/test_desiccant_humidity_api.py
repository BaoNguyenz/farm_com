"""
Integration test suite for Solar-Thermal Desiccant Dehumidifier & Botrytis API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_desiccant_humidity_telemetry():
    """Verify GET /api/v1/desiccant-humidity/telemetry returns RH drop, Botrytis lockout, and ROI."""
    response = client.get("/api/v1/desiccant-humidity/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "DESICCANT_BOTRYTIS_LOCKED_OUT"
    assert data["desiccant_dehumidifier"]["humidity_controlled"] is True
    assert data["botrytis_lockout"]["botrytis_locked_out"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_dehumidify_low_regen():
    """Verify POST /api/v1/desiccant-humidity/dehumidify flags low regen temp."""
    response = client.post("/api/v1/desiccant-humidity/dehumidify?inlet_rh_pct=92.0&solar_regen_temp_c=40.0")
    assert response.status_code == 200
    assert response.json()["humidity_controlled"] is False


def test_post_evaluate_lockout_wetness():
    """Verify POST /api/v1/desiccant-humidity/evaluate-lockout flags Botrytis risk."""
    response = client.post("/api/v1/desiccant-humidity/evaluate-lockout?air_temp_c=18.0&relative_humidity_pct=94.0")
    assert response.status_code == 200
    assert response.json()["botrytis_locked_out"] is False


def test_agent_council_debate_on_desiccant_humidity():
    """Verify Agronomist Botrytis dew veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "desiccant_humidity", "action_domain": "climate"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"botrytis_locked_out": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "BOTRYTIS DEW VETO" in veto.rationale

    ok_ctx = {"humidity_controlled": True, "botrytis_locked_out": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
