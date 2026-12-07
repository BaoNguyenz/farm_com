"""
Integration test suite for Plasma-Activated Water & CAP Seed Priming API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_plasma_agri_telemetry():
    """Verify GET /api/v1/plasma-agri/telemetry returns PAW, seed priming, and ROI."""
    response = client.get("/api/v1/plasma-agri/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "PLASMA_AGRI_OPTIMAL"
    assert data["paw_telemetry"]["safe_for_foliar_spray"] is True
    assert data["seed_priming"]["embryo_thermal_safe"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_activate_water():
    """Verify POST /api/v1/plasma-agri/activate-water flags over-activated PAW."""
    response = client.post("/api/v1/plasma-agri/activate-water?discharge_power_w=600&treatment_time_min=45&water_volume_l=10")
    assert response.status_code == 200
    assert response.json()["safe_for_foliar_spray"] is False


def test_post_prime_seeds():
    """Verify POST /api/v1/plasma-agri/prime-seeds protects embryo at > 40C."""
    response = client.post("/api/v1/plasma-agri/prime-seeds?gas_temperature_c=48.0")
    assert response.status_code == 200
    assert response.json()["embryo_thermal_safe"] is False


def test_agent_council_debate_on_plasma_agri():
    """Verify Agronomist plasma safety veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "plasma_agri", "action_domain": "sanitation"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"safe_for_foliar_spray": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "PLASMA AGRI VETO" in veto.rationale

    ok_ctx = {"safe_for_foliar_spray": True, "embryo_thermal_safe": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
