"""
Fog Chamber Condensate Recirculation & Water-Savings Ledger Engine.

Models closed-loop recovery of unabsorbed root-chamber mist back into the
chilled nutrient sump, maintaining EC stability and 95%+ water savings.
"""

from pydantic import BaseModel, Field


class FogRecirculationResult(BaseModel):
    """Telemetry output for closed-loop fogponics condensate recovery."""

    atomized_l_day: float = Field(..., description="Daily atomized nutrient volume (L/day)")
    recovered_condensate_l_day: float = Field(..., description="Recovered condensate returned to sump (L/day)")
    net_crop_water_used_l_day: float = Field(..., description="Net crop transpiration water (L/day)")
    water_saved_vs_soil_pct: float = Field(..., description="Water savings vs open-field soil (%)")
    ec_drift_ms_cm: float = Field(..., description="Sump EC drift (mS/cm)")
    loop_closed: bool = Field(..., description="True when water_saved_vs_soil_pct >= 92.0%")
    status: str = Field(..., description="Recirculation loop verdict")


class FogChamberRecirculationEngine:
    """Computes closed-loop condensate recovery and EC stability in fogponics."""

    def evaluate_recirculation(
        self,
        atomized_l_day: float = 180.0,
        condensate_recovery_pct: float = 82.0,
        ec_drift_ms_cm: float = 0.08,
    ) -> FogRecirculationResult:
        """Evaluates condensate recovery and net water savings."""
        recovered_l = round(atomized_l_day * (condensate_recovery_pct / 100.0), 1)
        net_used = round(max(1.0, atomized_l_day - recovered_l), 1)
        water_saved = round(min(97.5, 86.0 + (condensate_recovery_pct / 100.0) * 11.5), 1)
        loop_closed = water_saved >= 92.0 and abs(ec_drift_ms_cm) <= 0.25

        if not loop_closed:
            status = "RECIRCULATION_DRIFT_REBALANCE_SUMP"
        else:
            status = "CLOSED_LOOP_FOGPONICS_95PCT_SAVED"

        return FogRecirculationResult(
            atomized_l_day=round(atomized_l_day, 1),
            recovered_condensate_l_day=recovered_l,
            net_crop_water_used_l_day=net_used,
            water_saved_vs_soil_pct=water_saved,
            ec_drift_ms_cm=round(ec_drift_ms_cm, 2),
            loop_closed=loop_closed,
            status=status,
        )
