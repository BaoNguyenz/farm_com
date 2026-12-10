"""
Ultra-Weak Biophoton Emission (UPE) Leaf Stress Telemetry Engine.

Models spontaneous ultra-weak photon emission (10 - 500 photons/cm2/s at
450-750 nm) from lipid peroxidation and singlet oxygen relaxation as an
early non-invasive biomarker of oxidative plant stress.
"""

from pydantic import BaseModel, Field


class BiophotonEmissionResult(BaseModel):
    """Telemetry output for leaf ultra-weak biophoton emission."""

    photon_flux_cps_cm2: float = Field(..., description="Measured biophoton flux (counts/s/cm2)")
    dark_adaptation_min: float = Field(..., description="Dark adaptation period (min)")
    lipid_peroxidation_idx: float = Field(..., description="Normalized oxidative stress index (0-1)")
    oxidative_stress_alert: bool = Field(..., description="True when photon_flux_cps_cm2 >= 180.0")
    status: str = Field(..., description="Biophoton telemetry verdict")


class BiophotonEmissionEngine:
    """Detects pre-symptomatic oxidative stress via PMT ultra-weak photon counting."""

    def measure_biophotons(
        self,
        photon_flux_cps_cm2: float = 68.0,
        dark_adaptation_min: float = 20.0,
    ) -> BiophotonEmissionResult:
        """Evaluates ultra-weak photon emission after dark adaptation."""
        # Shorter dark adaptation retains delayed luminescence artifact
        corrected_flux = photon_flux_cps_cm2 * (1.0 if dark_adaptation_min >= 15.0 else 0.8)
        lipid_idx = round(min(1.0, max(0.0, (corrected_flux - 30.0) / 300.0)), 3)
        stress_alert = corrected_flux >= 180.0

        if stress_alert:
            status = "OXIDATIVE_BURST_BIOPHOTON_ALERT"
        elif corrected_flux >= 110.0:
            status = "MILD_UPE_ELEVATION_MONITOR"
        else:
            status = "LOW_UPE_HOMEOSTASIS"

        return BiophotonEmissionResult(
            photon_flux_cps_cm2=round(corrected_flux, 1),
            dark_adaptation_min=round(dark_adaptation_min, 1),
            lipid_peroxidation_idx=lipid_idx,
            oxidative_stress_alert=stress_alert,
            status=status,
        )
