"""
Vermicomposting Bioreactor (Eisenia fetida) & Humic Bio-Fertilizer Engine.

Models earthworm-driven biological conversion of crop trimmings & dairy manure:
- Temperature (18-26°C) and moisture (70-80%) metabolic rate envelope.
- C:N ratio stabilization toward mature vermicast (C:N <= 15) and earthworm biomass accrual.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class VermicompostResult(BaseModel):
    """Maturation and yield telemetry of a vermicompost bed."""
    feedstock_kg: float
    bed_temp_c: float
    bed_moisture_pct: float
    vermicast_yield_kg: float
    earthworm_biomass_gain_kg: float
    final_cn_ratio: float
    bed_healthy: bool
    reactor_status: str


@dataclass
class VermicompostReactorEngine:
    """
    Simulates Eisenia fetida vermicomposting maturation and earthworm growth.
    """

    def simulate_vermicompost(
        self,
        feedstock_kg: float = 300.0,
        bed_temp_c: float = 22.0,
        bed_moisture_pct: float = 75.0,
        retention_days: int = 35,
    ) -> VermicompostResult:
        """
        Calculates vermicast output, earthworm biomass gain, and C:N stabilization.
        """
        healthy = 15.0 <= bed_temp_c <= 28.0 and 65.0 <= bed_moisture_pct <= 85.0
        rate = 1.0 if healthy else 0.45
        vermicast_kg = feedstock_kg * 0.52 * rate
        worm_gain_kg = feedstock_kg * 0.045 * rate * (retention_days / 35.0)
        cn_ratio = max(11.0, 26.0 - (retention_days * 0.36 * rate))
        status = "MATURE_HUMIC_VERMICAST" if (healthy and cn_ratio <= 15.0) else "STRESSED_OR_IMMATURE_BED"

        return VermicompostResult(
            feedstock_kg=feedstock_kg,
            bed_temp_c=bed_temp_c,
            bed_moisture_pct=bed_moisture_pct,
            vermicast_yield_kg=round(vermicast_kg, 1),
            earthworm_biomass_gain_kg=round(worm_gain_kg, 2),
            final_cn_ratio=round(cn_ratio, 1),
            bed_healthy=healthy,
            reactor_status=status,
        )
