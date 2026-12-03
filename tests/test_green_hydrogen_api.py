"""
Integration test suite for Green Hydrogen & PEM Fuel Cell REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_green_hydrogen_telemetry():
    """Verify GET /api/v1/green-hydrogen/telemetry returns electrolyzer, FC, and ROI."""
    response = client.get("/api/v1/green-hydrogen/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "GREEN_H2_MICROGRID_ACTIVE"
    assert data["electrolyzer"]["h2_produced_kg"] > 0.5
    assert data["fuel_cell"]["remaining_autonomy_hours"] > 20.0
    assert data["economics"]["is_profitable"] is True


def test_post_electrolyze():
    """Verify POST /api/v1/green-hydrogen/electrolyze computes H2 and pressure."""
    payload = {"surplus_solar_kw": 15.0, "duration_hours": 3.0, "current_h2_stored_kg": 5.0}
    response = client.post("/api/v1/green-hydrogen/electrolyze", json=payload)
    assert response.status_code == 200
    assert response.json()["tank_pressure_bar"] > 70.0


def test_post_dispatch_fuel_cell():
    """Verify POST /api/v1/green-hydrogen/dispatch-fuel-cell computes power & heat."""
    payload = {"load_kw": 8.0, "stored_h2_kg": 10.0}
    response = client.post("/api/v1/green-hydrogen/dispatch-fuel-cell", json=payload)
    assert response.status_code == 200
    assert response.json()["thermal_heat_recovered_kw"] > 3.0


def test_agent_council_debate_on_green_hydrogen():
    """Verify Agronomist and Market endorse Green Hydrogen symbiosis."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "hydrogen_electrolyzer", "action_domain": "energy"}

    assert agronomist.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
