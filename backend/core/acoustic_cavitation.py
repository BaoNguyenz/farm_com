"""
Ultrasonic Acoustic Emission Xylem Cavitation & Embolism Sensor Engine.

Models 100-300 kHz piezoelectric detection of xylem vessel air-bubble cavitation:
- Cavitation event rate (events / hour) vs Percentage Loss of Conductivity (PLC %).
- Critical hydraulic failure alarm (PLC >= 50%) requiring emergency irrigation & shading.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field


class AcousticCavitationResult(BaseModel):
    """Xylem embolism acoustic emission telemetry."""
    ultrasonic_events_per_hour: int
    estimated_plc_pct: float = Field(..., ge=0.0, le=100.0)
    embolism_risk: bool
    xylem_status: str


@dataclass
class AcousticCavitationEngine:
    """
    Evaluates ultrasonic acoustic emissions (UAE) from drought-stressed xylem.
    """

    def evaluate_cavitation(
        self,
        ultrasonic_events_per_hour: int = 12,
    ) -> AcousticCavitationResult:
        """
        Maps hourly 100-300 kHz UAE click count to Percentage Loss of Conductivity (PLC).
        """
        plc = min(95.0, ultrasonic_events_per_hour * 0.45)
        risk = plc >= 35.0
        if plc >= 50.0:
            status = "CRITICAL_XYLEM_EMBOLISM_FAILURE"
        elif risk:
            status = "MODERATE_CAVITATION_STRESS"
        else:
            status = "XYLEM_HYDRAULICS_INTACT"

        return AcousticCavitationResult(
            ultrasonic_events_per_hour=ultrasonic_events_per_hour,
            estimated_plc_pct=round(plc, 1),
            embolism_risk=risk,
            xylem_status=status,
        )
