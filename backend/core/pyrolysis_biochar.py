"""
Slow Biomass Pyrolysis Biochar Reactor & Syngas Thermal Valorization Engine.

Models conversion of pruned crop stalks/coffee husks into EBC/IBI-certified biochar:
- Slow pyrolysis (450-550°C, anoxic) mass partitioning: Biochar (~32%), Bio-oil (~28%), Syngas (~40%).
- H/C_org molar ratio (< 0.70 required by European Biochar Certificate for 100+ year permanence).
- Self-sustaining syngas thermal loop energy balance.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class PyrolysisReactorResult(BaseModel):
    """Mass, carbon permanence, and syngas energy balance of pyrolysis batch."""
    dry_biomass_input_kg: float
    pyrolysis_temp_c: float
    biochar_yield_kg: float
    biochar_carbon_content_pct: float
    h_c_org_molar_ratio: float
    syngas_thermal_kwh: float
    ebc_certified_permanent: bool
    reactor_status: str


@dataclass
class PyrolysisBiocharEngine:
    """
    Simulates slow pyrolysis biochar yield, H/C_org permanence, and syngas energy.
    """

    def simulate_pyrolysis(
        self,
        dry_biomass_input_kg: float = 200.0,
        pyrolysis_temp_c: float = 500.0,
    ) -> PyrolysisReactorResult:
        """
        Calculates biochar yield, fixed carbon %, H/C_org ratio, and syngas thermal output.
        """
        # Higher temperature reduces mass yield slightly but increases fixed carbon & permanence
        yield_frac = max(0.22, min(0.42, 0.42 - 0.0004 * (pyrolysis_temp_c - 300.0)))
        biochar_kg = dry_biomass_input_kg * yield_frac
        carbon_pct = min(84.0, 58.0 + 0.08 * (pyrolysis_temp_c - 300.0))
        h_c_ratio = max(0.25, 1.15 - 0.0025 * (pyrolysis_temp_c - 300.0))

        # Syngas energy ~ 1.6 kWh/kg dry biomass at >= 450C
        syngas_kwh = dry_biomass_input_kg * 1.55 if pyrolysis_temp_c >= 420.0 else dry_biomass_input_kg * 0.6
        certified = h_c_ratio < 0.70 and pyrolysis_temp_c >= 450.0
        status = "EBC_PERMANENT_BIOCHAR_PRODUCED" if certified else "TORREFACTION_LOW_PERMANENCE"

        return PyrolysisReactorResult(
            dry_biomass_input_kg=dry_biomass_input_kg,
            pyrolysis_temp_c=pyrolysis_temp_c,
            biochar_yield_kg=round(biochar_kg, 1),
            biochar_carbon_content_pct=round(carbon_pct, 1),
            h_c_org_molar_ratio=round(h_c_ratio, 3),
            syngas_thermal_kwh=round(syngas_kwh, 1),
            ebc_certified_permanent=certified,
            reactor_status=status,
        )
