"""
Magneto-Hydrodynamic (MHD) Drip Irrigation Descaling Engine.

Models Lorentz-force (F = q * v * B) induced aragonite crystallization of
calcium carbonate (CaCO3) to prevent calcite scale buildup and drip emitter
clogging without acid flushing.
"""

from pydantic import BaseModel, Field


class MHDDescalingResult(BaseModel):
    """Telemetry output for MHD irrigation conditioner."""

    magnetic_flux_tesla: float = Field(..., description="Permanent/electromagnet flux density (T)")
    flow_velocity_m_s: float = Field(..., description="Pipe water velocity (m/s)")
    water_hardness_ppm: float = Field(..., description="CaCO3 hardness (ppm)")
    lorentz_index: float = Field(..., description="Dimensionless MHD conditioning index")
    aragonite_conversion_pct: float = Field(..., description="Non-adherent aragonite fraction (%)")
    emitter_clog_reduction_pct: float = Field(..., description="Projected dripper clogging reduction (%)")
    acid_flush_eliminated: bool = Field(..., description="True when aragonite conversion >= 75%")
    status: str = Field(..., description="Descaling system verdict")


class MHDDescalingEngine:
    """Computes Lorentz-force anti-scaling efficacy in hard-water drip lines."""

    def evaluate_descaling(
        self,
        magnetic_flux_tesla: float = 0.65,
        flow_velocity_m_s: float = 1.8,
        water_hardness_ppm: float = 320.0,
    ) -> MHDDescalingResult:
        """Simulates MHD CaCO3 crystal polymorph shift from calcite to aragonite."""
        lorentz_index = round(magnetic_flux_tesla * flow_velocity_m_s, 3)
        # Higher Lorentz force drives aragonite nucleation; extreme hardness slightly dampens
        hardness_factor = max(0.7, 1.0 - max(0.0, water_hardness_ppm - 300.0) / 1500.0)
        aragonite_conversion = round(min(96.0, lorentz_index * 76.0 * hardness_factor), 1)
        clog_reduction = round(min(94.0, aragonite_conversion * 0.96), 1)
        acid_flush_eliminated = aragonite_conversion >= 75.0

        if flow_velocity_m_s < 0.5:
            status = "LOW_FLOW_INSUFFICIENT_LORENTZ"
        elif acid_flush_eliminated:
            status = "MHD_ARAGONITE_DESCALING_ACTIVE"
        else:
            status = "PARTIAL_CONDITIONING_BOOST_FLUX"

        return MHDDescalingResult(
            magnetic_flux_tesla=round(magnetic_flux_tesla, 3),
            flow_velocity_m_s=round(flow_velocity_m_s, 2),
            water_hardness_ppm=round(water_hardness_ppm, 1),
            lorentz_index=lorentz_index,
            aragonite_conversion_pct=aragonite_conversion,
            emitter_clog_reduction_pct=clog_reduction,
            acid_flush_eliminated=acid_flush_eliminated,
            status=status,
        )
