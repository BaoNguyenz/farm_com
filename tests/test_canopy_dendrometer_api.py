"""
Integration test suite for 3D LiDAR Canopy Voxel & LVDT Stem Dendrometer API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_canopy_dendrometer_telemetry():
    """Verify GET /api/v1/canopy-dendrometer/telemetry returns LiDAR LAI, MDS, and ROI."""
    response = client.get("/api/v1/canopy-dendrometer/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "CANOPY_DENDROMETER_OPTIMAL"
    assert data["lidar_canopy"]["canopy_vigorous"] is True
    assert data["stem_dendrometer"]["water_deficit_stress"] is False
    assert data["economics"]["is_profitable"] is True


def test_post_scan_voxels_sparse():
    """Verify POST /api/v1/canopy-dendrometer/scan-voxels flags sparse canopy."""
    response = client.post("/api/v1/canopy-dendrometer/scan-voxels?occupied_voxels_m2=500")
    assert response.status_code == 200
    assert response.json()["canopy_vigorous"] is False


def test_post_analyze_stem_mds_stress():
    """Verify POST /api/v1/canopy-dendrometer/analyze-stem flags high MDS stress."""
    response = client.post("/api/v1/canopy-dendrometer/analyze-stem?dawn_max_diameter_um=12480&afternoon_min_diameter_um=12250")
    assert response.status_code == 200
    assert response.json()["water_deficit_stress"] is True


def test_agent_council_debate_on_canopy_dendrometer():
    """Verify Agronomist dendrometer veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "canopy_dendrometer", "action_domain": "plant_sensing"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"water_deficit_stress": True})
    assert veto.vote.lower() in ("reject", "veto")
    assert "DENDROMETER STRESS VETO" in veto.rationale

    ok_ctx = {"water_deficit_stress": False, "canopy_vigorous": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
