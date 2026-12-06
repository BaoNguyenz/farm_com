"""
Integration test suite for EUDR Digital Passport & Smart SLA REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_eudr_passport_telemetry():
    """Verify GET /api/v1/eudr-passport/telemetry returns EUDR, SLA, and GS1 QR."""
    response = client.get("/api/v1/eudr-passport/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "EUDR_PASSPORT_VERIFIED"
    assert data["eudr_compliance"]["eudr_compliant"] is True
    assert data["sla_settlement"]["sla_verdict"] == "SLA_MET_GRADE_AAA_BONUS_RELEASED"
    assert data["digital_passport"]["passport_valid"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_verify_eudr():
    """Verify POST /api/v1/eudr-passport/verify-eudr blocks deforestation."""
    response = client.post("/api/v1/eudr-passport/verify-eudr?deforested_post_2020_ha=0.5")
    assert response.status_code == 200
    assert response.json()["eudr_compliant"] is False


def test_post_settle_sla():
    """Verify POST /api/v1/eudr-passport/settle-sla releases Grade AAA bonus."""
    response = client.post("/api/v1/eudr-passport/settle-sla?shipment_mass_kg=1000&degree_hours=10&mrl_compliant=true")
    assert response.status_code == 200
    assert response.json()["bonus_or_penalty_vnd"] > 0.0


def test_agent_council_debate_on_eudr_passport():
    """Verify Agronomist EUDR veto and Market EU export endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "eudr_passport", "action_domain": "export"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"eudr_compliant": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "EUDR COMPLIANCE VETO" in veto.rationale

    ok_ctx = {"eudr_compliant": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
