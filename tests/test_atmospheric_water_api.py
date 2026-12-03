"""
Integration test suite for Atmospheric Fog & MOF Water Harvesting REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_atmospheric_water_telemetry():
    """Verify GET /api/v1/atmospheric-water/telemetry returns fog, MOF, and value."""
    response = client.get("/api/v1/atmospheric-water/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "ATMOSPHERIC_WATER_HARVEST_ACTIVE"
    assert data["total_ultrapure_water_l_day"] > 60.0
    assert data["economics"]["is_cost_effective"] is True


def test_post_simulate_fog():
    """Verify POST /api/v1/atmospheric-water/simulate-fog computes LWC yield."""
    payload = {"mesh_area_m2": 50.0, "wind_speed_m_s": 3.5, "fog_lwc_g_m3": 0.5, "fog_duration_hours": 4.0}
    response = client.post("/api/v1/atmospheric-water/simulate-fog", json=payload)
    assert response.status_code == 200
    assert response.json()["water_harvested_liters"] > 70.0


def test_post_simulate_mof():
    """Verify POST /api/v1/atmospheric-water/simulate-mof computes desorption yield."""
    payload = {"mof_bed_mass_kg": 30.0, "ambient_rh_pct": 45.0, "solar_desorption_temp_c": 85.0}
    response = client.post("/api/v1/atmospheric-water/simulate-mof", json=payload)
    assert response.status_code == 200
    assert response.json()["water_produced_liters_per_cycle"] > 8.0


def test_market_agent_atmospheric_water_vote():
    """Verify MarketAgent endorses atmospheric water harvesting."""
    market = MarketAgent()
    vote = market.vote_on_proposal(proposal={"action_type": "fog_harvesting", "action_domain": "irrigation"}, context={})
    assert vote.vote.lower() in ("approve", "accept")
