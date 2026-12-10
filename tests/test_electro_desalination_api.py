"""
Integration test suite for Electro-Osmotic Soil Desalination & SAR Remediation API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_electro_desalination_telemetry():
    """Verify GET /api/v1/electro-desalination/telemetry returns EC drop, SAR, and ROI."""
    response = client.get("/api/v1/electro-desalination/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "ELECTRO_DESALINATION_SAFE"
    assert data["electro_osmosis"]["desalination_safe"] is True
    assert data["sodium_sar"]["sodic_dispersion_safe"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_desalinate_excess_voltage():
    """Verify POST /api/v1/electro-desalination/desalinate flags high voltage."""
    response = client.post("/api/v1/electro-desalination/desalinate?voltage_gradient_v_cm=3.0")
    assert response.status_code == 200
    assert response.json()["desalination_safe"] is False


def test_post_remediate_sar_gypsum():
    """Verify POST /api/v1/electro-desalination/remediate-sar computes gypsum dose."""
    response = client.post("/api/v1/electro-desalination/remediate-sar?na_meq_l=28.0&ca_mg_meq_l=6.0")
    assert response.status_code == 200
    assert response.json()["gypsum_dose_kg_ha"] > 0.0


def test_agent_council_debate_on_electro_desalination():
    """Verify Agronomist electro-osmosis veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "electro_desalination", "action_domain": "soil_remediation"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"desalination_safe": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "ELECTRO-OSMOSIS VETO" in veto.rationale

    ok_ctx = {"desalination_safe": True, "voltage_gradient_v_cm": 1.4}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
