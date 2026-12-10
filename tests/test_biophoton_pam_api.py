"""
Integration test suite for Ultra-Weak Biophoton Emission & PAM PSII Yield API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_biophoton_pam_telemetry():
    """Verify GET /api/v1/biophoton-pam/telemetry returns UPE, PAM, ROS guard, and ROI."""
    response = client.get("/api/v1/biophoton-pam/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "BIOPHOTON_PAM_HOMEOSTASIS"
    assert data["biophoton_emission"]["oxidative_stress_alert"] is False
    assert data["chlorophyll_pam"]["psii_healthy"] is True
    assert data["ros_guard"]["chloroplast_safe"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_measure_biophotons_burst():
    """Verify POST /api/v1/biophoton-pam/measure-biophotons flags oxidative burst."""
    response = client.post("/api/v1/biophoton-pam/measure-biophotons?photon_flux_cps_cm2=245")
    assert response.status_code == 200
    assert response.json()["oxidative_stress_alert"] is True


def test_post_evaluate_ros_guard():
    """Verify POST /api/v1/biophoton-pam/evaluate-ros-guard prescribes shade & ascorbate."""
    response = client.post("/api/v1/biophoton-pam/evaluate-ros-guard?photon_flux_cps_cm2=230&fv_fm_ratio=0.64")
    assert response.status_code == 200
    assert response.json()["chloroplast_safe"] is False
    assert response.json()["shade_curtain_pct"] > 25.0


def test_agent_council_debate_on_biophoton_pam():
    """Verify Agronomist biophoton ROS veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "biophoton_pam", "action_domain": "plant_physiology"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"chloroplast_safe": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "BIOPHOTON ROS VETO" in veto.rationale

    ok_ctx = {"chloroplast_safe": True, "fv_fm_ratio": 0.811}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
