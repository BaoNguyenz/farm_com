"""
Integration test suite for Quantum-Dot Film & Photonic PAR Optimizer API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_quantum_photonics_telemetry():
    """Verify GET /api/v1/quantum-photonics/telemetry returns QD shift, DLI, and ROI."""
    response = client.get("/api/v1/quantum-photonics/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "QUANTUM_PHOTONICS_ACTIVE"
    assert data["quantum_dot_film"]["film_stable"] is True
    assert data["photonic_par"]["photoinhibition_safe"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_convert_spectrum_degradation():
    """Verify POST /api/v1/quantum-photonics/convert-spectrum flags degraded QD film."""
    response = client.post("/api/v1/quantum-photonics/convert-spectrum?quantum_yield_pct=48.0")
    assert response.status_code == 200
    assert response.json()["film_stable"] is False


def test_post_optimize_ppfd_photoinhibition():
    """Verify POST /api/v1/quantum-photonics/optimize-ppfd flags photoinhibition."""
    response = client.post("/api/v1/quantum-photonics/optimize-ppfd?solar_par_umol=1080&qd_converted_umol=110")
    assert response.status_code == 200
    assert response.json()["photoinhibition_safe"] is False


def test_agent_council_debate_on_quantum_photonics():
    """Verify Agronomist photonic veto and Market endorsement."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "quantum_photonics", "action_domain": "lighting"}

    veto = agronomist.vote_on_proposal(proposal=proposal, context={"photoinhibition_safe": False})
    assert veto.vote.lower() in ("reject", "veto")
    assert "PHOTONIC VETO" in veto.rationale

    ok_ctx = {"photoinhibition_safe": True, "film_stable": True}
    assert agronomist.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context=ok_ctx).vote.lower() in ("approve", "accept")
