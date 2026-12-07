"""
Cryopreserved Germplasm Viability & Ice-Crystal Risk Engine.

Models PVS2 cryoprotectant dehydration, seed moisture window (5-8%),
cooling-rate vitrification vs intracellular ice crystallization, and
post-thaw regeneration rate.
"""

from pydantic import BaseModel, Field


class GermplasmViabilityResult(BaseModel):
    """Telemetry output for cryopreserved germplasm accession."""

    accession_id: str = Field(..., description="Germplasm accession code")
    seed_moisture_pct: float = Field(..., description="Desiccated moisture content (%)")
    cooling_rate_c_min: float = Field(..., description="Cryo cooling rate (C/min)")
    ice_crystal_risk_pct: float = Field(..., description="Intracellular ice formation risk (%)")
    post_thaw_viability_pct: float = Field(..., description="Projected post-thaw germination (%)")
    cryo_viable: bool = Field(..., description="True when post_thaw_viability_pct >= 80%")
    status: str = Field(..., description="Germplasm preservation verdict")


class GermplasmViabilityEngine:
    """Evaluates seed/meristem desiccation and vitrification survival."""

    def assess_viability(
        self,
        accession_id: str = "FRAGARIA-HL-08",
        seed_moisture_pct: float = 6.5,
        cooling_rate_c_min: float = 120.0,
    ) -> GermplasmViabilityResult:
        """Computes ice-crystal risk and post-thaw viability."""
        # Excess moisture (> 10%) causes lethal intracellular ice crystals
        moisture_penalty = max(0.0, (seed_moisture_pct - 8.0) * 8.5) + max(0.0, (4.0 - seed_moisture_pct) * 4.0)
        rate_bonus = min(10.0, cooling_rate_c_min / 15.0)
        ice_risk = round(min(95.0, max(1.5, moisture_penalty + max(0.0, (50.0 - cooling_rate_c_min) * 0.4))), 1)
        viability = round(max(5.0, min(98.0, 90.0 + rate_bonus - ice_risk * 0.85)), 1)
        cryo_viable = viability >= 80.0

        if not cryo_viable:
            status = "ICE_CRYSTALLIZATION_RISK_REDRY"
        else:
            status = "HIGH_VIABILITY_CRYO_ACCESSION"

        return GermplasmViabilityResult(
            accession_id=accession_id,
            seed_moisture_pct=round(seed_moisture_pct, 1),
            cooling_rate_c_min=round(cooling_rate_c_min, 1),
            ice_crystal_risk_pct=ice_risk,
            post_thaw_viability_pct=viability,
            cryo_viable=cryo_viable,
            status=status,
        )
