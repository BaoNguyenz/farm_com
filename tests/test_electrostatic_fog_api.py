"""
Integration test suite for Electrostatic Fog Mesh & Corona Ionizer API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_electrostatic_fog_telemetry():
    """Verify GET /api/v1/electrostatic-fog/telemetry returns fog yield, ionizer, and ROI."""
    response = client.get("/api/v1/electrostatic-fog/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "ELECTROSTATIC_FOG_ACTIVE"
    assert data["fog_mesh"]["spark_safe"] is True
    assert data["corona_ionizer"]["ozone_safe"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_harvest_fog_sparkover():
    """Verify POST /api/v1/electrostatic-fog/harvest-fog flags > 26 kV sparkover."""
    response = client.post("/api/v1/electrostatic-fog/harvest-fog?corona_voltage_kv=32.0")
    assert response.status_code == 200
    assert response.json()["spark_safe"] is False


def test_post_precipitate_spores_ozone():
    """Verify POST /api/v1/electrostatic-fog/precipitate-spores flags ozone excess."""
    response = client.post("/api/v1/electrostatic-fog/precipitate-spores?ion_density_ions_cm3=320000")
    assert response.status_code == 200
    assert response.json()["ozone_safe"] is False


def test_agent_council_debate_on_electrostatic_fog():
    """Verify Agronomist spark/ozone veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "electrostatic_fog", "action_domain": "water_air"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"spark_safe": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "ELECTROSTATIC FOG VETO" in veto.rationale

    ok_ctx = {"spark_safe": True, "ozone_safe": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
