"""
Pulsed Magnetic Field Irrigation & Root Bio-Stimulation Engine.

Models plant water uptake acceleration, membrane ion-channel permeability,
and early radicle elongation under magnetized irrigation water (0.1 - 0.8 T).
"""

from pydantic import BaseModel, Field


class MagneticBiostimResult(BaseModel):
    """Telemetry output for magnetized irrigation bio-stimulation."""

    magnetic_flux_mt: float = Field(..., description="Applied magnetic flux density (mT)")
    exposure_minutes: float = Field(..., description="Water residence time in magnetic field (min)")
    water_surface_tension_mn_m: float = Field(..., description="Reduced water surface tension (mN/m)")
    root_elongation_boost_pct: float = Field(..., description="Projected radicle elongation boost (%)")
    water_uptake_gain_pct: float = Field(..., description="Root hydraulic conductivity gain (%)")
    bio_safe: bool = Field(..., description="True if within non-inhibitory magnetic window (<= 600 mT)")
    status: str = Field(..., description="Bio-stimulation verdict")


class MagneticBiostimEngine:
    """Computes surface-tension reduction and root vigor from magnetized irrigation."""

    def stimulate_crop(
        self,
        magnetic_flux_mt: float = 180.0,
        exposure_minutes: float = 12.0,
    ) -> MagneticBiostimResult:
        """Evaluates magnetized water bio-stimulation parameters."""
        bio_safe = magnetic_flux_mt <= 600.0
        # Pure water surface tension ~72.8 mN/m drops slightly under magnetization
        tension_drop = min(6.5, (magnetic_flux_mt / 100.0) * 1.4 + exposure_minutes * 0.12)
        surface_tension = round(72.8 - tension_drop, 2)

        if not bio_safe:
            root_boost = round(max(-5.0, 12.0 - (magnetic_flux_mt - 600.0) * 0.04), 1)
            uptake_gain = round(max(0.0, root_boost * 0.7), 1)
            status = "EXCESSIVE_FLUX_INHIBITION_RISK"
        else:
            root_boost = round(min(22.0, (magnetic_flux_mt / 20.0) * 1.3 + exposure_minutes * 0.3), 1)
            uptake_gain = round(min(18.0, root_boost * 0.75), 1)
            status = "MAGNETIC_BIOSTIM_ACTIVE"

        return MagneticBiostimResult(
            magnetic_flux_mt=round(magnetic_flux_mt, 1),
            exposure_minutes=round(exposure_minutes, 1),
            water_surface_tension_mn_m=surface_tension,
            root_elongation_boost_pct=root_boost,
            water_uptake_gain_pct=uptake_gain,
            bio_safe=bio_safe,
            status=status,
        )
