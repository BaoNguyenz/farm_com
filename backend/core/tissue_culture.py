"""
Plant Tissue Culture Micropropagation & Temporary Immersion Bioreactor (TIB) Engine.

Models in-vitro clonal propagation of disease-free elite cultivars:
- Exponential shoot multiplication rate in Murashige & Skoog (MS) liquid medium.
- Temporary Immersion Bioreactor (TIB) aeration & immersion duty cycle (prevents hyperhydricity).
- Sucrose carbon source depletion and contamination risk monitoring.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class BioreactorBatchState(BaseModel):
    """In-vitro micropropagation status of a TIB vessel."""
    initial_explants: int
    culture_days: int
    current_shoot_count: int
    multiplication_factor: float
    remaining_sucrose_g_l: float
    hyperhydricity_risk: bool
    contamination_risk: bool
    bioreactor_status: str


@dataclass
class TissueCultureEngine:
    """
    Simulates Temporary Immersion Bioreactor (TIB) shoot multiplication & medium depletion.
    """

    def simulate_tib_cycle(
        self,
        initial_explants: int = 50,
        culture_days: int = 28,
        doubling_time_days: float = 9.0,
        initial_sucrose_g_l: float = 30.0,
        immersion_minutes_per_6h: float = 3.0,
        aseptic_filter_integrity_pct: float = 99.8,
    ) -> BioreactorBatchState:
        """
        Calculates clonal shoot multiplication, MS medium sucrose depletion, and hyperhydricity.
        """
        growth_cycles = culture_days / max(1.0, doubling_time_days)
        mult_factor = 2.0 ** growth_cycles
        shoots = int(round(initial_explants * mult_factor))

        # Sucrose uptake ~ 0.015 g/L per shoot-equivalent-day / vessel
        sucrose_used = min(initial_sucrose_g_l, (shoots / max(1, initial_explants)) * 4.2)
        rem_sucrose = max(0.0, round(initial_sucrose_g_l - sucrose_used, 2))

        hyperhydricity = immersion_minutes_per_6h > 10.0
        contamination = aseptic_filter_integrity_pct < 98.0

        if contamination:
            status = "CRITICAL_CONTAMINATION_ABORT"
        elif hyperhydricity:
            status = "WARNING_HYPERHYDRICITY_REDUCE_IMMERSION"
        elif rem_sucrose < 3.0:
            status = "MEDIA_REFRESH_REQUIRED"
        else:
            status = "OPTIMAL_IN_VITRO_MULTIPLICATION"

        return BioreactorBatchState(
            initial_explants=initial_explants,
            culture_days=culture_days,
            current_shoot_count=shoots,
            multiplication_factor=round(mult_factor, 2),
            remaining_sucrose_g_l=rem_sucrose,
            hyperhydricity_risk=hyperhydricity,
            contamination_risk=contamination,
            bioreactor_status=status,
        )
