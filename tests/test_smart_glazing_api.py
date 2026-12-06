"""
Integration test suite for Electrochromic Smart Glazing REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_smart_glazing_telemetry():
    """Verify GET /api/v1/smart-glazing/telemetry returns optical, energy, and ROI."""
    response = client.get("/api/v1/smart-glazing/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "SMART_GLAZING_ACTIVE"
    assert data["optical"]["photoinhibition_prevented"] is True
    assert data["energy_balance"]["solar_heat_blocked_kw"] > 100.0
    assert data["economics"]["is_profitable"] is True


def test_post_modulate_glazing():
    """Verify POST /api/v1/smart-glazing/modulate selects tint state."""
    payload = {"ambient_par_umol_m2_s": 500.0, "greenhouse_air_temp_c": 19.0}
    response = client.post("/api/v1/smart-glazing/modulate", json=payload)
    assert response.status_code == 200
    assert response.json()["tint_state"] == "bleached_clear"


def test_post_cooling_savings():
    """Verify POST /api/v1/smart-glazing/cooling-savings computes kWh saved."""
    payload = {"roof_area_m2": 500.0, "solar_irradiance_w_m2": 850.0, "shgc_tinted": 0.24}
    response = client.post("/api/v1/smart-glazing/cooling-savings", json=payload)
    assert response.status_code == 200
    assert response.json()["cooling_electricity_saved_kwh_day"] > 200.0


def test_agent_council_debate_on_smart_glazing():
    """Verify Agronomist and Market endorse electrochromic glazing."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "smart_glazing", "action_domain": "cea"}
    assert agronomist.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
