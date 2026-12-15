"""
Integration test suite for Enhanced Rock Weathering (ERW) Basalt & CDR API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_basalt_erw_telemetry():
    """Verify GET /api/v1/basalt-erw/telemetry returns weathering, CDR, pH buffer, and ROI."""
    response = client.get("/api/v1/basalt-erw/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "BASALT_ERW_CDR_VERIFIED"
    assert data["basalt_weathering"]["grain_size_optimal"] is True
    assert data["bicarbonate_cdr"]["cdr_net_positive"] is True
    assert data["soil_ph_buffer"]["heavy_metal_safe"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_compute_cdr_long_haul():
    """Verify POST /api/v1/basalt-erw/compute-cdr flags excessive haul penalty."""
    response = client.post("/api/v1/basalt-erw/compute-cdr?haul_distance_km=2500")
    assert response.status_code == 200
    assert response.json()["cdr_net_positive"] is False


def test_post_buffer_ph_high_nickel():
    """Verify POST /api/v1/basalt-erw/buffer-ph rejects high nickel basalt."""
    response = client.post("/api/v1/basalt-erw/buffer-ph?nickel_ppm=110.0")
    assert response.status_code == 200
    assert response.json()["heavy_metal_safe"] is False


def test_agent_council_debate_on_basalt_erw():
    """Verify Agronomist basalt ERW veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "basalt_erw", "action_domain": "carbon_removal"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"heavy_metal_safe": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "BASALT ERW VETO" in veto.rationale

    ok_ctx = {"heavy_metal_safe": True, "cdr_net_positive": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
