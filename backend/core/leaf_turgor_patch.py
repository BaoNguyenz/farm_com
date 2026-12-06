"""
Non-Invasive Magnetic Leaf Turgor Patch Pressure (Pp) & Drought Sensing Engine.

Models Zimmer/Yara Zim-probe leaf patch clamp pressure inversely proportional to cell turgor:
- Low Pp (15-45 kPa): fully turgid leaf cells.
- Inverted midday curve / high Pp (> 75 kPa): turgor loss point & drought irrigation trigger.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class LeafTurgorResult(BaseModel):
    """Leaf cellular turgor and irrigation trigger status."""
    patch_pressure_pp_kpa: float
    estimated_cell_turgor_mpa: float
    turgor_loss_risk: bool
    irrigation_urgency: str


@dataclass
class LeafTurgorPatchEngine:
    """
    Evaluates inverse leaf patch clamp pressure Pp for direct plant-based irrigation.
    """

    def evaluate_leaf_turgor(
        self,
        patch_pressure_pp_kpa: float = 32.0,
    ) -> LeafTurgorResult:
        """
        Converts patch output pressure Pp (kPa) to estimated leaf turgor (MPa).
        """
        turgor_mpa = max(0.05, 0.85 - (patch_pressure_pp_kpa / 110.0))
        loss_risk = patch_pressure_pp_kpa >= 70.0
        if patch_pressure_pp_kpa >= 85.0:
            urgency = "CRITICAL_WILTING_IRRIGATE_NOW"
        elif loss_risk:
            urgency = "MODERATE_TURGOR_DROP_SCHEDULE_DRIP"
        else:
            urgency = "OPTIMAL_LEAF_TURGOR"

        return LeafTurgorResult(
            patch_pressure_pp_kpa=patch_pressure_pp_kpa,
            estimated_cell_turgor_mpa=round(turgor_mpa, 3),
            turgor_loss_risk=loss_risk,
            irrigation_urgency=urgency,
        )
