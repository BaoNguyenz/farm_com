"""
Microalgae Tubular Photobioreactor (PBR) CO2 Bio-Fixation & Biomass Kinetics Engine.

Models Spirulina platensis / Chlorella vulgaris cultivation using scrubbed biogas CO2:
- Beer-Lambert light attenuation across tubular reactor diameter.
- Monod light- and temperature-limited specific growth rate (day^-1).
- Stoichiometric CO2 bio-fixation (1.83 kg CO2 / kg dry algal biomass).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from pydantic import BaseModel


class MicroalgaePBRResult(BaseModel):
    """Biomass productivity and CO2 bio-fixation of the photobioreactor."""
    reactor_volume_l: float
    biomass_conc_g_l: float
    specific_growth_rate_per_day: float
    daily_biomass_yield_kg: float
    co2_captured_kg_day: float
    pbr_status: str


@dataclass
class MicroalgaePBREngine:
    """
    Simulates tubular PBR light-limited algal growth and CO2 sequestration.
    """

    def simulate_pbr_growth(
        self,
        reactor_volume_l: float = 2000.0,
        biomass_conc_g_l: float = 1.6,
        incident_par_umol_m2_s: float = 450.0,
        culture_temp_c: float = 29.0,
        tube_diameter_m: float = 0.08,
    ) -> MicroalgaePBRResult:
        """
        Computes average irradiance via Beer-Lambert law and Monod specific growth rate.
        """
        # Beer-Lambert attenuation: I_avg = I0 * (1 - exp(-k*X*d)) / (k*X*d)
        k_ext = 0.14  # m^2 / g
        optical_depth = max(0.05, k_ext * (biomass_conc_g_l * 10.0) * tube_diameter_m)
        i_avg = incident_par_umol_m2_s * ((1.0 - math.exp(-optical_depth)) / optical_depth)

        # Haldane/Monod light saturation + cardinal temperature factor (optimum 30C)
        mu_max = 1.15
        f_light = i_avg / (i_avg + 110.0)
        f_temp = max(0.1, 1.0 - 0.008 * ((culture_temp_c - 30.0) ** 2))
        mu = mu_max * f_light * f_temp

        daily_biomass_kg = (reactor_volume_l * biomass_conc_g_l * mu) / 1000.0
        co2_fixed_kg = daily_biomass_kg * 1.83
        status = "OPTIMAL_CO2_BIOFIXATION" if mu >= 0.45 else "LIGHT_OR_TEMP_LIMITED"

        return MicroalgaePBRResult(
            reactor_volume_l=reactor_volume_l,
            biomass_conc_g_l=biomass_conc_g_l,
            specific_growth_rate_per_day=round(mu, 3),
            daily_biomass_yield_kg=round(daily_biomass_kg, 2),
            co2_captured_kg_day=round(co2_fixed_kg, 2),
            pbr_status=status,
        )
