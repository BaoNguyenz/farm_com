"""
Cold Atmospheric Plasma (CAP) Seed Priming & Germination Engine.

Models non-thermal plasma etching of seed coat, water contact-angle reduction
(hydrophilicity), germination percentage boost, and seed-borne fungal
decontamination without thermal embryo damage.
"""

from pydantic import BaseModel, Field


class SeedPrimingResult(BaseModel):
    """Result of Cold Atmospheric Plasma (CAP) seed treatment."""

    crop_species: str = Field(..., description="Seed species")
    exposure_seconds: float = Field(..., description="CAP exposure duration (s)")
    gas_temperature_c: float = Field(..., description="Plasma gas temperature (C)")
    water_contact_angle_deg: float = Field(..., description="Post-treatment seed coat contact angle")
    germination_rate_pct: float = Field(..., description="Projected germination percentage (%)")
    germination_boost_pct: float = Field(..., description="Delta over untreated control (%)")
    seed_fungal_reduction_pct: float = Field(..., description="Surface spore inactivation (%)")
    embryo_thermal_safe: bool = Field(..., description="True if gas temperature <= 40 C")
    status: str = Field(..., description="Priming quality verdict")


class PlasmaSeedPrimerEngine:
    """Evaluates CAP seed surface modification and vigor enhancement."""

    def __init__(self, baseline_germination_pct: float = 78.0) -> None:
        self.baseline_germination_pct = baseline_germination_pct

    def prime_seeds(
        self,
        crop_species: str = "Fragaria_ananassa",
        exposure_seconds: float = 45.0,
        gas_temperature_c: float = 31.5,
    ) -> SeedPrimingResult:
        """Simulates non-thermal plasma seed priming."""
        embryo_thermal_safe = gas_temperature_c <= 40.0

        # Optimal window ~30-60s reduces contact angle from ~95 deg down to ~35 deg
        contact_angle = round(max(28.0, 95.0 - exposure_seconds * 1.25), 1)
        seed_fungal_reduction = round(min(99.5, exposure_seconds * 1.85), 1)

        if not embryo_thermal_safe:
            germination_rate = round(max(10.0, self.baseline_germination_pct - (gas_temperature_c - 40.0) * 3.5), 1)
            status = "THERMAL_EMBRYO_DAMAGE_ABORT"
        elif exposure_seconds > 120.0:
            # Over-etching degrades seed coat integrity
            germination_rate = round(max(45.0, self.baseline_germination_pct - (exposure_seconds - 120.0) * 0.4), 1)
            status = "OVER_ETCHED_REDUCE_EXPOSURE"
        else:
            boost = min(18.5, exposure_seconds * 0.36)
            germination_rate = round(min(98.5, self.baseline_germination_pct + boost), 1)
            status = "OPTIMAL_CAP_PRIMING"

        germination_boost = round(germination_rate - self.baseline_germination_pct, 1)

        return SeedPrimingResult(
            crop_species=crop_species,
            exposure_seconds=round(exposure_seconds, 1),
            gas_temperature_c=round(gas_temperature_c, 1),
            water_contact_angle_deg=contact_angle,
            germination_rate_pct=germination_rate,
            germination_boost_pct=germination_boost,
            seed_fungal_reduction_pct=seed_fungal_reduction,
            embryo_thermal_safe=embryo_thermal_safe,
            status=status,
        )
