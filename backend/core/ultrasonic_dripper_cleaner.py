"""
40 kHz Ultrasonic Cavitation Dripper Biofilm Cleaner Engine.

Models ultrasonic acoustic cavitation intensity in greenhouse drip manifolds
to detach algal and bacterial EPS biofilms without chlorine or nitric acid.
"""

from pydantic import BaseModel, Field


class UltrasonicCleanerResult(BaseModel):
    """Telemetry output for 40 kHz ultrasonic dripper biofilm cleaning."""

    frequency_khz: float = Field(..., description="Transducer frequency (kHz)")
    power_density_w_l: float = Field(..., description="Acoustic power density (W/L)")
    sonication_minutes: float = Field(..., description="Cleaning cycle duration (min)")
    biofilm_detachment_pct: float = Field(..., description="Emitter biofilm removal (%)")
    cavitation_safe: bool = Field(..., description="True when power_density_w_l <= 35.0 W/L")
    status: str = Field(..., description="Ultrasonic cleaning verdict")


class UltrasonicDripperCleanerEngine:
    """Computes cavitation biofilm detachment and emitter polymer safety."""

    def clean_manifold(
        self,
        frequency_khz: float = 40.0,
        power_density_w_l: float = 22.0,
        sonication_minutes: float = 12.0,
    ) -> UltrasonicCleanerResult:
        """Simulates 40 kHz ultrasonic biofilm detachment in drip manifolds."""
        cavitation_safe = power_density_w_l <= 35.0
        freq_factor = 1.0 if 35.0 <= frequency_khz <= 45.0 else 0.75
        detachment = round(min(97.5, (power_density_w_l * sonication_minutes * 0.34) * freq_factor), 1)

        if not cavitation_safe:
            status = "EXCESS_CAVITATION_EROSION_RISK"
        elif detachment >= 80.0:
            status = "BIOFILM_CLEARED_CHLORINE_FREE"
        else:
            status = "EXTEND_SONICATION_CYCLE"

        return UltrasonicCleanerResult(
            frequency_khz=round(frequency_khz, 1),
            power_density_w_l=round(power_density_w_l, 1),
            sonication_minutes=round(sonication_minutes, 1),
            biofilm_detachment_pct=detachment,
            cavitation_safe=cavitation_safe,
            status=status,
        )
