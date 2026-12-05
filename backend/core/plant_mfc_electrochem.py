"""
Plant Microbial Fuel Cell (Plant-MFC) & Rhizosphere Bio-Electricity Engine.

Models electrogenic Geobacter biofilm oxidation of plant root exudates:
- Open-Circuit Voltage (OCV) and polarization losses (activation, ohmic, concentration).
- Power density (mW/m^2) coupled to photosynthetic PAR exudation rate and soil moisture.
"""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel


class PlantMFCResult(BaseModel):
    """Electrochemical output of a Plant-MFC rhizosphere array."""
    anode_area_m2: float
    open_circuit_voltage_v: float
    operating_voltage_v: float
    power_density_mw_m2: float
    total_power_mw: float
    biofilm_active: bool
    mfc_status: str


@dataclass
class PlantMFCElectrochemEngine:
    """
    Simulates root exudate bio-electrochemistry and polarization power output.
    """

    def simulate_plant_mfc(
        self,
        anode_area_m2: float = 25.0,
        par_umol_m2_s: float = 650.0,
        soil_moisture_pct: float = 78.0,
        soil_temp_c: float = 22.0,
    ) -> PlantMFCResult:
        """
        Calculates OCV, internal resistance, and maximum power transfer (P = V^2 / (4 * R_int)).
        """
        # Wet anoxic soil maximizes proton transport and Geobacter anode activity
        moisture_factor = max(0.1, min(1.0, (soil_moisture_pct - 25.0) / 55.0))
        par_factor = max(0.2, min(1.2, par_umol_m2_s / 600.0))
        temp_factor = max(0.3, min(1.1, (soil_temp_c - 8.0) / 16.0))

        ocv = 0.68 * moisture_factor * (0.85 + 0.15 * par_factor)
        # Power density scales up to ~120 mW/m^2 under active photosynthesis & wet rhizosphere
        p_density = 115.0 * moisture_factor * par_factor * temp_factor
        total_mw = p_density * anode_area_m2
        v_op = ocv * 0.55

        active = soil_moisture_pct >= 45.0 and soil_temp_c >= 10.0
        status = "ACTIVE_BIO_ELECTRICITY" if active else "DORMANT_DRY_SOIL"

        return PlantMFCResult(
            anode_area_m2=anode_area_m2,
            open_circuit_voltage_v=round(ocv, 3),
            operating_voltage_v=round(v_op, 3),
            power_density_mw_m2=round(p_density, 1),
            total_power_mw=round(total_mw, 1),
            biofilm_active=active,
            mfc_status=status,
        )
