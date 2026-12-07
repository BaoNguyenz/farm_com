"""
Terahertz (0.1 - 1.0 THz) Non-Contact Leaf Hydration Spectroscopy Engine.

Models Beer-Lambert terahertz transmission attenuation across leaf mesophyll
water thickness to quantify Relative Water Content (RWC) non-destructively.
"""

import math

from pydantic import BaseModel, Field


class TerahertzHydrationResult(BaseModel):
    """Telemetry output for non-contact THz leaf water sensing."""

    frequency_thz: float = Field(..., description="Probe frequency (THz)")
    transmission_ratio: float = Field(..., description="Measured THz transmission (0-1)")
    estimated_water_thickness_um: float = Field(..., description="Equivalent leaf water thickness (um)")
    relative_water_content_pct: float = Field(..., description="Leaf Relative Water Content (%)")
    drought_stress_detected: bool = Field(..., description="True when RWC < 75%")
    status: str = Field(..., description="Hydration spectroscopy verdict")


class TerahertzHydrationEngine:
    """Inverts THz attenuation via Beer-Lambert absorption to track leaf RWC."""

    def __init__(self, absorption_coeff_per_um: float = 0.0085, full_turgor_thickness_um: float = 180.0) -> None:
        self.absorption_coeff_per_um = absorption_coeff_per_um
        self.full_turgor_thickness_um = full_turgor_thickness_um

    def measure_leaf_hydration(
        self,
        frequency_thz: float = 0.52,
        transmission_ratio: float = 0.24,
    ) -> TerahertzHydrationResult:
        """Computes leaf water thickness and RWC from THz transmission."""
        clamped_t = min(0.98, max(0.02, transmission_ratio))
        thickness_um = round(-math.log(clamped_t) / self.absorption_coeff_per_um, 1)
        rwc_pct = round(min(100.0, (thickness_um / self.full_turgor_thickness_um) * 100.0), 1)
        drought_stress = rwc_pct < 75.0

        if rwc_pct < 60.0:
            status = "SEVERE_DEHYDRATION_IRRIGATE_NOW"
        elif drought_stress:
            status = "MILD_WATER_DEFICIT_ALERT"
        else:
            status = "OPTIMAL_LEAF_HYDRATION"

        return TerahertzHydrationResult(
            frequency_thz=round(frequency_thz, 2),
            transmission_ratio=round(clamped_t, 3),
            estimated_water_thickness_um=thickness_um,
            relative_water_content_pct=rwc_pct,
            drought_stress_detected=drought_stress,
            status=status,
        )
