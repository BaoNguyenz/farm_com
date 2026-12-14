"""
Electrical Resistivity Tomography (ERT) 3D Root-Zone Salinity & Moisture Engine.

Models Wenner-Schlumberger 3D apparent electrical resistivity (Ohm·m) across
rooting horizons to map salt-plume accumulation and preferential drainage paths.
"""

from pydantic import BaseModel, Field


class ERTTomographyResult(BaseModel):
    """Telemetry output for 3D ERT root-zone resistivity tomography."""

    apparent_resistivity_ohm_m: float = Field(..., description="Mean root-zone resistivity (Ohm·m)")
    bulk_ec_ds_m: float = Field(..., description="Inverted bulk electrical conductivity (dS/m)")
    salinity_plume_detected: bool = Field(..., description="True when bulk_ec_ds_m >= 2.2 dS/m")
    preferential_flow_leak: bool = Field(..., description="True when resistivity > 120.0 Ohm·m")
    status: str = Field(..., description="ERT tomography verdict")


class ERTRootTomographyEngine:
    """Inverts 3D ERT resistivity into root-zone salinity and moisture plumes."""

    def invert_tomogram(
        self,
        apparent_resistivity_ohm_m: float = 42.0,
        soil_temp_c: float = 22.0,
    ) -> ERTTomographyResult:
        """Converts apparent resistivity (Ohm·m) to temperature-compensated bulk EC."""
        # Bulk EC (dS/m) = 10 / resistivity (Ohm·m), temperature-corrected to 25C
        temp_corr = 1.0 + 0.019 * (25.0 - soil_temp_c)
        bulk_ec = round((10.0 / max(1.0, apparent_resistivity_ohm_m)) * temp_corr * 5.0, 2)
        salinity_plume = bulk_ec >= 2.2
        pref_leak = apparent_resistivity_ohm_m > 120.0

        if salinity_plume:
            status = "ERT_SALINITY_PLUME_DETECTED"
        elif pref_leak:
            status = "DRY_PREFERENTIAL_BYPASS_ZONE"
        else:
            status = "ERT_ROOT_ZONE_UNIFORM_HEALTHY"

        return ERTTomographyResult(
            apparent_resistivity_ohm_m=round(apparent_resistivity_ohm_m, 1),
            bulk_ec_ds_m=bulk_ec,
            salinity_plume_detected=salinity_plume,
            preferential_flow_leak=pref_leak,
            status=status,
        )
