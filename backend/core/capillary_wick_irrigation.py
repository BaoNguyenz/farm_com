"""
Sub-Surface Capillary Wick Self-Regulating Irrigation Engine.

Models zero-pump geotextile capillary wick water transport from buried
reservoir troughs into the root zone driven solely by crop transpiration
suction, eliminating deep percolation and surface evaporation losses.
"""

from pydantic import BaseModel, Field


class CapillaryWickResult(BaseModel):
    """Telemetry output for zero-pump capillary wick irrigation."""

    wick_lift_height_cm: float = Field(..., description="Vertical capillary lift from trough to root (cm)")
    crop_et_demand_mm_day: float = Field(..., description="Daily crop evapotranspiration demand (mm/day)")
    wick_delivery_mm_day: float = Field(..., description="Self-regulated capillary delivery (mm/day)")
    water_use_efficiency_pct: float = Field(..., description="Water use efficiency vs drip/overhead (%)")
    pump_energy_kwh_day: float = Field(..., description="Electrical pumping energy required (0.0 kWh)")
    wick_hydrated: bool = Field(..., description="True when wick_delivery_mm_day >= 0.85 * crop_et_demand_mm_day")
    status: str = Field(..., description="Capillary wick verdict")


class CapillaryWickIrrigationEngine:
    """Computes passive capillary wick water delivery and evaporation savings."""

    def deliver_capillary_water(
        self,
        wick_lift_height_cm: float = 14.0,
        crop_et_demand_mm_day: float = 4.8,
    ) -> CapillaryWickResult:
        """Simulates Washburn-driven capillary flow through polyester-fiberglass wicks."""
        # Lift > 28 cm exceeds capillary rise limit for geotextile wick
        max_flux = max(0.5, 11.5 - wick_lift_height_cm * 0.32)
        delivered = round(min(crop_et_demand_mm_day * 1.02, max_flux), 2)
        wick_hydrated = delivered >= 0.85 * crop_et_demand_mm_day
        wue_pct = round(min(98.5, 88.0 + (delivered / max(1.0, crop_et_demand_mm_day)) * 9.0), 1)

        if not wick_hydrated:
            status = "WICK_LIFT_TOO_HIGH_RAISE_TROUGH"
        else:
            status = "ZERO_PUMP_CAPILLARY_EQUILIBRIUM"

        return CapillaryWickResult(
            wick_lift_height_cm=round(wick_lift_height_cm, 1),
            crop_et_demand_mm_day=round(crop_et_demand_mm_day, 2),
            wick_delivery_mm_day=delivered,
            water_use_efficiency_pct=wue_pct,
            pump_energy_kwh_day=0.0,
            wick_hydrated=wick_hydrated,
            status=status,
        )
