"""
Integration test suite for Passive Radiative Sky Cooling & Dew Condenser API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_radiative_cooling_telemetry():
    """Verify GET /api/v1/radiative-cooling/telemetry returns cooling, dew, and ROI."""
    response = client.get("/api/v1/radiative-cooling/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "RADIATIVE_COOLING_ACTIVE"
    assert data["radiative_cooling"]["sub_ambient_achieved"] is True
    assert data["dew_condenser"]["dew_harvesting_active"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_compute_sky_cooling_overcast():
    """Verify POST /api/v1/radiative-cooling/compute-sky-cooling flags overcast loss."""
    response = client.post("/api/v1/radiative-cooling/compute-sky-cooling?cloud_cover_pct=95&solar_reflectance_pct=80")
    assert response.status_code == 200
    assert response.json()["sub_ambient_achieved"] is False


def test_post_harvest_dew_above_dewpoint():
    """Verify POST /api/v1/radiative-cooling/harvest-dew returns 0L above dewpoint."""
    response = client.post("/api/v1/radiative-cooling/harvest-dew?panel_surface_temp_c=24&dew_point_temp_c=19")
    assert response.status_code == 200
    assert response.json()["total_harvested_liters"] == 0.0


def test_agent_council_debate_on_radiative_cooling():
    """Verify Agronomist radiative veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "radiative_cooling", "action_domain": "thermal"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"sub_ambient_achieved": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "RADIATIVE COOLING VETO" in veto.rationale

    ok_ctx = {"sub_ambient_achieved": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
