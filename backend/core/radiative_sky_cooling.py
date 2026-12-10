"""
Passive Daytime Radiative Sky Cooling (8-13 um Atmospheric Window) Engine.

Models BaSO4 / meta-polymer photonic emitter panels radiating heat directly
to deep space (3 K) through the 8-13 um infrared atmospheric window, achieving
sub-ambient cooling without electricity.
"""

from pydantic import BaseModel, Field


class RadiativeCoolingResult(BaseModel):
    """Telemetry output for passive radiative sky cooling panels."""

    ambient_air_temp_c: float = Field(..., description="Ambient air temperature (C)")
    cloud_cover_pct: float = Field(..., description="Sky cloud cover (%)")
    solar_reflectance_pct: float = Field(..., description="Solar spectrum reflectance (%)")
    ir_emissivity_8_13um: float = Field(..., description="8-13 um atmospheric window emissivity")
    net_cooling_power_w_m2: float = Field(..., description="Net radiative cooling flux (W/m2)")
    panel_surface_temp_c: float = Field(..., description="Sub-ambient emitter temperature (C)")
    sub_ambient_achieved: bool = Field(..., description="True when panel_surface_temp_c < ambient_air_temp_c")
    status: str = Field(..., description="Radiative cooling verdict")


class RadiativeSkyCoolingEngine:
    """Computes net 8-13 um radiative cooling power and sub-ambient temperature drop."""

    def compute_sky_cooling(
        self,
        ambient_air_temp_c: float = 31.0,
        cloud_cover_pct: float = 15.0,
        solar_reflectance_pct: float = 96.5,
        ir_emissivity_8_13um: float = 0.94,
    ) -> RadiativeCoolingResult:
        """Simulates daytime/nighttime passive radiative heat rejection."""
        clear_sky_factor = max(0.15, 1.0 - (cloud_cover_pct / 100.0) * 0.78)
        solar_absorption_penalty = max(0.0, (100.0 - solar_reflectance_pct) * 8.5)
        net_power_w_m2 = round(max(-20.0, 125.0 * ir_emissivity_8_13um * clear_sky_factor - solar_absorption_penalty), 1)
        temp_drop = net_power_w_m2 * 0.068
        panel_temp = round(ambient_air_temp_c - temp_drop, 1)
        sub_ambient = panel_temp < ambient_air_temp_c

        if not sub_ambient:
            status = "OVERCAST_OR_FOULED_NO_SUBAMBIENT"
        elif net_power_w_m2 >= 65.0:
            status = "PASSIVE_RADIATIVE_COOLING_OPTIMAL"
        else:
            status = "MODERATE_RADIATIVE_COOLING"

        return RadiativeCoolingResult(
            ambient_air_temp_c=round(ambient_air_temp_c, 1),
            cloud_cover_pct=round(cloud_cover_pct, 1),
            solar_reflectance_pct=round(solar_reflectance_pct, 1),
            ir_emissivity_8_13um=round(ir_emissivity_8_13um, 2),
            net_cooling_power_w_m2=net_power_w_m2,
            panel_surface_temp_c=panel_temp,
            sub_ambient_achieved=sub_ambient,
            status=status,
        )
