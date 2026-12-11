"""
Integration test suite for Bacteriophage Biocontrol & Quorum-Sensing API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_phage_biocontrol_telemetry():
    """Verify GET /api/v1/phage-biocontrol/telemetry returns phage lysis, quorum, and ROI."""
    response = client.get("/api/v1/phage-biocontrol/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "PHAGE_BIOCONTROL_ACTIVE"
    assert data["bacteriophage_lytic"]["cocktail_effective"] is True
    assert data["quorum_blocker"]["virulence_silenced"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_dose_phage_low_moi():
    """Verify POST /api/v1/phage-biocontrol/dose-phage flags low MOI."""
    response = client.post("/api/v1/phage-biocontrol/dose-phage?phage_titer_pfu_ml=1000000&pathogen_load_cfu_ml=5000000")
    assert response.status_code == 200
    assert response.json()["cocktail_effective"] is False


def test_post_quench_quorum_low_enzyme():
    """Verify POST /api/v1/phage-biocontrol/quench-quorum detects residual AHL."""
    response = client.post("/api/v1/phage-biocontrol/quench-quorum?ahl_lactonase_u_ml=3.0")
    assert response.status_code == 200
    assert response.json()["virulence_silenced"] is False


def test_agent_council_debate_on_phage_biocontrol():
    """Verify Agronomist phage MOI veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "phage_biocontrol", "action_domain": "biocontrol"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"cocktail_effective": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "PHAGE MOI VETO" in veto.rationale

    ok_ctx = {"cocktail_effective": True, "moi_ratio": 30.0}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
