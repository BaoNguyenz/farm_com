"""
Integration test suite for Biomass Pyrolysis & Biochar Soil Amendment REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_pyrolysis_telemetry():
    """Verify GET /api/v1/pyrolysis-biochar/telemetry returns yield, CEC, and ROI."""
    response = client.get("/api/v1/pyrolysis-biochar/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "PYROLYSIS_BIOCHAR_ACTIVE"
    assert data["pyrolysis"]["ebc_certified_permanent"] is True
    assert data["soil_upgrade"]["cec_gain_pct"] >= 30.0
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_pyrolysis():
    """Verify POST /api/v1/pyrolysis-biochar/simulate-pyrolysis computes yield."""
    payload = {"dry_biomass_input_kg": 300.0, "pyrolysis_temp_c": 520.0}
    response = client.post("/api/v1/pyrolysis-biochar/simulate-pyrolysis", json=payload)
    assert response.status_code == 200
    assert response.json()["ebc_certified_permanent"] is True


def test_post_evaluate_soil_upgrade():
    """Verify POST /api/v1/pyrolysis-biochar/evaluate-soil-upgrade computes pH shift."""
    payload = {"biochar_dose_t_ha": 12.0, "baseline_cec_cmol_kg": 14.0, "baseline_soil_ph": 5.2}
    response = client.post("/api/v1/pyrolysis-biochar/evaluate-soil-upgrade", json=payload)
    assert response.status_code == 200
    assert response.json()["new_soil_ph"] >= 5.9


def test_agent_council_debate_on_pyrolysis():
    """Verify Agronomist permanence veto and Market biochar endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "pyrolysis_biochar", "action_domain": "soil"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"ebc_certified_permanent": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "BIOCHAR PERMANENCE VETO" in veto.rationale

    ok_ctx = {"ebc_certified_permanent": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
