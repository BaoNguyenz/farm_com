"""
Integration test suite for Microalgae PBR & Algal Bio-Stimulant REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_microalgae_telemetry():
    """Verify GET /api/v1/microalgae-pbr/telemetry returns CO2 capture and bio-stimulant."""
    response = client.get("/api/v1/microalgae-pbr/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "MICROALGAE_PBR_ACTIVE"
    assert data["photobioreactor"]["co2_captured_kg_day"] > 3.0
    assert data["biostimulant"]["extraction_yield_pct"] >= 75.0
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_pbr():
    """Verify POST /api/v1/microalgae-pbr/simulate-pbr computes biomass."""
    payload = {"reactor_volume_l": 3000.0, "biomass_conc_g_l": 1.5, "incident_par_umol_m2_s": 500.0, "culture_temp_c": 30.0}
    response = client.post("/api/v1/microalgae-pbr/simulate-pbr", json=payload)
    assert response.status_code == 200
    assert response.json()["daily_biomass_yield_kg"] > 2.5


def test_post_extract_biostimulant():
    """Verify POST /api/v1/microalgae-pbr/extract-biostimulant computes concentrate."""
    payload = {"dry_biomass_input_kg": 3.0, "ultrasonic_power_w": 750.0, "sonication_minutes": 25.0}
    response = client.post("/api/v1/microalgae-pbr/extract-biostimulant", json=payload)
    assert response.status_code == 200
    assert response.json()["concentrate_liters"] > 8.0


def test_agent_council_debate_on_microalgae():
    """Verify Agronomist and Market endorse microalgae PBR."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "microalgae_pbr", "action_domain": "agronomy"}
    assert agronomist.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
