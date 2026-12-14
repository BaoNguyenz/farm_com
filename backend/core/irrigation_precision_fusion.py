"""
NMR + ERT Precision Irrigation & Leaching Fraction Fusion Engine.

Fuses low-field NMR mobile capillary water with 3D ERT bulk EC to prescribe
exact irrigation depth (mm) and salt-leaching fraction without over-watering.
"""

from pydantic import BaseModel, Field


class PrecisionFusionResult(BaseModel):
    """Telemetry output for fused NMR+ERT irrigation prescription."""

    mobile_capillary_water_pct: float = Field(..., description="NMR plant-available water (%)")
    bulk_ec_ds_m: float = Field(..., description="ERT root-zone bulk EC (dS/m)")
    leaching_fraction_pct: float = Field(..., description="Prescribed salt-leaching fraction (%)")
    recommended_irrigation_mm: float = Field(..., description="Precision irrigation depth (mm)")
    water_saved_vs_timer_pct: float = Field(..., description="Water saved vs fixed-timer schedule (%)")
    prescription_safe: bool = Field(..., description="True when bulk_ec_ds_m < 2.2 and mobile >= 14%")
    status: str = Field(..., description="NMR+ERT fusion verdict")


class IrrigationPrecisionFusionEngine:
    """Fuses NMR relaxometry and ERT tomography into variable-rate irrigation."""

    def fuse_nmr_ert(
        self,
        mobile_capillary_water_pct: float = 20.1,
        bulk_ec_ds_m: float = 1.26,
        target_mobile_pct: float = 22.0,
    ) -> PrecisionFusionResult:
        """Computes precision irrigation depth and leaching fraction."""
        leaching_pct = round(max(5.0, min(28.0, bulk_ec_ds_m * 7.5)), 1)
        deficit_mm = max(0.0, (target_mobile_pct - mobile_capillary_water_pct) * 2.1)
        recommended_mm = round(deficit_mm * (1.0 + leaching_pct / 100.0), 2)
        water_saved = round(max(15.0, 48.0 - recommended_mm * 2.5), 1)
        prescription_safe = bulk_ec_ds_m < 2.2 and mobile_capillary_water_pct >= 14.0

        if bulk_ec_ds_m >= 2.2:
            status = "LEACHING_FLUSH_REQUIRED_HIGH_ERT_EC"
        elif mobile_capillary_water_pct < 14.0:
            status = "PRECISION_IRRIGATION_TRIGGERED_NMR"
        else:
            status = "NMR_ERT_FUSION_OPTIMAL_MOISTURE"

        return PrecisionFusionResult(
            mobile_capillary_water_pct=round(mobile_capillary_water_pct, 1),
            bulk_ec_ds_m=round(bulk_ec_ds_m, 2),
            leaching_fraction_pct=leaching_pct,
            recommended_irrigation_mm=recommended_mm,
            water_saved_vs_timer_pct=water_saved,
            prescription_safe=prescription_safe,
            status=status,
        )
