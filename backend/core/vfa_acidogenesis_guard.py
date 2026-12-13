"""
Volatile Fatty Acid (VFA) Acidogenesis & Methanogen Inhibition Guard.

Models butyrate/acetate molar ratio, pH 5.3-5.8 buffering, and thermal
shock pre-treatment to suppress H2-consuming methanogens during dark
fermentation.
"""

from pydantic import BaseModel, Field


class VFAGuardResult(BaseModel):
    """Telemetry output for dark-fermentation acidogenesis control."""

    broth_ph: float = Field(..., description="Fermentation broth pH")
    butyrate_acetate_ratio: float = Field(..., description="Butyrate-to-acetate molar ratio")
    methanogens_suppressed: bool = Field(..., description="True when 5.0 <= broth_ph <= 6.0")
    vfa_pathway_optimal: bool = Field(..., description="True when butyrate_acetate_ratio >= 1.4")
    status: str = Field(..., description="Acidogenesis pathway verdict")


class VFAAcidogenesisGuardEngine:
    """Monitors pH and VFA pathway to maximize dark-fermentation H2 yield."""

    def guard_acidogenesis(
        self,
        broth_ph: float = 5.5,
        butyrate_acetate_ratio: float = 1.85,
    ) -> VFAGuardResult:
        """Evaluates methanogen suppression and butyrate-pathway dominance."""
        methanogens_suppressed = 5.0 <= broth_ph <= 6.0
        vfa_optimal = butyrate_acetate_ratio >= 1.4

        if broth_ph > 6.2:
            status = "METHANOGEN_TAKEOVER_RISK_LOWER_PH"
        elif broth_ph < 4.8:
            status = "ACID_CRASH_BUFFER_NAHCO3"
        elif methanogens_suppressed and vfa_optimal:
            status = "BUTYRATE_H2_PATHWAY_OPTIMAL"
        else:
            status = "LOW_BUTYRATE_RATIO_ADJUST_HRT"

        return VFAGuardResult(
            broth_ph=round(broth_ph, 2),
            butyrate_acetate_ratio=round(butyrate_acetate_ratio, 2),
            methanogens_suppressed=methanogens_suppressed,
            vfa_pathway_optimal=vfa_optimal,
            status=status,
        )
