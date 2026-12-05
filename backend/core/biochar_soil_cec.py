"""
Biochar Soil Cation Exchange Capacity (CEC), pH Buffering & Water Holding Engine.

Models agronomic soil amendment benefits of porous biochar in acidic basaltic soils:
- Cation Exchange Capacity (CEC) boost (cmol_c / kg) reducing nutrient leaching.
- Alkaline ash liming effect raising acidic Dalat soil pH toward 6.2.
- Microporous Available Water Capacity (AWC) expansion (%).
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class BiocharSoilAmendmentResult(BaseModel):
    """Soil physicochemical improvement after biochar incorporation."""
    biochar_dose_t_ha: float
    new_soil_cec_cmol_kg: float
    cec_gain_pct: float
    new_soil_ph: float
    awc_boost_pct: float
    soil_amendment_status: str


@dataclass
class BiocharSoilCECEngine:
    """
    Evaluates biochar CEC, pH buffering, and water-holding capacity upgrades.
    """

    def evaluate_soil_upgrade(
        self,
        biochar_dose_t_ha: float = 10.0,
        baseline_cec_cmol_kg: float = 14.0,
        baseline_soil_ph: float = 5.3,
    ) -> BiocharSoilAmendmentResult:
        """
        Calculates CEC increase, pH neutralization, and AWC boost.
        """
        cec_gain = biochar_dose_t_ha * 0.48
        new_cec = baseline_cec_cmol_kg + cec_gain
        cec_gain_pct = (cec_gain / max(1.0, baseline_cec_cmol_kg)) * 100.0

        ph_shift = min(1.4, biochar_dose_t_ha * 0.075)
        new_ph = min(7.2, baseline_soil_ph + ph_shift)
        awc_boost = min(28.0, biochar_dose_t_ha * 1.4)

        status = "OPTIMAL_SOIL_CEC_AND_PH_BUFFERED" if 5.8 <= new_ph <= 6.8 else "ADJUST_BIOCHAR_DOSE"
        return BiocharSoilAmendmentResult(
            biochar_dose_t_ha=biochar_dose_t_ha,
            new_soil_cec_cmol_kg=round(new_cec, 2),
            cec_gain_pct=round(cec_gain_pct, 1),
            new_soil_ph=round(new_ph, 2),
            awc_boost_pct=round(awc_boost, 1),
            soil_amendment_status=status,
        )
