"""
Integration test suite for Hyperspectral & Chlorophyll Fluorescence REST API & Agent Council.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_hyperspectral_telemetry():
    """Verify GET /api/v1/hyperspectral/telemetry returns PRI, Fv/Fm, and ROI."""
    response = client.get("/api/v1/hyperspectral/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["sensor_status"] == "HYPERSPECTRAL_SIF_ONLINE"
    assert data["spectral_indices"]["reip_nm"] >= 715.0
    assert data["fluorescence"]["fv_fm_max_quantum_yield"] >= 0.78
    assert data["economics"]["is_profitable"] is True


def test_post_analyze_canopy_stress():
    """Verify POST /api/v1/hyperspectral/analyze-canopy detects early light stress."""
    payload = {"r531": 0.055, "r570": 0.072}
    response = client.post("/api/v1/hyperspectral/analyze-canopy", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["pre_symptomatic_alert"] is True
    assert res["diagnosis"] == "early_xanthophyll_light_stress"


def test_post_evaluate_fluorescence():
    """Verify POST /api/v1/hyperspectral/evaluate-fluorescence detects photoinhibition."""
    payload = {"f0_dark": 320.0, "fm_dark": 850.0, "fs_steady": 450.0, "fm_prime": 520.0, "par_umol_m2_s": 1400.0}
    response = client.post("/api/v1/hyperspectral/evaluate-fluorescence", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["psii_photoinhibition_alert"] is True


def test_agent_council_debate_on_hyperspectral():
    """Verify Agronomist and Market agent votes on hyperspectral stress intervention."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "hyperspectral_scan", "action_domain": "agronomy"}

    ctx = {"fv_fm_max_quantum_yield": 0.65}
    agro_vote = agronomist.vote_on_proposal(proposal=proposal, context=ctx)
    market_vote = market.vote_on_proposal(proposal=proposal, context=ctx)

    assert agro_vote.vote.lower() in ("approve", "accept")
    assert "PRE-SYMPTOMATIC INTERVENTION" in agro_vote.rationale
    assert market_vote.vote.lower() in ("approve", "accept")
