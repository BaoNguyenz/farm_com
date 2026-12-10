"""
Sub-Ambient Radiative Dew Condenser & Zero-Energy Water Harvester Engine.

Models nighttime/dawn condensation of atmospheric water vapor on radiatively
cooled emitter surfaces below the local dew-point temperature.
"""

from pydantic import BaseModel, Field


class DewCondenserResult(BaseModel):
    """Telemetry output for passive sub-ambient dew harvesting."""

    panel_surface_temp_c: float = Field(..., description="Radiative condenser surface temp (C)")
    dew_point_temp_c: float = Field(..., description="Ambient air dew-point temperature (C)")
    sub_dewpoint_margin_c: float = Field(..., description="Dew point minus surface temp (C)")
    condensation_yield_l_m2_night: float = Field(..., description="Harvested pure dew (L/m2/night)")
    total_harvested_liters: float = Field(..., description="Total harvested liters across condenser array")
    dew_harvesting_active: bool = Field(..., description="True when panel_surface_temp_c < dew_point_temp_c")
    status: str = Field(..., description="Dew condenser verdict")


class SubambientDewCondenserEngine:
    """Computes passive dew condensation yield on radiatively cooled roof panels."""

    def harvest_dew(
        self,
        panel_surface_temp_c: float = 16.5,
        dew_point_temp_c: float = 20.8,
        condenser_area_m2: float = 150.0,
    ) -> DewCondenserResult:
        """Evaluates sub-dewpoint condensation yield."""
        margin_c = round(dew_point_temp_c - panel_surface_temp_c, 2)
        dew_active = margin_c > 0.0

        if not dew_active:
            yield_l_m2 = 0.0
            total_l = 0.0
            status = "ABOVE_DEWPOINT_NO_CONDENSATION"
        else:
            yield_l_m2 = round(min(1.2, margin_c * 0.14), 3)
            total_l = round(yield_l_m2 * condenser_area_m2, 1)
            status = "SUBAMBIENT_DEW_HARVESTING_ACTIVE"

        return DewCondenserResult(
            panel_surface_temp_c=round(panel_surface_temp_c, 1),
            dew_point_temp_c=round(dew_point_temp_c, 1),
            sub_dewpoint_margin_c=margin_c,
            condensation_yield_l_m2_night=yield_l_m2,
            total_harvested_liters=total_l,
            dew_harvesting_active=dew_active,
            status=status,
        )
