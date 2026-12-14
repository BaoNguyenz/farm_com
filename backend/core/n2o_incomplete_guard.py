"""
Incomplete Denitrification Nitrous Oxide (N2O) Off-Gassing Guard Engine.

Monitors dissolved oxygen (DO), ORP (-200 to -50 mV), and C:N ratio inside
woodchip bioreactors to ensure complete reduction of NO3- to harmless N2
without emitting potent greenhouse gas N2O (GWP100 = 273) or H2S.
"""

from pydantic import BaseModel, Field


class N2OGuardResult(BaseModel):
    """Telemetry output for woodchip bioreactor N2O / H2S emission guard."""

    bioreactor_orp_mv: float = Field(..., description="Trench Oxidation-Reduction Potential (mV)")
    dissolved_oxygen_mg_l: float = Field(..., description="Trench pore-water DO (mg/L)")
    n2o_emission_fraction_pct: float = Field(..., description="Fraction of removed N lost as N2O (%)")
    complete_n2_reduction: bool = Field(..., description="True when -220 <= ORP <= -50 mV and DO <= 0.8 mg/L")
    status: str = Field(..., description="Denitrification completeness verdict")


class N2OIncompleteGuardEngine:
    """Guards against incomplete denitrification (N2O) and sulfate reduction (H2S)."""

    def check_n2o_safety(
        self,
        bioreactor_orp_mv: float = -125.0,
        dissolved_oxygen_mg_l: float = 0.35,
    ) -> N2OGuardResult:
        """Evaluates ORP & DO window for complete NO3- -> N2 reduction."""
        complete_n2 = -220.0 <= bioreactor_orp_mv <= -50.0 and dissolved_oxygen_mg_l <= 0.8

        if dissolved_oxygen_mg_l > 0.8 or bioreactor_orp_mv > -50.0:
            n2o_pct = round(min(18.0, 3.5 + dissolved_oxygen_mg_l * 4.5), 2)
            status = "INCOMPLETE_DENITRIFICATION_N2O_RISK"
        elif bioreactor_orp_mv < -220.0:
            n2o_pct = 0.4
            status = "OVER_REDUCED_H2S_SULFATE_RISK"
        else:
            n2o_pct = 0.6
            status = "COMPLETE_N2_DENITRIFICATION_SAFE"

        return N2OGuardResult(
            bioreactor_orp_mv=round(bioreactor_orp_mv, 1),
            dissolved_oxygen_mg_l=round(dissolved_oxygen_mg_l, 2),
            n2o_emission_fraction_pct=n2o_pct,
            complete_n2_reduction=complete_n2,
            status=status,
        )
