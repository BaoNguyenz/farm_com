"""
Integration test suite for NMR Soil Moisture & ERT Root Tomography API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_nmr_ert_soil_telemetry():
    """Verify GET /api/v1/nmr-ert-soil/telemetry returns NMR, ERT, fusion, and ROI."""
    response = client.get("/api/v1/nmr-ert-soil/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "NMR_ERT_FUSION_OPTIMAL"
    assert data["nmr_moisture"]["plant_water_available"] is True
    assert data["ert_tomography"]["salinity_plume_detected"] is False
    assert data["precision_fusion"]["prescription_safe"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_analyze_nmr_clay_bound():
    """Verify POST /api/v1/nmr-ert-soil/analyze-nmr flags low mobile water."""
    response = client.post("/api/v1/nmr-ert-soil/analyze-nmr?t2_mean_ms=14&total_vwc_pct=20&clay_fraction=0.45")
    assert response.status_code == 200
    assert response.json()["plant_water_available"] is False


def test_post_invert_ert_salinity():
    """Verify POST /api/v1/nmr-ert-soil/invert-ert flags salinity plume."""
    response = client.post("/api/v1/nmr-ert-soil/invert-ert?apparent_resistivity_ohm_m=14.0")
    assert response.status_code == 200
    assert response.json()["salinity_plume_detected"] is True


def test_agent_council_debate_on_nmr_ert_soil():
    """Verify Agronomist NMR-ERT veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "nmr_ert_soil", "action_domain": "soil_geophysics"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"prescription_safe": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "NMR-ERT VETO" in veto.rationale

    ok_ctx = {"prescription_safe": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
