"""
API v1 Router Definition
"""
from fastapi import APIRouter

from backend.api.v1.endpoints.acoustic_sensing import (
    router as acoustic_sensing_router,
)
from backend.api.v1.endpoints.aeroponics import router as aeroponics_router
from backend.api.v1.endpoints.agrivoltaics import router as agrivoltaics_router
from backend.api.v1.endpoints.aquaponics import router as aquaponics_router
from backend.api.v1.endpoints.atmospheric_water import (
    router as atmospheric_water_router,
)
from backend.api.v1.endpoints.audit import router as audit_router
from backend.api.v1.endpoints.basalt_erw import router as basalt_erw_router
from backend.api.v1.endpoints.bio_hydrogen_ferm import (
    router as bio_hydrogen_ferm_router,
)
from backend.api.v1.endpoints.biocontrol import router as biocontrol_router
from backend.api.v1.endpoints.biogas_cogen import router as biogas_cogen_router
from backend.api.v1.endpoints.biomulch_audit import router as biomulch_audit_router
from backend.api.v1.endpoints.biophoton_pam import router as biophoton_pam_router
from backend.api.v1.endpoints.canopy_dendrometer import (
    router as canopy_dendrometer_router,
)
from backend.api.v1.endpoints.capillary_irrigation import (
    router as capillary_irrigation_router,
)
from backend.api.v1.endpoints.carbon import router as carbon_router
from backend.api.v1.endpoints.carbon_mrv import router as carbon_mrv_router
from backend.api.v1.endpoints.cold_chain import router as cold_chain_router
from backend.api.v1.endpoints.constructed_wetland import (
    router as constructed_wetland_router,
)
from backend.api.v1.endpoints.council import router as council_router
from backend.api.v1.endpoints.cryo_vault import router as cryo_vault_router
from backend.api.v1.endpoints.denitrifying_barrier import (
    router as denitrifying_barrier_router,
)
from backend.api.v1.endpoints.desiccant_humidity import (
    router as desiccant_humidity_router,
)
from backend.api.v1.endpoints.drone import router as drone_router
from backend.api.v1.endpoints.drone_swarm import router as drone_swarm_router
from backend.api.v1.endpoints.electro_desalination import (
    router as electro_desalination_router,
)
from backend.api.v1.endpoints.electrostatic_fog import (
    router as electrostatic_fog_router,
)
from backend.api.v1.endpoints.enose_ripening import router as enose_ripening_router
from backend.api.v1.endpoints.epidemiology import router as epidemiology_router
from backend.api.v1.endpoints.eudr_passport import router as eudr_passport_router
from backend.api.v1.endpoints.farm import router as farm_router
from backend.api.v1.endpoints.fertigation import router as fertigation_router
from backend.api.v1.endpoints.fogponics_mist import router as fogponics_mist_router
from backend.api.v1.endpoints.geothermal import router as geothermal_router
from backend.api.v1.endpoints.green_hydrogen import router as green_hydrogen_router
from backend.api.v1.endpoints.greenhouse import router as greenhouse_router
from backend.api.v1.endpoints.harvest_robot import router as harvest_robot_router
from backend.api.v1.endpoints.hydrocooling_vrp import router as hydrocooling_vrp_router
from backend.api.v1.endpoints.hyperspectral import router as hyperspectral_router
from backend.api.v1.endpoints.inpipe_hydro import router as inpipe_hydro_router
from backend.api.v1.endpoints.iot import router as iot_router
from backend.api.v1.endpoints.laser_terahertz import router as laser_terahertz_router
from backend.api.v1.endpoints.mhd_irrigation import router as mhd_irrigation_router
from backend.api.v1.endpoints.microalgae_pbr import router as microalgae_pbr_router
from backend.api.v1.endpoints.microgrid import router as microgrid_router
from backend.api.v1.endpoints.microwave_soil import router as microwave_soil_router
from backend.api.v1.endpoints.mycelium_network import (
    router as mycelium_network_router,
)
from backend.api.v1.endpoints.nanobubble_oxy import router as nanobubble_oxy_router
from backend.api.v1.endpoints.nmr_ert_soil import router as nmr_ert_soil_router
from backend.api.v1.endpoints.ozone_sanitation import router as ozone_sanitation_router
from backend.api.v1.endpoints.pcm_thermal import router as pcm_thermal_router
from backend.api.v1.endpoints.pest_traps import router as pest_traps_router
from backend.api.v1.endpoints.phage_biocontrol import router as phage_biocontrol_router
from backend.api.v1.endpoints.piezo_weather import router as piezo_weather_router
from backend.api.v1.endpoints.plant_mfc import router as plant_mfc_router
from backend.api.v1.endpoints.plasma_agri import router as plasma_agri_router
from backend.api.v1.endpoints.pollination import router as pollination_router
from backend.api.v1.endpoints.postharvest import router as postharvest_router
from backend.api.v1.endpoints.pyrolysis_biochar import (
    router as pyrolysis_biochar_router,
)
from backend.api.v1.endpoints.quantum_photonics import (
    router as quantum_photonics_router,
)
from backend.api.v1.endpoints.radiative_cooling import (
    router as radiative_cooling_router,
)
from backend.api.v1.endpoints.rovers import router as rovers_router
from backend.api.v1.endpoints.sap_flow import router as sap_flow_router
from backend.api.v1.endpoints.scenarios import router as scenarios_router
from backend.api.v1.endpoints.simulation import router as simulation_router
from backend.api.v1.endpoints.smart_glazing import router as smart_glazing_router
from backend.api.v1.endpoints.soil_microbiome import router as soil_microbiome_router
from backend.api.v1.endpoints.solar_dryer import router as solar_dryer_router
from backend.api.v1.endpoints.struvite_recovery import (
    router as struvite_recovery_router,
)
from backend.api.v1.endpoints.subsurface_fertigation import (
    router as subsurface_fertigation_router,
)
from backend.api.v1.endpoints.supercritical_extraction import (
    router as supercritical_extraction_router,
)
from backend.api.v1.endpoints.teng_mesh import router as teng_mesh_router
from backend.api.v1.endpoints.tissue_culture import router as tissue_culture_router
from backend.api.v1.endpoints.traceability import router as traceability_router
from backend.api.v1.endpoints.ultrasonic_manifold import (
    router as ultrasonic_manifold_router,
)
from backend.api.v1.endpoints.vermicompost import router as vermicompost_router
from backend.api.v1.endpoints.water_resilience import router as water_resilience_router
from backend.api.v1.endpoints.wireless_dock import router as wireless_dock_router
from backend.api.v1.endpoints.yield_forecast import router as yield_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(farm_router)
api_v1_router.include_router(simulation_router)
api_v1_router.include_router(council_router)
api_v1_router.include_router(audit_router)
api_v1_router.include_router(scenarios_router)
api_v1_router.include_router(iot_router)
api_v1_router.include_router(fertigation_router)
api_v1_router.include_router(carbon_router)
api_v1_router.include_router(epidemiology_router)
api_v1_router.include_router(microgrid_router)
api_v1_router.include_router(drone_router)
api_v1_router.include_router(yield_router)
api_v1_router.include_router(traceability_router)
api_v1_router.include_router(soil_microbiome_router)
api_v1_router.include_router(cold_chain_router)
api_v1_router.include_router(rovers_router)
api_v1_router.include_router(greenhouse_router)
api_v1_router.include_router(pollination_router)
api_v1_router.include_router(water_resilience_router)
api_v1_router.include_router(biocontrol_router)
api_v1_router.include_router(aquaponics_router)
api_v1_router.include_router(agrivoltaics_router)
api_v1_router.include_router(subsurface_fertigation_router)
api_v1_router.include_router(biogas_cogen_router)
api_v1_router.include_router(postharvest_router)
api_v1_router.include_router(drone_swarm_router)
api_v1_router.include_router(carbon_mrv_router)
api_v1_router.include_router(solar_dryer_router)
api_v1_router.include_router(pest_traps_router)
api_v1_router.include_router(aeroponics_router)
api_v1_router.include_router(ozone_sanitation_router)
api_v1_router.include_router(hyperspectral_router)
api_v1_router.include_router(hydrocooling_vrp_router)
api_v1_router.include_router(geothermal_router)
api_v1_router.include_router(green_hydrogen_router)
api_v1_router.include_router(tissue_culture_router)
api_v1_router.include_router(atmospheric_water_router)
api_v1_router.include_router(enose_ripening_router)
api_v1_router.include_router(constructed_wetland_router)
api_v1_router.include_router(plant_mfc_router)
api_v1_router.include_router(microalgae_pbr_router)
api_v1_router.include_router(supercritical_extraction_router)
api_v1_router.include_router(pyrolysis_biochar_router)
api_v1_router.include_router(harvest_robot_router)
api_v1_router.include_router(smart_glazing_router)
api_v1_router.include_router(vermicompost_router)
api_v1_router.include_router(wireless_dock_router)
api_v1_router.include_router(sap_flow_router)
api_v1_router.include_router(acoustic_sensing_router)
api_v1_router.include_router(eudr_passport_router)
api_v1_router.include_router(plasma_agri_router)
api_v1_router.include_router(mhd_irrigation_router)
api_v1_router.include_router(laser_terahertz_router)
api_v1_router.include_router(nanobubble_oxy_router)
api_v1_router.include_router(teng_mesh_router)
api_v1_router.include_router(cryo_vault_router)
api_v1_router.include_router(microwave_soil_router)
api_v1_router.include_router(quantum_photonics_router)
api_v1_router.include_router(mycelium_network_router)
api_v1_router.include_router(electro_desalination_router)
api_v1_router.include_router(piezo_weather_router)
api_v1_router.include_router(radiative_cooling_router)
api_v1_router.include_router(biophoton_pam_router)
api_v1_router.include_router(electrostatic_fog_router)
api_v1_router.include_router(phage_biocontrol_router)
api_v1_router.include_router(struvite_recovery_router)
api_v1_router.include_router(pcm_thermal_router)
api_v1_router.include_router(inpipe_hydro_router)
api_v1_router.include_router(bio_hydrogen_ferm_router)
api_v1_router.include_router(canopy_dendrometer_router)
api_v1_router.include_router(capillary_irrigation_router)
api_v1_router.include_router(biomulch_audit_router)
api_v1_router.include_router(ultrasonic_manifold_router)
api_v1_router.include_router(denitrifying_barrier_router)
api_v1_router.include_router(desiccant_humidity_router)
api_v1_router.include_router(nmr_ert_soil_router)
api_v1_router.include_router(fogponics_mist_router)
api_v1_router.include_router(basalt_erw_router)

__all__ = ["api_v1_router"]



