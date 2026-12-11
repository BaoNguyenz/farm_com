"""
Integration test suite for Struvite Phosphorus Recovery & Ammonia Stripping API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_struvite_recovery_telemetry():
    """Verify GET /api/v1/struvite-recovery/telemetry returns struvite, NH3, NPK, and ROI."""
    response = client.get("/api/v1/struvite-recovery/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "STRUVITE_NPK_LOOP_ACTIVE"
    assert data["struvite_crystallizer"]["crystallizer_optimal"] is True
    assert data["ammonia_stripping"]["emissions_abated"] is True
    assert data["circular_npk"]["zero_discharge_compliant"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_crystallize_suboptimal():
    """Verify POST /api/v1/struvite-recovery/crystallize flags low pH/Mg."""
    response = client.post("/api/v1/struvite-recovery/crystallize?reactor_ph=7.2&mg_p_molar_ratio=0.7")
    assert response.status_code == 200
    assert response.json()["crystallizer_optimal"] is False


def test_post_strip_ammonia_low_temp():
    """Verify POST /api/v1/struvite-recovery/strip-ammonia flags low temperature."""
    response = client.post("/api/v1/struvite-recovery/strip-ammonia?stripper_temp_c=22.0")
    assert response.status_code == 200
    assert response.json()["emissions_abated"] is False


def test_agent_council_debate_on_struvite_recovery():
    """Verify Agronomist struvite veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "struvite_recovery", "action_domain": "circular_nutrients"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"crystallizer_optimal": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "STRUVITE RECOVERY VETO" in veto.rationale

    ok_ctx = {"crystallizer_optimal": True, "zero_discharge_compliant": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
