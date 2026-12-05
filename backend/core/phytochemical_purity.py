"""
Fractional Separator Cascade & Phytochemical HPLC Purity Grading Engine.

Models downstream depressurization separation and nutraceutical quality assurance:
- Multi-stage cyclone separator recovery (%) of bioactive polyphenols/terpenes.
- Zero-solvent-residue guarantee (0.0 ppm hexane/ethanol) and HPLC purity grading.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class PhytochemicalGradeResult(BaseModel):
    """Purity and recovery metrics of scCO2 botanical extract."""
    raw_extract_g: float
    separator_recovery_pct: float
    purified_active_g: float
    hplc_purity_pct: float
    residual_solvent_ppm: float
    quality_tier: str


@dataclass
class PhytochemicalPurityEngine:
    """
    Evaluates fractional separator recovery and HPLC nutraceutical grading.
    """

    def grade_extract(
        self,
        raw_extract_g: float = 280.0,
        separator_pressure_bar: float = 45.0,
        separator_temp_c: float = 25.0,
    ) -> PhytochemicalGradeResult:
        """
        Calculates cyclone recovery, active purity, and nutraceutical grade.
        """
        recovery = 94.0 if separator_pressure_bar <= 55.0 and separator_temp_c <= 30.0 else 82.0
        purified_g = raw_extract_g * (recovery / 100.0)
        purity_pct = 96.5 if separator_pressure_bar <= 55.0 else 88.0
        tier = "NUTRACEUTICAL_GRADE_A" if purity_pct >= 95.0 else "COSMETIC_GRADE_B"

        return PhytochemicalGradeResult(
            raw_extract_g=raw_extract_g,
            separator_recovery_pct=recovery,
            purified_active_g=round(purified_g, 1),
            hplc_purity_pct=purity_pct,
            residual_solvent_ppm=0.0,
            quality_tier=tier,
        )
