"""
Integration test suite for Piezoelectric Raindrop Energy & Hail Shield API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_piezo_weather_telemetry():
    """Verify GET /api/v1/piezo-weather/telemetry returns rain power, hail shield, and ROI."""
    response = client.get("/api/v1/piezo-weather/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "PIEZO_WEATHER_ACTIVE"
    assert data["piezo_rain"]["storm_backup_active"] is True
    assert data["hail_shield"]["glazing_intact"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_harvest_rain_dry():
    """Verify POST /api/v1/piezo-weather/harvest-rain reports dry standby."""
    response = client.post("/api/v1/piezo-weather/harvest-rain?rain_rate_mm_h=0.5")
    assert response.status_code == 200
    assert response.json()["status"] == "DRY_STANDBY_IDLE"


def test_post_assess_hail_unarmed():
    """Verify POST /api/v1/piezo-weather/assess-hail flags glazing fracture risk."""
    response = client.post("/api/v1/piezo-weather/assess-hail?hail_diameter_mm=35.0&shield_armed=false")
    assert response.status_code == 200
    assert response.json()["glazing_intact"] is False


def test_agent_council_debate_on_piezo_weather():
    """Verify Agronomist hail glazing veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "piezo_weather", "action_domain": "weather"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"glazing_intact": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "HAIL GLAZING VETO" in veto.rationale

    ok_ctx = {"glazing_intact": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
