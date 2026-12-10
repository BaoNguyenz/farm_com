"""
Sodium Adsorption Ratio (SAR) & Gypsum Exchange Remediation Engine.

Models Na+ / (Ca2+ + Mg2+) cation exchange balance, clay flocculation
recovery, and infiltration restoration in sodic-saline soils.
"""

from pydantic import BaseModel, Field


class SodiumSARResult(BaseModel):
    """Telemetry output for soil SAR remediation."""

    na_meq_l: float = Field(..., description="Soil solution Na+ (meq/L)")
    ca_mg_meq_l: float = Field(..., description="Soil solution Ca2+ + Mg2+ (meq/L)")
    sar_index: float = Field(..., description="Sodium Adsorption Ratio (SAR)")
    gypsum_dose_kg_ha: float = Field(..., description="Recommended CaSO4.2H2O amendment (kg/ha)")
    infiltration_rate_mm_h: float = Field(..., description="Restored soil infiltration rate (mm/h)")
    sodic_dispersion_safe: bool = Field(..., description="True when sar_index <= 6.0")
    status: str = Field(..., description="SAR remediation verdict")


class SodiumSARRemediationEngine:
    """Computes SAR and gypsum Ca2+ replacement for sodic soil permeability."""

    def remediate_sodic_soil(
        self,
        na_meq_l: float = 12.0,
        ca_mg_meq_l: float = 16.0,
    ) -> SodiumSARResult:
        """Computes SAR = Na / sqrt((Ca + Mg) / 2) and gypsum requirement."""
        denom = max(0.5, (ca_mg_meq_l / 2.0) ** 0.5)
        sar_index = round(na_meq_l / denom, 2)
        sodic_safe = sar_index <= 6.0

        if sodic_safe:
            gypsum_kg_ha = 0.0
            infiltration = round(min(32.0, 28.0 - sar_index * 1.1), 1)
            status = "SOIL_STRUCTURE_FLOCCULATED_SAFE"
        else:
            gypsum_kg_ha = round((sar_index - 6.0) * 380.0, 1)
            infiltration = round(max(2.5, 22.0 - sar_index * 1.2), 1)
            status = "SODIC_CLAY_DISPERSION_APPLY_GYPSUM"

        return SodiumSARResult(
            na_meq_l=round(na_meq_l, 2),
            ca_mg_meq_l=round(ca_mg_meq_l, 2),
            sar_index=sar_index,
            gypsum_dose_kg_ha=gypsum_kg_ha,
            infiltration_rate_mm_h=infiltration,
            sodic_dispersion_safe=sodic_safe,
            status=status,
        )
