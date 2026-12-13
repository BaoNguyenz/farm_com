"""
Integration test suite for PHA Bio-Mulch & Microplastic-Free Soil Audit API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_biomulch_audit_telemetry():
    """Verify GET /api/v1/biomulch-audit/telemetry returns bio-mulch, EN17033, audit, and ROI."""
    response = client.get("/api/v1/biomulch-audit/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "BIOMULCH_MICROPLASTIC_FREE"
    assert data["pha_biomulch"]["film_functional"] is True
    assert data["biodegradation_rate"]["en17033_compliant"] is True
    assert data["microplastic_audit"]["microplastic_free_certified"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_evaluate_biodegradation_slow():
    """Verify POST /api/v1/biomulch-audit/evaluate-biodegradation flags slow mineralization."""
    response = client.post("/api/v1/biomulch-audit/evaluate-biodegradation?days_buried=90&soil_temp_c=12&soil_moisture_pct=12")
    assert response.status_code == 200
    assert response.json()["en17033_compliant"] is False


def test_post_audit_soil_contamination():
    """Verify POST /api/v1/biomulch-audit/audit-soil flags microplastic contamination."""
    response = client.post("/api/v1/biomulch-audit/audit-soil?soil_microplastic_particles_kg=18.5")
    assert response.status_code == 200
    assert response.json()["microplastic_free_certified"] is False


def test_agent_council_debate_on_biomulch_audit():
    """Verify Agronomist microplastic veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "biomulch_audit", "action_domain": "soil_health"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"microplastic_free_certified": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "MICROPLASTIC AUDIT VETO" in veto.rationale

    ok_ctx = {"microplastic_free_certified": True, "en17033_compliant": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
