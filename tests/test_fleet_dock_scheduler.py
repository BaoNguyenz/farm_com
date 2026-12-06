"""
Unit test suite for Autonomous Fleet Wireless Dock Scheduler Engine.
"""

from backend.core.fleet_dock_scheduler import FleetDockSchedulerEngine


def test_dock_scheduler_4_units_2_pads():
    """Verify 4 units on 2 wireless pads turn around within 120 minutes."""
    engine = FleetDockSchedulerEngine()
    res = engine.schedule_dock_queue(queued_units=4, dock_pads_available=2, avg_current_soc_pct=25.0)

    assert 30.0 <= res.time_to_90_soc_min <= 45.0
    assert res.fleet_turnaround_min <= 90.0
    assert res.all_units_mission_ready is True
