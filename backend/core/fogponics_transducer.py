"""
1.7 MHz Piezo-Ultrasonic Nutrient Fogponics Transducer Engine.

Models ultrasonic capillary-wave atomization of hydroponic nutrient solution
into ultra-fine 3-8 um dry-fog aerosol droplets for suspended root-hair
chambers, reducing water consumption by 95% vs soil irrigation.
"""

from pydantic import BaseModel, Field


class FogponicsTransducerResult(BaseModel):
    """Telemetry output for 1.7 MHz ultrasonic fogponics atomizer."""

    transducer_freq_mhz: float = Field(..., description="Piezo ultrasonic frequency (MHz)")
    droplet_diameter_um: float = Field(..., description="Mean aerosol droplet diameter (um)")
    fog_density_g_m3: float = Field(..., description="Root-chamber suspended fog density (g/m3)")
    solution_temp_c: float = Field(..., description="Atomizer sump temperature (C)")
    dry_fog_optimal: bool = Field(..., description="True when droplet_diameter_um <= 8.0 and solution_temp_c <= 26.0")
    status: str = Field(..., description="Fogponics transducer verdict")


class FogponicsTransducerEngine:
    """Computes ultrasonic droplet diameter, fog density, and thermal safety."""

    def atomize_nutrient(
        self,
        transducer_freq_mhz: float = 1.7,
        power_watts: float = 48.0,
        solution_temp_c: float = 21.5,
    ) -> FogponicsTransducerResult:
        """Simulates 1.7 MHz ultrasonic capillary-wave nutrient atomization."""
        # Higher frequency produces finer droplets (~4.2 um at 1.7 MHz)
        droplet_um = round(max(2.5, min(18.0, 7.1 / max(0.5, transducer_freq_mhz))), 2)
        fog_density = round(min(28.0, power_watts * 0.42), 1)
        dry_fog_optimal = droplet_um <= 8.0 and solution_temp_c <= 26.0

        if solution_temp_c > 26.0:
            status = "SUMP_OVERHEAT_CHILL_TRANSDUCER"
        elif droplet_um > 8.0:
            status = "COARSE_DROPLET_INCREASE_FREQ"
        else:
            status = "DRY_FOG_5UM_OPTIMAL"

        return FogponicsTransducerResult(
            transducer_freq_mhz=round(transducer_freq_mhz, 2),
            droplet_diameter_um=droplet_um,
            fog_density_g_m3=fog_density,
            solution_temp_c=round(solution_temp_c, 1),
            dry_fog_optimal=dry_fog_optimal,
            status=status,
        )
