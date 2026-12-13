"""
Dark-Fermentation Bio-Hydrogen Bioreactor Engine (Clostridium thermocellum).

Models anaerobic dark fermentation of fruit-processing waste pulp (120 kg/day)
into high-purity bio-hydrogen (H2) gas at 55 C, tracking H2 molar yield and
biogas-CO2 purity.
"""

from pydantic import BaseModel, Field


class DarkFermentationH2Result(BaseModel):
    """Telemetry output for dark-fermentation bio-H2 bioreactor."""

    feedstock_kg_day: float = Field(..., description="Fruit/crop waste pulp feed (kg/day)")
    reactor_temp_c: float = Field(..., description="Thermophilic bioreactor temperature (C)")
    h2_yield_m3_day: float = Field(..., description="Daily bio-hydrogen gas yield (Nm3/day)")
    h2_purity_pct: float = Field(..., description="H2 gas fraction vs CO2 (%)")
    thermophilic_optimal: bool = Field(..., description="True when 50.0 <= reactor_temp_c <= 60.0 C")
    status: str = Field(..., description="Dark-fermentation H2 verdict")


class DarkFermentationH2Engine:
    """Computes thermophilic dark-fermentation bio-hydrogen production."""

    def ferment_bio_h2(
        self,
        feedstock_kg_day: float = 120.0,
        reactor_temp_c: float = 55.0,
        volatile_solids_pct: float = 18.0,
    ) -> DarkFermentationH2Result:
        """Simulates anaerobic dark fermentation of crop waste to bio-H2."""
        thermophilic_optimal = 50.0 <= reactor_temp_c <= 60.0
        temp_factor = 1.0 if thermophilic_optimal else max(0.3, 1.0 - abs(reactor_temp_c - 55.0) * 0.05)
        vs_kg = feedstock_kg_day * (volatile_solids_pct / 100.0)
        # ~0.35 Nm3 H2 / kg VS under optimal Clostridium dark fermentation
        h2_m3_day = round(vs_kg * 0.35 * temp_factor, 2)
        h2_purity = round(min(68.0, 48.0 + temp_factor * 14.0), 1)

        if not thermophilic_optimal:
            status = "SUBOPTIMAL_TEMP_H2_YIELD_DROP"
        elif h2_m3_day >= 6.0:
            status = "DARK_FERMENTATION_BIO_H2_OPTIMAL"
        else:
            status = "LOW_FEEDSTOCK_RATE"

        return DarkFermentationH2Result(
            feedstock_kg_day=round(feedstock_kg_day, 1),
            reactor_temp_c=round(reactor_temp_c, 1),
            h2_yield_m3_day=h2_m3_day,
            h2_purity_pct=h2_purity,
            thermophilic_optimal=thermophilic_optimal,
            status=status,
        )
