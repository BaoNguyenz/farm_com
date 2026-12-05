"""
Constructed Wetland Subsurface-Flow Hydraulics & Kadlec-Knight P-k-C* Bio-Remediation Engine.

Models agricultural runoff and greywater purification in gravel reed beds:
- Hydraulic Retention Time (HRT = porosity * volume / flow_rate) and Darcy's Law velocity.
- Kadlec-Knight P-k-C* first-order areal decay for BOD5 and COD removal with Arrhenius temp scaling.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field


class WetlandHydraulicResult(BaseModel):
    """Purification and hydraulic performance of a subsurface constructed wetland."""
    bed_area_m2: float
    flow_m3_day: float
    hydraulic_retention_days: float
    influent_bod5_mg_l: float
    effluent_bod5_mg_l: float
    bod_removal_pct: float = Field(..., ge=0.0, le=100.0)
    clogging_risk: bool
    wetland_status: str


@dataclass
class WetlandHydraulicsEngine:
    """
    Simulates subsurface gravel-bed wetland HRT and Kadlec-Knight organic decay.
    """

    def simulate_wetland_bed(
        self,
        bed_area_m2: float = 80.0,
        bed_depth_m: float = 0.65,
        gravel_porosity: float = 0.38,
        flow_m3_day: float = 6.0,
        influent_bod5_mg_l: float = 180.0,
        water_temp_c: float = 20.0,
    ) -> WetlandHydraulicResult:
        """
        Computes HRT and effluent BOD5 using Kadlec-Knight P-k-C* model.
        """
        pore_vol = bed_area_m2 * bed_depth_m * gravel_porosity
        hrt_days = pore_vol / max(0.1, flow_m3_day)
        hlr = flow_m3_day / max(1.0, bed_area_m2)  # m/day

        # Kadlec-Knight areal rate constant k_20 ~ 0.18 m/day, theta=1.06, background C*=3.5 mg/L, P=3
        k_t = 0.18 * (1.06 ** (water_temp_c - 20.0))
        c_star = 3.5
        tanks_p = 3.0
        effluent = c_star + max(0.0, influent_bod5_mg_l - c_star) / ((1.0 + k_t / (tanks_p * max(0.01, hlr))) ** tanks_p)
        removal = ((influent_bod5_mg_l - effluent) / max(1.0, influent_bod5_mg_l)) * 100.0

        clogging = hlr > 0.25
        status = "WARNING_HYDRAULIC_OVERLOAD_CLOGGING" if clogging else "OPTIMAL_BIO_REMEDIATION"

        return WetlandHydraulicResult(
            bed_area_m2=bed_area_m2,
            flow_m3_day=flow_m3_day,
            hydraulic_retention_days=round(hrt_days, 2),
            influent_bod5_mg_l=influent_bod5_mg_l,
            effluent_bod5_mg_l=round(effluent, 1),
            bod_removal_pct=round(removal, 1),
            clogging_risk=clogging,
            wetland_status=status,
        )
