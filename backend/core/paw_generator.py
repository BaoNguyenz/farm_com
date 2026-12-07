"""
Dielectric Barrier Discharge (DBD) Plasma-Activated Water (PAW) Generator.

Models reactive oxygen and nitrogen species (RONS: H2O2, NO3-, NO2-),
oxidation-reduction potential (ORP), pH acidification, and antimicrobial
efficacy for chemical-free foliar sanitation and fertigation.
"""

from pydantic import BaseModel, Field


class PAWGenerationResult(BaseModel):
    """Telemetry output for a Plasma-Activated Water batch."""

    discharge_power_w: float = Field(..., description="DBD plasma discharge power (W)")
    treatment_time_min: float = Field(..., description="Plasma activation duration (min)")
    water_volume_l: float = Field(..., description="Batch volume (L)")
    h2o2_mg_l: float = Field(..., description="Hydrogen peroxide concentration (mg/L)")
    no3_mg_l: float = Field(..., description="Nitrate concentration (mg/L)")
    no2_mg_l: float = Field(..., description="Nitrite concentration (mg/L)")
    orp_mv: float = Field(..., description="Oxidation-reduction potential (mV)")
    ph_value: float = Field(..., description="Post-activation pH")
    pathogen_log_reduction: float = Field(..., description="Log10 bacterial/fungal reduction")
    safe_for_foliar_spray: bool = Field(..., description="Whether pH and H2O2 are safe for leaves")
    status: str = Field(..., description="Operational verdict")


class PAWGeneratorEngine:
    """Computes RONS chemistry and sanitation performance for DBD-PAW reactors."""

    def __init__(self, ambient_ph: float = 7.0) -> None:
        self.ambient_ph = ambient_ph

    def activate_water(
        self,
        discharge_power_w: float = 180.0,
        treatment_time_min: float = 15.0,
        water_volume_l: float = 20.0,
    ) -> PAWGenerationResult:
        """Simulates DBD plasma activation of irrigation water."""
        vol = max(1.0, water_volume_l)
        energy_density_kj_l = (discharge_power_w * treatment_time_min * 60.0) / (vol * 1000.0)

        h2o2_mg_l = round(min(120.0, energy_density_kj_l * 2.8), 2)
        no3_mg_l = round(min(250.0, energy_density_kj_l * 6.5), 2)
        no2_mg_l = round(min(45.0, energy_density_kj_l * 1.1), 2)

        orp_mv = round(min(720.0, 260.0 + energy_density_kj_l * 24.0), 1)
        ph_drop = min(3.8, energy_density_kj_l * 0.14)
        ph_value = round(max(2.8, self.ambient_ph - ph_drop), 2)

        pathogen_log_reduction = round(min(6.0, max(0.0, (orp_mv - 320.0) / 65.0)), 2)
        safe_for_foliar_spray = 4.2 <= ph_value <= 7.2 and h2o2_mg_l <= 50.0

        if not safe_for_foliar_spray:
            status = "DILUTION_REQUIRED_HIGH_RONS"
        elif pathogen_log_reduction >= 3.0:
            status = "PAW_READY_SANITATION_GRADE"
        else:
            status = "PAW_MILD_FERTIGATION_GRADE"

        return PAWGenerationResult(
            discharge_power_w=round(discharge_power_w, 1),
            treatment_time_min=round(treatment_time_min, 1),
            water_volume_l=round(vol, 1),
            h2o2_mg_l=h2o2_mg_l,
            no3_mg_l=no3_mg_l,
            no2_mg_l=no2_mg_l,
            orp_mv=orp_mv,
            ph_value=ph_value,
            pathogen_log_reduction=pathogen_log_reduction,
            safe_for_foliar_spray=safe_for_foliar_spray,
            status=status,
        )
