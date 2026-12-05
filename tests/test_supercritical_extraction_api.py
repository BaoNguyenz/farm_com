"""
Integration test suite for Supercritical CO2 Botanical Extraction REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_supercritical_telemetry():
    """Verify GET /api/v1/supercritical-extraction/telemetry returns yield, purity, and ROI."""
    response = client.get("/api/v1/supercritical-extraction/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "SUPERCRITICAL_CO2_ACTIVE"
    assert data["extraction"]["is_supercritical_phase"] is True
    assert data["purity_grade"]["quality_tier"] == "NUTRACEUTICAL_GRADE_A"
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_extraction():
    """Verify POST /api/v1/supercritical-extraction/simulate-extraction computes yield."""
    payload = {"pressure_bar": 260.0, "temperature_c": 42.0, "feedstock_mass_kg": 12.0}
    response = client.post("/api/v1/supercritical-extraction/simulate-extraction", json=payload)
    assert response.status_code == 200
    assert response.json()["extract_yield_g"] > 150.0


def test_post_grade_extract():
    """Verify POST /api/v1/supercritical-extraction/grade-extract returns HPLC purity."""
    payload = {"raw_extract_g": 300.0, "separator_pressure_bar": 45.0, "separator_temp_c": 25.0}
    response = client.post("/api/v1/supercritical-extraction/grade-extract", json=payload)
    assert response.status_code == 200
    assert response.json()["hplc_purity_pct"] >= 95.0


def test_agent_council_debate_on_supercritical():
    """Verify Agronomist solvent veto and Market nutraceutical endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "supercritical_co2", "action_domain": "postharvest"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"residual_solvent_ppm": 5.0})
    assert veto.vote.lower() in ("reject", "veto")
    assert "SOLVENT RESIDUE VETO" in veto.rationale

    ok_ctx = {"residual_solvent_ppm": 0.0}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
