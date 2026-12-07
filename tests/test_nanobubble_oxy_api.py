"""
Integration test suite for Ultrafine O2 Nanobubble Irrigation & Root Rescue API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_nanobubble_oxy_telemetry():
    """Verify GET /api/v1/nanobubble-oxy/telemetry returns nanobubble DO, rescue, and ROI."""
    response = client.get("/api/v1/nanobubble-oxy/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "NANOBUBBLE_OXY_OPTIMAL"
    assert data["nanobubble_generator"]["nanobubble_stable"] is True
    assert data["root_hypoxia_rescue"]["hypoxia_resolved"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_generate_nanobubbles():
    """Verify POST /api/v1/nanobubble-oxy/generate-nanobubbles flags coalescence risk."""
    response = client.post("/api/v1/nanobubble-oxy/generate-nanobubbles?oxygen_flow_l_min=6.0&water_flow_l_min=20.0&pump_pressure_bar=1.2")
    assert response.status_code == 200
    assert response.json()["nanobubble_stable"] is False


def test_post_rescue_root_zone():
    """Verify POST /api/v1/nanobubble-oxy/rescue-root-zone detects persistent hypoxia."""
    response = client.post("/api/v1/nanobubble-oxy/rescue-root-zone?baseline_root_do_mg_l=1.5&irrigated_do_mg_l=6.0&substrate_porosity=0.25")
    assert response.status_code == 200
    assert response.json()["hypoxia_resolved"] is False


def test_agent_council_debate_on_nanobubble_oxy():
    """Verify Agronomist hypoxia veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "nanobubble_oxy", "action_domain": "fertigation"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"hypoxia_resolved": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "ROOT HYPOXIA VETO" in veto.rationale

    ok_ctx = {"hypoxia_resolved": True, "recovered_root_do_mg_l": 16.0}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
