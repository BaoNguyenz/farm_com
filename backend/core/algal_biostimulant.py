"""
Algal Bio-Stimulant Ultrasonic Extraction & Foliar Stress Recovery Engine.

Models downstream valorization of harvested microalgae into L-amino acid & cytokinin extract:
- Ultrasonic cavitation cell-wall disruption yield (%).
- Bio-active free L-amino acid and phytohormone concentration.
- Foliar spray dilution ratio (1:200) and canopy coverage area (ha).
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class BiostimulantExtractResult(BaseModel):
    """Bio-stimulant extraction yield and foliar application metrics."""
    dry_biomass_input_kg: float
    extraction_yield_pct: float
    concentrate_liters: float
    amino_acid_g_l: float
    foliar_coverage_ha: float
    extract_status: str


@dataclass
class AlgalBiostimulantEngine:
    """
    Simulates ultrasonic cell lysis and bio-stimulant formulation.
    """

    def extract_biostimulant(
        self,
        dry_biomass_input_kg: float = 2.2,
        ultrasonic_power_w: float = 600.0,
        sonication_minutes: float = 20.0,
    ) -> BiostimulantExtractResult:
        """
        Calculates cell lysis efficiency, amino-acid concentrate, and foliar coverage.
        """
        energy_density = (ultrasonic_power_w * sonication_minutes) / max(0.5, dry_biomass_input_kg)
        yield_pct = min(92.0, 45.0 + 47.0 * (1.0 - (1.0 / (1.0 + energy_density / 2500.0))))
        concentrate_l = dry_biomass_input_kg * 4.5 * (yield_pct / 100.0)
        amino_g_l = 120.0 * (yield_pct / 85.0)
        # 2.5 L concentrate covers 1 ha at 1:200 dilution (500 L/ha)
        coverage_ha = concentrate_l / 2.5

        return BiostimulantExtractResult(
            dry_biomass_input_kg=dry_biomass_input_kg,
            extraction_yield_pct=round(yield_pct, 1),
            concentrate_liters=round(concentrate_l, 2),
            amino_acid_g_l=round(amino_g_l, 1),
            foliar_coverage_ha=round(coverage_ha, 2),
            extract_status="HIGH_POTENCY_BIOSTIMULANT" if yield_pct >= 75.0 else "LOW_LYSIS_EFFICIENCY",
        )
