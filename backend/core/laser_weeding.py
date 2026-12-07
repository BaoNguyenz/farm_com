"""
Autonomous Laser Weed Meristem Ablation Engine.

Models precision 450nm diode / CO2 laser thermal energy delivery to weed apical
meristems, crop-clearance safety buffer, and herbicide-free elimination rate.
"""

from pydantic import BaseModel, Field


class LaserWeedingResult(BaseModel):
    """Telemetry output for autonomous laser weeding pass."""

    laser_power_w: float = Field(..., description="Optical beam power (W)")
    pulse_duration_ms: float = Field(..., description="Meristem dwell time (ms)")
    weed_stem_diameter_mm: float = Field(..., description="Target weed stem diameter (mm)")
    crop_clearance_mm: float = Field(..., description="Distance from nearest crop stem (mm)")
    delivered_energy_j: float = Field(..., description="Delivered thermal energy (J)")
    ablation_efficiency_pct: float = Field(..., description="Meristem thermal kill probability (%)")
    crop_safe: bool = Field(..., description="True when crop_clearance_mm >= 12.0 mm")
    status: str = Field(..., description="Laser weeding safety & efficacy verdict")


class LaserWeedingEngine:
    """Computes thermal ablation energy and crop-safety interlocks for laser weeding."""

    def ablate_weed(
        self,
        laser_power_w: float = 150.0,
        pulse_duration_ms: float = 180.0,
        weed_stem_diameter_mm: float = 2.8,
        crop_clearance_mm: float = 24.0,
    ) -> LaserWeedingResult:
        """Evaluates laser pulse energy required to ablate weed meristem."""
        delivered_energy_j = round(laser_power_w * (pulse_duration_ms / 1000.0), 2)
        required_energy_j = max(5.0, weed_stem_diameter_mm * 7.5)
        crop_safe = crop_clearance_mm >= 12.0

        if not crop_safe:
            ablation_efficiency = 0.0
            status = "INTERLOCK_ABORT_CROP_TOO_CLOSE"
        else:
            ablation_efficiency = round(min(99.2, (delivered_energy_j / required_energy_j) * 82.0), 1)
            status = "MERISTEM_ABLATED_HERBICIDE_FREE" if ablation_efficiency >= 85.0 else "SUB_LETHAL_INCREASE_DWELL"

        return LaserWeedingResult(
            laser_power_w=round(laser_power_w, 1),
            pulse_duration_ms=round(pulse_duration_ms, 1),
            weed_stem_diameter_mm=round(weed_stem_diameter_mm, 2),
            crop_clearance_mm=round(crop_clearance_mm, 1),
            delivered_energy_j=delivered_energy_j,
            ablation_efficiency_pct=ablation_efficiency,
            crop_safe=crop_safe,
            status=status,
        )
