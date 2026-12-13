"""
Integration test suite for In-Pipe Micro-Hydro & Surge Guard API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_inpipe_hydro_telemetry():
    """Verify GET /api/v1/inpipe-hydro/telemetry returns hydro power, surge, and ROI."""
    response = client.get("/api/v1/inpipe-hydro/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "INPIPE_HYDRO_ACTIVE"
    assert data["inpipe_hydro"]["downstream_pressure_ok"] is True
    assert data["surge_guard"]["pipe_burst_safe"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_recover_energy_bypass():
    """Verify POST /api/v1/inpipe-hydro/recover-energy bypasses low downstream head."""
    response = client.post("/api/v1/inpipe-hydro/recover-energy?required_downstream_head_m=8.0")
    assert response.status_code == 200
    assert response.json()["downstream_pressure_ok"] is False


def test_post_assess_surge_burst_risk():
    """Verify POST /api/v1/inpipe-hydro/assess-surge flags rapid valve slam."""
    response = client.post("/api/v1/inpipe-hydro/assess-surge?flow_velocity_m_s=2.4&valve_closure_sec=0.4&static_pressure_bar=4.0")
    assert response.status_code == 200
    assert response.json()["pipe_burst_safe"] is False


def test_agent_council_debate_on_inpipe_hydro():
    """Verify Agronomist in-pipe hydro veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "inpipe_hydro", "action_domain": "hydraulics"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"pipe_burst_safe": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "IN-PIPE HYDRO VETO" in veto.rationale

    ok_ctx = {"downstream_pressure_ok": True, "pipe_burst_safe": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
