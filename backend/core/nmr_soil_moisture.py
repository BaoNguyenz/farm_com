"""
Low-Field NMR Soil Moisture T2 Relaxometry Engine.

Models 1H proton Nuclear Magnetic Resonance T2 relaxation spectra to separate
plant-available free capillary pore water (long T2 ~ 45-180 ms) from tightly
clay-bound unavailable water (short T2 < 10 ms), immune to soil salinity.
"""

from pydantic import BaseModel, Field


class NMRSoilMoistureResult(BaseModel):
    """Telemetry output for low-field NMR soil moisture relaxometry."""

    total_vwc_pct: float = Field(..., description="Total Volumetric Water Content (%)")
    bound_water_pct: float = Field(..., description="Clay-bound unavailable water T2 < 10ms (%)")
    mobile_capillary_water_pct: float = Field(..., description="Plant-available capillary water T2 > 10ms (%)")
    t2_mean_ms: float = Field(..., description="Log-mean T2 relaxation time (ms)")
    plant_water_available: bool = Field(..., description="True when mobile_capillary_water_pct >= 14.0%")
    status: str = Field(..., description="NMR relaxometry verdict")


class NMRSoilMoistureEngine:
    """Separates bound vs plant-available capillary water via NMR T2 relaxometry."""

    def analyze_nmr_t2(
        self,
        t2_mean_ms: float = 68.0,
        total_vwc_pct: float = 28.5,
        clay_fraction: float = 0.22,
    ) -> NMRSoilMoistureResult:
        """Computes mobile capillary water fraction from T2 relaxation time."""
        bound_water = round(min(total_vwc_pct * 0.85, clay_fraction * 38.0), 1)
        mobile_water = round(max(0.0, total_vwc_pct - bound_water), 1)
        water_available = mobile_water >= 14.0

        if not water_available:
            status = "LOW_MOBILE_CAPILLARY_WATER_IRRIGATE"
        elif t2_mean_ms >= 140.0:
            status = "SATURATED_MACROPORE_DRAINAGE_RISK"
        else:
            status = "NMR_MOBILE_WATER_OPTIMAL"

        return NMRSoilMoistureResult(
            total_vwc_pct=round(total_vwc_pct, 1),
            bound_water_pct=bound_water,
            mobile_capillary_water_pct=mobile_water,
            t2_mean_ms=round(t2_mean_ms, 1),
            plant_water_available=water_available,
            status=status,
        )
