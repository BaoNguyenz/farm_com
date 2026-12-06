"""
Integration test suite for Granier Sap Flow & Leaf Turgor REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_sap_flow_telemetry():
    """Verify GET /api/v1/sap-flow/telemetry returns sap flux, turgor, and ROI."""
    response = client.get("/api/v1/sap-flow/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "SAP_FLOW_TURGOR_ACTIVE"
    assert data["sap_flow"]["sap_flux_density_g_m2_s"] > 50.0
    assert data["leaf_turgor"]["turgor_loss_risk"] is False
    assert data["economics"]["is_profitable"] is True


def test_post_compute_sap_flow():
    """Verify POST /api/v1/sap-flow/compute-sap-flow computes transpiration."""
    payload = {"delta_t_max_c": 12.5, "delta_t_measured_c": 6.5, "sapwood_area_cm2": 20.0}
    response = client.post("/api/v1/sap-flow/compute-sap-flow", json=payload)
    assert response.status_code == 200
    assert response.json()["plant_transpiration_l_day"] > 5.0


def test_post_evaluate_turgor():
    """Verify POST /api/v1/sap-flow/evaluate-turgor flags wilting."""
    response = client.post("/api/v1/sap-flow/evaluate-turgor?patch_pressure_pp_kpa=88.0")
    assert response.status_code == 200
    assert response.json()["turgor_loss_risk"] is True


def test_agent_council_debate_on_sap_flow():
    """Verify Agronomist override on turgor loss and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "sap_flow", "action_domain": "irrigation"}

    vote = agronomist.vote_on_proposal(proposal=proposal, context={"turgor_loss_risk": True})
    assert "PLANT-BASED IRRIGATION OVERRIDE" in vote.rationale
    assert market.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
