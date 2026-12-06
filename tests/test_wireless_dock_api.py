"""
Integration test suite for Wireless Inductive Fleet Dock REST API.
"""

from fastapi.testclient import TestClient

from backend.agents.agronomist import AgronomistAgent
from backend.agents.market import MarketAgent
from backend.main import app

client = TestClient(app)


def test_get_wireless_dock_telemetry():
    """Verify GET /api/v1/wireless-dock/telemetry returns efficiency, turnaround, and ROI."""
    response = client.get("/api/v1/wireless-dock/telemetry")
    assert response.status_code == 200
    data = response.json()

    assert data["system_status"] == "WIRELESS_DOCK_ACTIVE"
    assert data["inductive_transfer"]["transfer_efficiency_pct"] >= 80.0
    assert data["dock_schedule"]["all_units_mission_ready"] is True
    assert data["economics"]["is_profitable"] is True


def test_post_evaluate_transfer():
    """Verify POST /api/v1/wireless-dock/evaluate-transfer computes coupling."""
    payload = {"transmitter_power_w": 700.0, "lateral_misalignment_cm": 1.0, "air_gap_cm": 3.5}
    response = client.post("/api/v1/wireless-dock/evaluate-transfer", json=payload)
    assert response.status_code == 200
    assert response.json()["delivered_power_w"] > 580.0


def test_post_schedule_dock():
    """Verify POST /api/v1/wireless-dock/schedule-dock computes turnaround."""
    payload = {"queued_units": 4, "dock_pads_available": 2, "avg_current_soc_pct": 30.0}
    response = client.post("/api/v1/wireless-dock/schedule-dock", json=payload)
    assert response.status_code == 200
    assert response.json()["fleet_turnaround_min"] < 100.0


def test_agent_council_debate_on_wireless_dock():
    """Verify Agronomist and Market endorse sealed inductive charging."""
    agronomist = AgronomistAgent()
    market = MarketAgent()
    proposal = {"action_type": "wireless_dock", "action_domain": "robotics"}
    assert agronomist.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
    assert market.vote_on_proposal(proposal=proposal, context={}).vote.lower() in ("approve", "accept")
