"""
Autonomous Rover & UAV Wireless Dock Queue Scheduler Engine.

Models LiFePO4 CC-CV charging turnaround and multi-unit dock allocation:
- Charge time to 90% SoC given battery capacity (Wh) and delivered wireless power (W).
- Fleet queue turnaround throughput and readiness status.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class DockScheduleResult(BaseModel):
    """Turnaround and fleet readiness metrics for wireless charging dock."""
    queued_units: int
    dock_pads_available: int
    time_to_90_soc_min: float
    fleet_turnaround_min: float
    all_units_mission_ready: bool


@dataclass
class FleetDockSchedulerEngine:
    """
    Schedules multi-robot wireless charging pads and calculates turnaround time.
    """

    def schedule_dock_queue(
        self,
        queued_units: int = 4,
        dock_pads_available: int = 2,
        avg_current_soc_pct: float = 25.0,
        battery_capacity_wh: float = 480.0,
        delivered_power_w: float = 550.0,
    ) -> DockScheduleResult:
        """
        Calculates charge duration to 90% SoC and total queue turnaround.
        """
        energy_needed_wh = max(0.0, ((90.0 - avg_current_soc_pct) / 100.0) * battery_capacity_wh)
        # CC-CV taper factor ~ 1.12
        charge_min = (energy_needed_wh / max(50.0, delivered_power_w)) * 60.0 * 1.12
        batches = (queued_units + dock_pads_available - 1) // max(1, dock_pads_available)
        turnaround_min = charge_min * batches

        return DockScheduleResult(
            queued_units=queued_units,
            dock_pads_available=dock_pads_available,
            time_to_90_soc_min=round(charge_min, 1),
            fleet_turnaround_min=round(turnaround_min, 1),
            all_units_mission_ready=turnaround_min <= 120.0,
        )
