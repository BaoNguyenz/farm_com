"""
Integration test suite for Vermicomposting & Vermiwash REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_vermicompost_telemetry():
    """Verify GET /api/v1/vermicompost/telemetry returns reactor, vermiwash, and ROI."""
    response = client.get("/api/v1/vermicompost/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "VERMICOMPOST_ACTIVE"
    assert data["reactor"]["bed_healthy"] is True
    assert data["vermiwash"]["safe_for_foliar_spray"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_vermicompost_bed():
    """Verify POST /api/v1/vermicompost/simulate-bed computes vermicast yield."""
    payload = {"feedstock_kg": 400.0, "bed_temp_c": 22.0, "bed_moisture_pct": 75.0, "retention_days": 35}
    response = client.post("/api/v1/vermicompost/simulate-bed", json=payload)
    assert response.status_code == 200
    assert response.json()["vermicast_yield_kg"] > 180.0


def test_post_evaluate_vermiwash():
    """Verify POST /api/v1/vermicompost/evaluate-vermiwash checks EC safety."""
    payload = {"raw_vermiwash_liters": 50.0, "raw_ec_ms_cm": 6.0, "dilution_factor": 10}
    response = client.post("/api/v1/vermicompost/evaluate-vermiwash", json=payload)
    assert response.status_code == 200
    assert response.json()["safe_for_foliar_spray"] is True


def test_agent_council_debate_on_vermicompost():
    """Verify Agronomist EC veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "vermicompost", "action_domain": "soil"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"safe_for_foliar_spray": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "VERMIWASH EC VETO" in veto.rationale

    ok_ctx = {"safe_for_foliar_spray": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
