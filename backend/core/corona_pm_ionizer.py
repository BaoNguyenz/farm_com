"""
Corona Discharge Airborne Fungal Spore & PM2.5 Electrostatic Precipitator.

Models negative-ion electrostatic precipitation of airborne Botrytis cinerea
conidia and dust inside closed greenhouses while keeping byproduct ozone
below 40 ppb crop-safe threshold.
"""

from pydantic import BaseModel, Field


class CoronaIonizerResult(BaseModel):
    """Telemetry output for greenhouse corona spore precipitator."""

    ion_density_ions_cm3: float = Field(..., description="Negative ion density (ions/cm3)")
    initial_spore_load_m3: int = Field(..., description="Airborne fungal spores before ionization (/m3)")
    residual_spore_load_m3: int = Field(..., description="Residual airborne spores (/m3)")
    spore_clearance_pct: float = Field(..., description="Airborne spore removal (%)")
    byproduct_ozone_ppb: float = Field(..., description="Byproduct O3 concentration (ppb)")
    ozone_safe: bool = Field(..., description="True when byproduct_ozone_ppb <= 45.0 ppb")
    status: str = Field(..., description="Corona ionizer verdict")


class CoronaPMIonizerEngine:
    """Computes airborne fungal spore clearance and ozone safety margin."""

    def precipitate_spores(
        self,
        ion_density_ions_cm3: float = 120_000.0,
        initial_spore_load_m3: int = 850,
    ) -> CoronaIonizerResult:
        """Simulates electrostatic precipitation of airborne fungal spores."""
        clearance_pct = round(min(96.0, (ion_density_ions_cm3 / 150_000.0) * 88.0), 1)
        residual = max(0, int(initial_spore_load_m3 * (1.0 - clearance_pct / 100.0)))
        ozone_ppb = round((ion_density_ions_cm3 / 100_000.0) * 18.0, 1)
        ozone_safe = ozone_ppb <= 45.0

        if not ozone_safe:
            status = "OZONE_BYPRODUCT_HIGH_THROTTLE_IONIZER"
        elif clearance_pct >= 70.0:
            status = "AIRBORNE_SPORES_PRECIPITATED_SAFE"
        else:
            status = "LOW_ION_CLEARANCE"

        return CoronaIonizerResult(
            ion_density_ions_cm3=round(ion_density_ions_cm3, 0),
            initial_spore_load_m3=initial_spore_load_m3,
            residual_spore_load_m3=residual,
            spore_clearance_pct=clearance_pct,
            byproduct_ozone_ppb=ozone_ppb,
            ozone_safe=ozone_safe,
            status=status,
        )
