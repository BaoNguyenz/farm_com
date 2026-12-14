"""
Sub-Surface Woodchip Denitrifying Bioreactor & Nitrate Runoff Barrier Engine.

Models heterotrophic denitrification (NO3- -> N2) of agricultural drainage
tile runoff through buried hardwood woodchip trenches, protecting downstream
watersheds from nitrate eutrophication.
"""

from pydantic import BaseModel, Field


class WoodchipDenitrifierResult(BaseModel):
    """Telemetry output for woodchip denitrifying drainage barrier."""

    influent_no3_n_mg_l: float = Field(..., description="Drainage influent NO3-N (mg/L)")
    effluent_no3_n_mg_l: float = Field(..., description="Treated effluent NO3-N (mg/L)")
    hydraulic_retention_hours: float = Field(..., description="Trench Hydraulic Retention Time (h)")
    nitrate_removal_pct: float = Field(..., description="Nitrate mass removal (%)")
    eu_nitrate_compliant: bool = Field(..., description="True when effluent_no3_n_mg_l <= 11.3 mg/L (50 mg/L NO3)")
    status: str = Field(..., description="Denitrification barrier verdict")


class WoodchipDenitrifierEngine:
    """Computes nitrate removal kinetics in woodchip denitrification trenches."""

    def denitrify_runoff(
        self,
        influent_no3_n_mg_l: float = 34.0,
        hydraulic_retention_hours: float = 10.5,
        water_temp_c: float = 20.0,
    ) -> WoodchipDenitrifierResult:
        """Simulates anaerobic woodchip denitrification of drainage runoff."""
        temp_factor = min(1.3, max(0.4, water_temp_c / 20.0))
        removal_pct = round(min(94.0, (hydraulic_retention_hours / 12.0) * 86.0 * temp_factor), 1)
        effluent = round(influent_no3_n_mg_l * (1.0 - removal_pct / 100.0), 2)
        eu_compliant = effluent <= 11.3

        if eu_compliant:
            status = "NITRATE_RUNOFF_DENITRIFIED_COMPLIANT"
        else:
            status = "HIGH_EFFLUENT_NO3_INCREASE_HRT"

        return WoodchipDenitrifierResult(
            influent_no3_n_mg_l=round(influent_no3_n_mg_l, 2),
            effluent_no3_n_mg_l=effluent,
            hydraulic_retention_hours=round(hydraulic_retention_hours, 1),
            nitrate_removal_pct=removal_pct,
            eu_nitrate_compliant=eu_compliant,
            status=status,
        )
