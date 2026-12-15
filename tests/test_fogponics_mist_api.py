"""
Integration test suite for 1.7 MHz Fogponics & Root-Hair Mist API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_fogponics_mist_telemetry():
    """Verify GET /api/v1/fogponics-mist/telemetry returns fog droplet, uptake, and ROI."""
    response = client.get("/api/v1/fogponics-mist/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "FOGPONICS_MIST_OPTIMAL"
    assert data["transducer"]["dry_fog_optimal"] is True
    assert data["root_absorption"]["root_hair_thriving"] is True
    assert data["recirculation"]["loop_closed"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_atomize_overheat():
    """Verify POST /api/v1/fogponics-mist/atomize flags sump overheat."""
    response = client.post("/api/v1/fogponics-mist/atomize?solution_temp_c=29.0")
    assert response.status_code == 200
    assert response.json()["dry_fog_optimal"] is False


def test_post_recirculate_ec_drift():
    """Verify POST /api/v1/fogponics-mist/recirculate flags EC drift."""
    response = client.post("/api/v1/fogponics-mist/recirculate?ec_drift_ms_cm=0.45")
    assert response.status_code == 200
    assert response.json()["loop_closed"] is False


def test_agent_council_debate_on_fogponics_mist():
    """Verify Agronomist fogponics veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "fogponics_mist", "action_domain": "hydroponics"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"dry_fog_optimal": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "FOGPONICS VETO" in veto.rationale

    ok_ctx = {"dry_fog_optimal": True, "root_hair_thriving": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
