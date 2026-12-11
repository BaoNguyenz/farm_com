"""
Struvite (MgNH4PO4·6H2O) Phosphorus Crystallization Recovery Engine.

Models controlled pH (8.4 - 9.0) and Mg:P molar-ratio dosing in anaerobic
digestate supernatant to precipitate slow-release struvite fertilizer crystals
and prevent pipe scaling & downstream eutrophication.
"""

from pydantic import BaseModel, Field


class StruviteRecoveryResult(BaseModel):
    """Telemetry output for struvite crystallization reactor."""

    reactor_ph: float = Field(..., description="Crystallizer operating pH")
    mg_p_molar_ratio: float = Field(..., description="Dosed Mg:PO4 molar ratio")
    influent_po4_mg_l: float = Field(..., description="Digestate orthophosphate (mg/L)")
    p_recovery_pct: float = Field(..., description="Phosphorus precipitated as struvite (%)")
    struvite_harvest_kg_day: float = Field(..., description="Harvested slow-release struvite (kg/day)")
    crystallizer_optimal: bool = Field(..., description="True when 8.2 <= pH <= 9.2 and Mg:P >= 1.1")
    status: str = Field(..., description="Struvite reactor verdict")


class StruviteCrystallizerEngine:
    """Computes struvite precipitation efficiency from farm digestate."""

    def crystallize_struvite(
        self,
        reactor_ph: float = 8.6,
        mg_p_molar_ratio: float = 1.3,
        influent_po4_mg_l: float = 420.0,
        flow_m3_day: float = 12.0,
    ) -> StruviteRecoveryResult:
        """Simulates MgNH4PO4·6H2O fluidized-bed crystallization."""
        ph_optimal = 8.2 <= reactor_ph <= 9.2
        mg_sufficient = mg_p_molar_ratio >= 1.1
        crystallizer_optimal = ph_optimal and mg_sufficient

        if crystallizer_optimal:
            p_recovery = round(min(94.0, 74.0 + (mg_p_molar_ratio - 1.0) * 35.0), 1)
            status = "STRUVITE_CRYSTALLIZATION_OPTIMAL"
        elif reactor_ph > 9.2:
            p_recovery = 62.0
            status = "HIGH_PH_MG_OH_PRECIPITATION_RISK"
        else:
            p_recovery = round(max(15.0, 45.0 * (mg_p_molar_ratio / 1.1)), 1)
            status = "SUBOPTIMAL_SUPERSATURATION_DOSE_MG_NAOH"

        # Molecular weight ratio struvite (245.4 g/mol) / PO4 (95.0 g/mol) ~ 2.58
        po4_removed_kg = (influent_po4_mg_l / 1000.0) * flow_m3_day * (p_recovery / 100.0)
        struvite_kg = round(po4_removed_kg * 2.58, 2)

        return StruviteRecoveryResult(
            reactor_ph=round(reactor_ph, 2),
            mg_p_molar_ratio=round(mg_p_molar_ratio, 2),
            influent_po4_mg_l=round(influent_po4_mg_l, 1),
            p_recovery_pct=p_recovery,
            struvite_harvest_kg_day=struvite_kg,
            crystallizer_optimal=crystallizer_optimal,
            status=status,
        )
