"""
Integration test suite for Microwave 2.45 GHz Soil Sterilization API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_microwave_soil_telemetry():
    """Verify GET /api/v1/microwave-soil/telemetry returns dielectric heating, nematode kill, and ROI."""
    response = client.get("/api/v1/microwave-soil/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "MICROWAVE_SOIL_READY"
    assert data["microwave_sterilizer"]["pathogen_sterilized"] is True
    assert data["microwave_sterilizer"]["humus_preserved"] is True
    assert data["nematode_thermal_kill"]["methyl_bromide_replaced"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_sterilize_bed_overheat():
    """Verify POST /api/v1/microwave-soil/sterilize-bed flags humus pyrolysis risk."""
    response = client.post("/api/v1/microwave-soil/sterilize-bed?magnetron_power_kw=12.0&dwell_seconds=60")
    assert response.status_code == 200
    assert response.json()["humus_preserved"] is False


def test_post_evaluate_nematode_kill():
    """Verify POST /api/v1/microwave-soil/evaluate-nematode-kill detects insufficient dose."""
    response = client.post("/api/v1/microwave-soil/evaluate-nematode-kill?soil_temp_c=38.0")
    assert response.status_code == 200
    assert response.json()["methyl_bromide_replaced"] is False


def test_agent_council_debate_on_microwave_soil():
    """Verify Agronomist humus-pyrolysis veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "microwave_soil", "action_domain": "soil"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"humus_preserved": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "MICROWAVE SOIL VETO" in veto.rationale

    ok_ctx = {"humus_preserved": True, "target_soil_temp_c": 74.9}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
