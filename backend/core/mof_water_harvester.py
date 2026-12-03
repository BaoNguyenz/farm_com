"""
Metal-Organic Framework (MOF-303) Solar-Driven Atmospheric Water Harvesting Engine.

Models cyclic sorption-desorption water extraction from low-humidity air:
- MOF-303 S-shaped water vapor uptake isotherm (0.35 g H2O / g MOF at RH >= 25%).
- Solar-thermal regeneration desorption at 75-85°C and condenser water recovery.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class MOFHarvestResult(BaseModel):
    """Water production metrics of a MOF-303 atmospheric water harvester."""
    mof_bed_mass_kg: float
    ambient_rh_pct: float
    solar_desorption_temp_c: float
    specific_uptake_g_per_g: float
    water_produced_liters_per_cycle: float
    harvester_status: str


@dataclass
class MOFWaterHarvesterEngine:
    """
    Simulates MOF-303 adsorption and solar-thermal condenser desorption.
    """

    def simulate_mof_cycle(
        self,
        mof_bed_mass_kg: float = 25.0,
        ambient_rh_pct: float = 42.0,
        solar_desorption_temp_c: float = 82.0,
    ) -> MOFHarvestResult:
        """
        Calculates MOF-303 water uptake (step-isotherm around RH 20%) and condensation yield.
        """
        # MOF-303 step isotherm: sharp uptake above 18% RH up to ~0.38 g/g
        if ambient_rh_pct < 15.0:
            uptake = 0.05
        elif ambient_rh_pct < 25.0:
            uptake = 0.05 + (ambient_rh_pct - 15.0) * 0.028
        else:
            uptake = min(0.38, 0.33 + (ambient_rh_pct - 25.0) * 0.001)

        # Desorption efficiency rises between 65C and 85C
        desorp_eff = max(0.0, min(0.92, (solar_desorption_temp_c - 55.0) / 30.0))
        liters = mof_bed_mass_kg * uptake * desorp_eff
        status = "SOLAR_DESORPTION_HARVESTING" if liters >= 3.0 else "LOW_DESORPTION_TEMP"

        return MOFHarvestResult(
            mof_bed_mass_kg=mof_bed_mass_kg,
            ambient_rh_pct=ambient_rh_pct,
            solar_desorption_temp_c=solar_desorption_temp_c,
            specific_uptake_g_per_g=round(uptake, 3),
            water_produced_liters_per_cycle=round(liters, 2),
            harvester_status=status,
        )
