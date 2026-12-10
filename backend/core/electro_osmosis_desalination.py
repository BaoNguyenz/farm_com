"""
Soil Electro-Osmotic Desalination & Electrokinetic Salt Migration Engine.

Models low-voltage DC electric field (1.0 - 2.0 V/cm) across saline-sodic
root zones to drive Na+ and Cl- migration toward cathode drains without
excessive freshwater leaching.
"""

from pydantic import BaseModel, Field


class ElectroOsmosisResult(BaseModel):
    """Telemetry output for electro-osmotic soil desalination."""

    voltage_gradient_v_cm: float = Field(..., description="Applied DC electric field gradient (V/cm)")
    initial_ec_ds_m: float = Field(..., description="Initial soil electrical conductivity (dS/m)")
    post_treatment_ec_ds_m: float = Field(..., description="Post-treatment root-zone EC (dS/m)")
    electro_osmotic_flux_l_m2_h: float = Field(..., description="Cathode pore-water flux (L/m2/h)")
    freshwater_saved_pct: float = Field(..., description="Leaching freshwater saved vs flood flush (%)")
    desalination_safe: bool = Field(..., description="True when post_treatment_ec_ds_m <= 2.2 dS/m and V/cm <= 2.2")
    status: str = Field(..., description="Electro-osmosis desalination verdict")


class ElectroOsmosisDesalinationEngine:
    """Computes DC electrokinetic salt removal and freshwater savings."""

    def desalinate_root_zone(
        self,
        voltage_gradient_v_cm: float = 1.4,
        initial_ec_ds_m: float = 4.8,
        treatment_hours: float = 8.0,
    ) -> ElectroOsmosisResult:
        """Simulates electro-osmotic Na+/Cl- migration out of the rhizosphere."""
        flux_l_m2_h = round(voltage_gradient_v_cm * 1.85, 2)
        ec_drop = min(initial_ec_ds_m - 0.8, (voltage_gradient_v_cm * treatment_hours) * 0.28)
        post_ec = round(max(0.8, initial_ec_ds_m - ec_drop), 2)
        freshwater_saved = round(min(78.0, 42.0 + voltage_gradient_v_cm * 18.0), 1)

        desalination_safe = post_ec <= 2.2 and voltage_gradient_v_cm <= 2.2
        if voltage_gradient_v_cm > 2.2:
            status = "ELECTROLYSIS_PH_EXTREME_LOWER_VOLTAGE"
        elif desalination_safe:
            status = "ELECTRO_OSMOSIS_DESALINATED_SAFE"
        else:
            status = "RESIDUAL_SALINITY_EXTEND_CYCLE"

        return ElectroOsmosisResult(
            voltage_gradient_v_cm=round(voltage_gradient_v_cm, 2),
            initial_ec_ds_m=round(initial_ec_ds_m, 2),
            post_treatment_ec_ds_m=post_ec,
            electro_osmotic_flux_l_m2_h=flux_l_m2_h,
            freshwater_saved_pct=freshwater_saved,
            desalination_safe=desalination_safe,
            status=status,
        )
