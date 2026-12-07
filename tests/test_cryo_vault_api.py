"""
Integration test suite for Cryogenic Germplasm Seed Vault API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_cryo_vault_telemetry():
    """Verify GET /api/v1/cryo-vault/telemetry returns LN2 dewar, viability, and IP value."""
    response = client.get("/api/v1/cryo-vault/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "CRYO_VAULT_VITRIFIED"
    assert data["dewar_telemetry"]["vitrification_stable"] is True
    assert data["germplasm_viability"]["cryo_viable"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_inspect_dewar_alarm():
    """Verify POST /api/v1/cryo-vault/inspect-dewar triggers warming alarm."""
    response = client.post("/api/v1/cryo-vault/inspect-dewar?chamber_temp_c=-135&ln2_level_pct=18")
    assert response.status_code == 200
    assert response.json()["vitrification_stable"] is False


def test_post_assess_viability_ice_risk():
    """Verify POST /api/v1/cryo-vault/assess-viability detects high moisture risk."""
    response = client.post("/api/v1/cryo-vault/assess-viability?seed_moisture_pct=16&cooling_rate_c_min=20")
    assert response.status_code == 200
    assert response.json()["cryo_viable"] is False


def test_agent_council_debate_on_cryo_vault():
    """Verify Agronomist cryo veto and Market IP endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "cryo_vault", "action_domain": "genetics"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"vitrification_stable": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "CRYO VAULT VETO" in veto.rationale

    ok_ctx = {"vitrification_stable": True, "cryo_viable": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
