"""
Integration test suite for Laser Weeding & Terahertz Leaf Hydration API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_laser_terahertz_telemetry():
    """Verify GET /api/v1/laser-terahertz/telemetry returns laser, THz, and ROI."""
    response = client.get("/api/v1/laser-terahertz/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "LASER_THZ_ACTIVE"
    assert data["laser_weeding"]["crop_safe"] is True
    assert data["terahertz_hydration"]["drought_stress_detected"] is False
    assert data["economics"]["is_profitable"] is True


def test_post_ablate_weed_interlock():
    """Verify POST /api/v1/laser-terahertz/ablate-weed triggers crop safety interlock."""
    response = client.post("/api/v1/laser-terahertz/ablate-weed?crop_clearance_mm=5.0")
    assert response.status_code == 200
    assert response.json()["crop_safe"] is False
    assert response.json()["status"] == "INTERLOCK_ABORT_CROP_TOO_CLOSE"


def test_post_measure_hydration():
    """Verify POST /api/v1/laser-terahertz/measure-hydration detects severe drought."""
    response = client.post("/api/v1/laser-terahertz/measure-hydration?transmission_ratio=0.55")
    assert response.status_code == 200
    assert response.json()["drought_stress_detected"] is True


def test_agent_council_debate_on_laser_terahertz():
    """Verify Agronomist laser safety veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "laser_terahertz", "action_domain": "crop_protection"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"crop_safe": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "LASER SAFETY VETO" in veto.rationale

    ok_ctx = {"crop_safe": True, "crop_clearance_mm": 24.0}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
