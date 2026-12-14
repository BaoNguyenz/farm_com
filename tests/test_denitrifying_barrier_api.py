"""
Integration test suite for Woodchip Denitrifying Bioreactor & Nitrate Barrier API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_denitrifying_barrier_telemetry():
    """Verify GET /api/v1/denitrifying-barrier/telemetry returns NO3 removal, N2O guard, and ROI."""
    response = client.get("/api/v1/denitrifying-barrier/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "DENITRIFYING_BARRIER_COMPLIANT"
    assert data["woodchip_denitrifier"]["eu_nitrate_compliant"] is True
    assert data["n2o_guard"]["complete_n2_reduction"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_denitrify_short_hrt():
    """Verify POST /api/v1/denitrifying-barrier/denitrify flags short HRT."""
    response = client.post("/api/v1/denitrifying-barrier/denitrify?influent_no3_n_mg_l=42.0&hydraulic_retention_hours=2.0")
    assert response.status_code == 200
    assert response.json()["eu_nitrate_compliant"] is False


def test_post_check_n2o_oxic_risk():
    """Verify POST /api/v1/denitrifying-barrier/check-n2o flags N2O risk."""
    response = client.post("/api/v1/denitrifying-barrier/check-n2o?bioreactor_orp_mv=20.0&dissolved_oxygen_mg_l=2.2")
    assert response.status_code == 200
    assert response.json()["complete_n2_reduction"] is False


def test_agent_council_debate_on_denitrifying_barrier():
    """Verify Agronomist denitrifier veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "denitrifying_barrier", "action_domain": "watershed"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"eu_nitrate_compliant": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "DENITRIFIER VETO" in veto.rationale

    ok_ctx = {"eu_nitrate_compliant": True, "complete_n2_reduction": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
