"""
Integration test suite for Ultrasonic Dripper Cleaner & Pulse-Flush API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_ultrasonic_manifold_telemetry():
    """Verify GET /api/v1/ultrasonic-manifold/telemetry returns detachment, CU, and ROI."""
    response = client.get("/api/v1/ultrasonic-manifold/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "ULTRASONIC_MANIFOLD_CLEAN"
    assert data["ultrasonic_cleaner"]["cavitation_safe"] is True
    assert data["pulse_flush"]["uniformity_restored"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_clean_manifold_erosion():
    """Verify POST /api/v1/ultrasonic-manifold/clean-manifold flags excess power density."""
    response = client.post("/api/v1/ultrasonic-manifold/clean-manifold?power_density_w_l=44.0")
    assert response.status_code == 200
    assert response.json()["cavitation_safe"] is False


def test_post_flush_laterals_low_scour():
    """Verify POST /api/v1/ultrasonic-manifold/flush-laterals flags low scour velocity."""
    response = client.post("/api/v1/ultrasonic-manifold/flush-laterals?scour_velocity_m_s=0.25")
    assert response.status_code == 200
    assert response.json()["uniformity_restored"] is False


def test_agent_council_debate_on_ultrasonic_manifold():
    """Verify Agronomist ultrasonic veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "ultrasonic_manifold", "action_domain": "irrigation_maintenance"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"cavitation_safe": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "ULTRASONIC MANIFOLD VETO" in veto.rationale

    ok_ctx = {"cavitation_safe": True, "uniformity_restored": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
