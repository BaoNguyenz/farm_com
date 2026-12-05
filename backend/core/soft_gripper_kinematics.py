"""
Pneumatic Soft-Gripper Harvesting Robot Kinematics & Hertzian Bruising Engine.

Models gentle robotic harvesting of delicate berries (strawberries/cherry tomatoes):
- Silicone pneumatic actuator contact pressure vs Hertzian fruit bruising threshold (15 kPa).
- 6-DOF inverse-kinematic pick-and-place cycle time and hourly throughput (fruits/hour).
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class SoftGripperResult(BaseModel):
    """Mechanical contact safety and throughput of the harvesting arm."""
    pneumatic_pressure_kpa: float
    hertzian_contact_stress_kpa: float
    bruising_risk: bool
    cycle_time_seconds: float
    picks_per_hour: int
    gripper_status: str


@dataclass
class SoftGripperKinematicsEngine:
    """
    Simulates soft-silicone gripper contact mechanics and 6-DOF pick throughput.
    """

    def simulate_pick_cycle(
        self,
        pneumatic_pressure_kpa: float = 28.0,
        contact_area_cm2: float = 4.5,
        arm_speed_factor: float = 1.0,
    ) -> SoftGripperResult:
        """
        Calculates fruit surface contact stress (< 15 kPa safe) and pick throughput.
        """
        # Silicone membrane compliance distributes ~38% of internal pneumatic pressure to fruit skin
        contact_stress = (pneumatic_pressure_kpa * 0.38) * (4.5 / max(1.0, contact_area_cm2))
        bruising = contact_stress >= 15.0
        cycle_s = max(2.2, 4.2 / max(0.4, arm_speed_factor))
        picks_h = round(3600.0 / cycle_s)
        status = "WARNING_FRUIT_BRUISING_PRESSURE" if bruising else "GENTLE_SOFT_PICK_SAFE"

        return SoftGripperResult(
            pneumatic_pressure_kpa=pneumatic_pressure_kpa,
            hertzian_contact_stress_kpa=round(contact_stress, 2),
            bruising_risk=bruising,
            cycle_time_seconds=round(cycle_s, 2),
            picks_per_hour=picks_h,
            gripper_status=status,
        )
