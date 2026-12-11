"""
Electrostatic Corona-Charged Fog Harvesting Mesh Engine.

Models 15-25 kV corona-induced droplet charging and Coulombic attraction onto
grounded stainless-steel harp meshes, boosting highland fog water capture
efficiency 3x-5x over passive Raschel nets.
"""

from pydantic import BaseModel, Field


class ElectrostaticFogResult(BaseModel):
    """Telemetry output for electrostatic fog harvesting array."""

    corona_voltage_kv: float = Field(..., description="Applied corona emitter voltage (kV)")
    fog_lwc_g_m3: float = Field(..., description="Fog liquid water content (g/m3)")
    wind_speed_m_s: float = Field(..., description="Ambient fog drift velocity (m/s)")
    collection_efficiency_pct: float = Field(..., description="Electrostatic droplet capture efficiency (%)")
    harvested_water_l_m2_day: float = Field(..., description="Daily water yield per m2 mesh (L/m2/d)")
    spark_safe: bool = Field(..., description="True when corona_voltage_kv <= 26.0 kV")
    status: str = Field(..., description="Fog harvester operational verdict")


class ElectrostaticFogMeshEngine:
    """Computes Coulombic droplet capture efficiency for charged fog harps."""

    def harvest_fog(
        self,
        corona_voltage_kv: float = 20.0,
        fog_lwc_g_m3: float = 0.45,
        wind_speed_m_s: float = 3.2,
    ) -> ElectrostaticFogResult:
        """Simulates electrostatic fog droplet capture."""
        spark_safe = corona_voltage_kv <= 26.0
        passive_eff = 14.0
        coulomb_boost = min(68.0, corona_voltage_kv * 2.95)
        efficiency = round(min(86.0, passive_eff + coulomb_boost), 1)

        # Flux = LWC (g/m3) * wind (m/s) * 86.4 (to L/m2/day) * eff
        yield_l_m2_day = round((fog_lwc_g_m3 * wind_speed_m_s * 86.4) * (efficiency / 100.0), 2)

        if not spark_safe:
            status = "CORONA_SPARKOVER_RISK_LOWER_KV"
        elif yield_l_m2_day >= 40.0:
            status = "ELECTROSTATIC_FOG_HARVEST_OPTIMAL"
        else:
            status = "LOW_FOG_DENSITY_TRICKLE"

        return ElectrostaticFogResult(
            corona_voltage_kv=round(corona_voltage_kv, 1),
            fog_lwc_g_m3=round(fog_lwc_g_m3, 2),
            wind_speed_m_s=round(wind_speed_m_s, 1),
            collection_efficiency_pct=efficiency,
            harvested_water_l_m2_day=yield_l_m2_day,
            spark_safe=spark_safe,
            status=status,
        )
