"""
Closed-Loop Geothermal Borehole Heat Exchanger (GSHE) Soil Thermal Engine.

Models vertical U-tube geothermal boreholes in Dalat volcanic basalt formations:
- Undisturbed deep-earth ground temperature (~18.5°C below 15m depth).
- Infinite Line Source (ILS) radial heat conduction and borehole thermal resistance R_b.
- Entering/Leaving Water Temperature (EWT/LWT) for heat-pump evaporator coupling.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from pydantic import BaseModel


class BoreholeThermalState(BaseModel):
    """Thermal performance of the vertical geothermal borehole loop."""
    borehole_depth_m: float
    soil_thermal_conductivity_w_m_k: float
    heat_extraction_rate_w: float
    specific_extraction_w_per_m: float
    undisturbed_ground_temp_c: float
    loop_fluid_entering_hp_temp_c: float
    loop_fluid_leaving_hp_temp_c: float
    ground_freeze_risk: bool


@dataclass
class GeothermalBoreholeEngine:
    """
    Simulates vertical closed-loop ground heat exchanger conduction via Infinite Line Source.
    """

    def simulate_borehole_loop(
        self,
        borehole_depth_m: float = 100.0,
        num_boreholes: int = 2,
        heat_extraction_w: float = 8500.0,
        undisturbed_ground_temp_c: float = 18.5,
        soil_k_w_m_k: float = 1.90,
        soil_diffusivity_m2_s: float = 8.5e-7,
        borehole_radius_m: float = 0.065,
        borehole_resistance_rb: float = 0.11,
        operating_hours: float = 8.0,
        fluid_mass_flow_kg_s: float = 0.65,
    ) -> BoreholeThermalState:
        """
        Calculates fluid temperature drop across the borehole loop during nocturnal heat extraction.
        """
        total_length = max(10.0, borehole_depth_m * num_boreholes)
        q_prime = heat_extraction_w / total_length  # W/m

        t_sec = max(600.0, operating_hours * 3600.0)
        fourier_term = math.log((4.0 * soil_diffusivity_m2_s * t_sec) / (borehole_radius_m**2))
        delta_t_ground = (q_prime / (4.0 * math.pi * soil_k_w_m_k)) * fourier_term + (q_prime * borehole_resistance_rb)

        mean_fluid_t = undisturbed_ground_temp_c - delta_t_ground
        # Fluid Cp ~ 3900 J/kg*K (water-glycol mix)
        half_delta = (heat_extraction_w / (max(0.1, fluid_mass_flow_kg_s) * 3900.0)) / 2.0
        ewt = mean_fluid_t + half_delta
        lwt = mean_fluid_t - half_delta

        return BoreholeThermalState(
            borehole_depth_m=total_length,
            soil_thermal_conductivity_w_m_k=soil_k_w_m_k,
            heat_extraction_rate_w=heat_extraction_w,
            specific_extraction_w_per_m=round(q_prime, 1),
            undisturbed_ground_temp_c=undisturbed_ground_temp_c,
            loop_fluid_entering_hp_temp_c=round(ewt, 2),
            loop_fluid_leaving_hp_temp_c=round(lwt, 2),
            ground_freeze_risk=lwt < 2.0,
        )
