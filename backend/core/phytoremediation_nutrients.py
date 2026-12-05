"""
Macrophyte Phytoremediation, Denitrification & Nutrient Recovery Engine.

Models Phragmites australis & Typha nutrient stripping in constructed wetlands:
- Microbial nitrification-denitrification of nitrate runoff (NO3- -> N2).
- Gravel/iron-oxide substrate phosphorus sorption and macrophyte biomass harvest recovery.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class PhytoremediationResult(BaseModel):
    """Nitrogen and phosphorus polishing outcome for agricultural runoff."""
    influent_nitrate_mg_l: float
    effluent_nitrate_mg_l: float
    influent_phosphate_mg_l: float
    effluent_phosphate_mg_l: float
    harvestable_macrophyte_biomass_kg: float
    effluent_reuse_compliant: bool
    remediation_status: str


@dataclass
class PhytoremediationNutrientsEngine:
    """
    Simulates macrophyte N/P uptake and microbial denitrification.
    """

    def evaluate_nutrient_stripping(
        self,
        influent_nitrate_mg_l: float = 48.0,
        influent_phosphate_mg_l: float = 8.5,
        hrt_days: float = 3.3,
        water_temp_c: float = 20.0,
        bed_area_m2: float = 80.0,
    ) -> PhytoremediationResult:
        """
        Calculates nitrate and phosphate attenuation and harvestable reed biomass.
        """
        import math
        k_n = 0.48 * (1.07 ** (water_temp_c - 20.0))
        k_p = 0.32
        eff_n = influent_nitrate_mg_l * math.exp(-k_n * hrt_days)
        eff_p = influent_phosphate_mg_l * math.exp(-k_p * hrt_days)

        # Harvestable Phragmites dry biomass ~ 1.8 kg/m2/season -> daily accrual
        biomass_kg = bed_area_m2 * 0.015 * ((influent_nitrate_mg_l - eff_n) / 40.0)
        compliant = eff_n <= 15.0 and eff_p <= 4.0
        status = "REUSE_COMPLIANT_EFFLUENT" if compliant else "POLISHING_STAGE_REQUIRED"

        return PhytoremediationResult(
            influent_nitrate_mg_l=influent_nitrate_mg_l,
            effluent_nitrate_mg_l=round(eff_n, 2),
            influent_phosphate_mg_l=influent_phosphate_mg_l,
            effluent_phosphate_mg_l=round(eff_p, 2),
            harvestable_macrophyte_biomass_kg=round(biomass_kg, 2),
            effluent_reuse_compliant=compliant,
            remediation_status=status,
        )
