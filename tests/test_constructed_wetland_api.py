"""
Integration test suite for Constructed Wetland Bio-Remediation REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_wetland_telemetry():
    """Verify GET /api/v1/constructed-wetland/telemetry returns BOD5, N/P, and ROI."""
    response = client.get("/api/v1/constructed-wetland/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "CONSTRUCTED_WETLAND_ACTIVE"
    assert data["hydraulics"]["bod_removal_pct"] >= 80.0
    assert data["phytoremediation"]["effluent_reuse_compliant"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_wetland_bed():
    """Verify POST /api/v1/constructed-wetland/simulate-bed computes HRT and BOD5."""
    payload = {"bed_area_m2": 100.0, "flow_m3_day": 5.0, "influent_bod5_mg_l": 160.0}
    response = client.post("/api/v1/constructed-wetland/simulate-bed", json=payload)
    assert response.status_code == 200
    assert response.json()["bod_removal_pct"] >= 85.0


def test_post_evaluate_nutrients():
    """Verify POST /api/v1/constructed-wetland/evaluate-nutrients checks compliance."""
    payload = {"influent_nitrate_mg_l": 40.0, "influent_phosphate_mg_l": 7.0, "hrt_days": 3.5}
    response = client.post("/api/v1/constructed-wetland/evaluate-nutrients", json=payload)
    assert response.status_code == 200
    assert response.json()["effluent_reuse_compliant"] is True


def test_agent_council_debate_on_wetland():
    """Verify Agronomist non-compliant effluent veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "constructed_wetland", "action_domain": "irrigation"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"effluent_reuse_compliant": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "WETLAND EFFLUENT VETO" in veto.rationale

    ok_ctx = {"effluent_reuse_compliant": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
