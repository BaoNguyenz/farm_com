"""
Integration test suite for MHD Irrigation Descaling & Magnetic Bio-Stimulation API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_mhd_irrigation_telemetry():
    """Verify GET /api/v1/mhd-irrigation/telemetry returns descaling, biostim, and ROI."""
    response = client.get("/api/v1/mhd-irrigation/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "MHD_IRRIGATION_ACTIVE"
    assert data["mhd_descaling"]["acid_flush_eliminated"] is True
    assert data["magnetic_biostim"]["bio_safe"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_evaluate_descaling():
    """Verify POST /api/v1/mhd-irrigation/evaluate-descaling flags low flow."""
    response = client.post("/api/v1/mhd-irrigation/evaluate-descaling?flow_velocity_m_s=0.3")
    assert response.status_code == 200
    assert response.json()["status"] == "LOW_FLOW_INSUFFICIENT_LORENTZ"


def test_post_stimulate_crop():
    """Verify POST /api/v1/mhd-irrigation/stimulate-crop detects excessive flux."""
    response = client.post("/api/v1/mhd-irrigation/stimulate-crop?magnetic_flux_mt=850.0")
    assert response.status_code == 200
    assert response.json()["bio_safe"] is False


def test_agent_council_debate_on_mhd_irrigation():
    """Verify Agronomist MHD veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "mhd_irrigation", "action_domain": "irrigation"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"bio_safe": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "MHD IRRIGATION VETO" in veto.rationale

    ok_ctx = {"bio_safe": True, "flow_velocity_m_s": 1.8}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
