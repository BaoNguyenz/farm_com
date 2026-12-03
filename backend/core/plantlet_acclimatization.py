"""
Ex-Vitro Plantlet Acclimatization & Stomatal Hardening Engine.

Models transition of delicate in-vitro plantlets into greenhouse ambient air:
- Multi-stage VPD / Relative Humidity ramp-down (98% RH -> 70% RH over 14 days).
- Epicuticular wax synthesis & stomatal closure recovery.
- Expected ex-vitro survival rate (%) and hardening readiness.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field


class AcclimatizationState(BaseModel):
    """Hardening status of ex-vitro tissue-cultured plantlets."""
    hardening_day: int
    chamber_rh_pct: float
    chamber_temp_c: float
    vpd_kpa: float
    stomatal_closure_competence_pct: float = Field(..., ge=0.0, le=100.0)
    projected_survival_rate_pct: float = Field(..., ge=0.0, le=100.0)
    wilting_risk: bool
    hardening_status: str


@dataclass
class PlantletAcclimatizationEngine:
    """
    Controls ex-vitro greenhouse misting ramp-down and stomatal competence recovery.
    """

    def evaluate_hardening(
        self,
        hardening_day: int = 7,
        chamber_rh_pct: float = 86.0,
        chamber_temp_c: float = 22.0,
    ) -> AcclimatizationState:
        """
        Computes target VPD, stomatal competence, and ex-vitro survival rate.
        """
        import math
        e_sat = 0.61078 * math.exp((17.27 * chamber_temp_c) / (chamber_temp_c + 237.3))
        vpd = round(e_sat * (1.0 - chamber_rh_pct / 100.0), 3)

        # Stomata regain functional closure over 14 days
        competence = min(100.0, 25.0 + (hardening_day / 14.0) * 75.0)

        # Ideal VPD rises gently from 0.1 kPa (day 1) to 0.7 kPa (day 14)
        max_safe_vpd = 0.15 + (hardening_day / 14.0) * 0.65
        wilting = vpd > max_safe_vpd

        survival = max(40.0, 98.0 - (max(0.0, vpd - max_safe_vpd) * 65.0))
        status = "WARNING_EXCESS_VPD_WILTING_RISK" if wilting else "OPTIMAL_EX_VITRO_HARDENING"

        return AcclimatizationState(
            hardening_day=hardening_day,
            chamber_rh_pct=chamber_rh_pct,
            chamber_temp_c=chamber_temp_c,
            vpd_kpa=vpd,
            stomatal_closure_competence_pct=round(competence, 1),
            projected_survival_rate_pct=round(survival, 1),
            wilting_risk=wilting,
            hardening_status=status,
        )
