"""
Integration test suite for Acoustic Xylem Cavitation & Vibro-Pest REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_acoustic_telemetry():
    """Verify GET /api/v1/acoustic-sensing/telemetry returns UAE PLC, vibro SNR, and ROI."""
    response = client.get("/api/v1/acoustic-sensing/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "ACOUSTIC_VIBRO_MONITORING"
    assert data["cavitation"]["embolism_risk"] is False
    assert data["vibro_pest"]["borer_infestation_detected"] is False
    assert data["economics"]["is_profitable"] is True


def test_post_evaluate_cavitation():
    """Verify POST /api/v1/acoustic-sensing/evaluate-cavitation flags embolism."""
    response = client.post("/api/v1/acoustic-sensing/evaluate-cavitation?ultrasonic_events_per_hour=140")
    assert response.status_code == 200
    assert response.json()["embolism_risk"] is True


def test_post_analyze_vibrations():
    """Verify POST /api/v1/acoustic-sensing/analyze-vibrations detects borer."""
    response = client.post("/api/v1/acoustic-sensing/analyze-vibrations?chewing_band_power_db=-40.0&wind_noise_floor_db=-65.0")
    assert response.status_code == 200
    assert response.json()["borer_infestation_detected"] is True


def test_agent_council_debate_on_acoustic_sensing():
    """Verify Agronomist borer alert and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "vibro_pest_check", "action_domain": "ipm"}

    vote = agronomist.vote_on_proposal(proposal=proposal, context={"borer_infestation_detected": True})
    assert "VIBRO-ACOUSTIC BORER ALERT" in vote.rationale
    assert market.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
