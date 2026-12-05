"""
Integration test suite for Plant-MFC Bio-Electricity REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_plant_mfc_telemetry():
    """Verify GET /api/v1/plant-mfc/telemetry returns bio-power and LoRaWAN autonomy."""
    response = client.get("/api/v1/plant-mfc/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "PLANT_MFC_ACTIVE"
    assert data["mfc_electrochem"]["biofilm_active"] is True
    assert data["harvester_budget"]["battery_free_sustainable"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_mfc():
    """Verify POST /api/v1/plant-mfc/simulate-mfc computes power density."""
    payload = {"anode_area_m2": 30.0, "par_umol_m2_s": 700.0, "soil_moisture_pct": 80.0}
    response = client.post("/api/v1/plant-mfc/simulate-mfc", json=payload)
    assert response.status_code == 200
    assert response.json()["power_density_mw_m2"] > 80.0


def test_post_evaluate_harvester():
    """Verify POST /api/v1/plant-mfc/evaluate-harvester evaluates energy balance."""
    payload = {"mfc_power_mw": 500.0, "lorawan_packets_per_day": 96}
    response = client.post("/api/v1/plant-mfc/evaluate-harvester", json=payload)
    assert response.status_code == 200
    assert response.json()["battery_free_sustainable"] is True


def test_agent_council_debate_on_plant_mfc():
    """Verify Agronomist and Market endorse Plant-MFC IoT harvesting."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "plant_mfc", "action_domain": "energy"}
    assert agronomist.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
