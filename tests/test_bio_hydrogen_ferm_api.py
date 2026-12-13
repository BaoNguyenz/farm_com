"""
Integration test suite for Dark-Fermentation Bio-Hydrogen & VFA Bioreactor API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_bio_hydrogen_ferm_telemetry():
    """Verify GET /api/v1/bio-hydrogen-ferm/telemetry returns bio-H2, VFA, and ROI."""
    response = client.get("/api/v1/bio-hydrogen-ferm/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "BIO_H2_FERMENTATION_ACTIVE"
    assert data["dark_fermentation_h2"]["thermophilic_optimal"] is True
    assert data["vfa_guard"]["methanogens_suppressed"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_ferment_h2_cold_drop():
    """Verify POST /api/v1/bio-hydrogen-ferm/ferment-h2 flags suboptimal temp."""
    response = client.post("/api/v1/bio-hydrogen-ferm/ferment-h2?reactor_temp_c=38.0")
    assert response.status_code == 200
    assert response.json()["thermophilic_optimal"] is False


def test_post_guard_vfa_methanogen_risk():
    """Verify POST /api/v1/bio-hydrogen-ferm/guard-vfa flags high pH methanogen takeover."""
    response = client.post("/api/v1/bio-hydrogen-ferm/guard-vfa?broth_ph=6.8")
    assert response.status_code == 200
    assert response.json()["methanogens_suppressed"] is False


def test_agent_council_debate_on_bio_hydrogen_ferm():
    """Verify Agronomist dark-fermentation veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "bio_hydrogen_ferm", "action_domain": "bioenergy"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"methanogens_suppressed": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "DARK FERMENTATION VETO" in veto.rationale

    ok_ctx = {"thermophilic_optimal": True, "methanogens_suppressed": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
