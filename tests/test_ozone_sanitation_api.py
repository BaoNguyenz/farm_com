"""
Integration test suite for Aqueous Ozone & Nanobubble Sanitation REST API & Agent Council.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_ozone_sanitation_telemetry():
    """Verify GET /api/v1/ozone-sanitation/telemetry returns disinfection, ORP, and ROI."""
    response = client.get("/api/v1/ozone-sanitation/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "OZONE_NANOBUBBLE_ACTIVE"
    assert data["disinfection"]["log_reduction"] >= 3.0
    assert data["disinfection"]["dissolved_oxygen_mg_l"] > 14.0
    assert data["safety_audit"]["is_safe_and_sterile"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_simulate_ozone_disinfection():
    """Verify POST /api/v1/ozone-sanitation/simulate-disinfection calculates CT and log-reduction."""
    payload = {
        "target_pathogen": "fusarium_oxysporum",
        "initial_ozone_mg_l": 1.5,
        "water_temp_c": 20.0,
        "water_ph": 6.8,
        "contact_time_min": 10.0,
        "nanobubble_enabled": True,
    }
    response = client.post("/api/v1/ozone-sanitation/simulate-disinfection", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["log_reduction"] >= 3.0


def test_post_size_ozone_skid():
    """Verify POST /api/v1/ozone-sanitation/size-skid evaluates ORP band and power."""
    payload = {
        "water_flow_m3_h": 5.0,
        "target_dose_mg_l": 1.5,
        "post_contact_residual_mg_l": 0.4,
        "water_ph": 6.5,
    }
    response = client.post("/api/v1/ozone-sanitation/size-skid", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["safe_for_root_delivery"] is True
    assert res["orp_band_status"] == "OPTIMAL_SANITATION_650_780MV"


def test_agent_council_debate_on_ozone():
    """Verify Agronomist phytotoxicity veto and Market endorsement on ozone dosing."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "ozone_sanitation", "action_domain": "irrigation"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"residual_ozone_mg_l": 1.2})
    assert veto.vote.lower() in ("reject", "veto")
    assert "OZONE PHYTOTOXICITY VETO" in veto.rationale

    ok_ctx = {"residual_ozone_mg_l": 0.3}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
