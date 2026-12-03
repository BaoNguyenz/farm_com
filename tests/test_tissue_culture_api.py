"""
Integration test suite for Plant Tissue Culture & Acclimatization REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_tissue_culture_telemetry():
    """Verify GET /api/v1/tissue-culture/telemetry returns TIB, hardening, and ROI."""
    response = client.get("/api/v1/tissue-culture/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["nursery_status"] == "TISSUE_CULTURE_TIB_ACTIVE"
    assert data["bioreactor"]["current_shoot_count"] >= 400
    assert data["acclimatization"]["projected_survival_rate_pct"] >= 95.0
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_tib():
    """Verify POST /api/v1/tissue-culture/simulate-tib calculates multiplication."""
    payload = {"initial_explants": 60, "culture_days": 28, "immersion_minutes_per_6h": 3.0}
    response = client.post("/api/v1/tissue-culture/simulate-tib", json=payload)
    assert response.status_code == 200
    assert response.json()["current_shoot_count"] >= 480


def test_post_evaluate_hardening():
    """Verify POST /api/v1/tissue-culture/evaluate-hardening evaluates VPD."""
    payload = {"hardening_day": 10, "chamber_rh_pct": 85.0, "chamber_temp_c": 22.0}
    response = client.post("/api/v1/tissue-culture/evaluate-hardening", json=payload)
    assert response.status_code == 200
    assert response.json()["wilting_risk"] is False


def test_agent_council_debate_on_tissue_culture():
    """Verify Agronomist contamination veto and Market nursery endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "tissue_culture_tib", "action_domain": "nursery"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"contamination_risk": True})
    assert veto.vote.lower() in ("reject", "veto")
    assert "ASEPTIC BIOSECURITY VETO" in veto.rationale

    ok_ctx = {"contamination_risk": False}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
