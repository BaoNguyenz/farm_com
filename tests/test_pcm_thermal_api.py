"""
Integration test suite for Phase-Change Material (PCM) Thermal Battery API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_pcm_thermal_telemetry():
    """Verify GET /api/v1/pcm-thermal/telemetry returns PCM SoC, frost guard, shift, and ROI."""
    response = client.get("/api/v1/pcm-thermal/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "PCM_THERMAL_BUFFER_ACTIVE"
    assert data["pcm_battery"]["pcm_active"] is True
    assert data["frost_guard"]["chilling_injury_prevented"] is True
    assert data["diurnal_shift"]["shift_effective"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_evaluate_pcm_saturated():
    """Verify POST /api/v1/pcm-thermal/evaluate-pcm flags saturated melt."""
    response = client.post("/api/v1/pcm-thermal/evaluate-pcm?ambient_temp_c=36.0&initial_soc_pct=60.0")
    assert response.status_code == 200
    assert response.json()["pcm_active"] is False


def test_post_guard_frost_chilling_risk():
    """Verify POST /api/v1/pcm-thermal/guard-frost flags chilling injury risk."""
    response = client.post("/api/v1/pcm-thermal/guard-frost?outside_night_temp_c=6.0&stored_latent_kwh=5.0")
    assert response.status_code == 200
    assert response.json()["chilling_injury_prevented"] is False


def test_agent_council_debate_on_pcm_thermal():
    """Verify Agronomist PCM frost veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "pcm_thermal", "action_domain": "thermal_storage"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"chilling_injury_prevented": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "PCM FROST VETO" in veto.rationale

    ok_ctx = {"chilling_injury_prevented": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
