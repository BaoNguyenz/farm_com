"""
REST API Endpoints for 3D LiDAR Canopy Voxel & LVDT Stem Dendrometer.
"""

from typing import Any

from fastapi import APIRouter

from backend.agents.market import MarketAgent
from backend.core.lidar_canopy_voxel import LiDARCanopyResult, LiDARCanopyVoxelEngine
from backend.core.stem_dendrometer_lvdt import (
    StemDendrometerLVDTEnigne,
    StemDendrometerResult,
)

router = APIRouter(prefix="/canopy-dendrometer", tags=["3D LiDAR Canopy & LVDT Dendrometer"])

_lidar_engine = LiDARCanopyVoxelEngine()
_dendro_engine = StemDendrometerLVDTEnigne()
_market = MarketAgent()


@router.get("/telemetry")
def get_canopy_dendrometer_telemetry() -> dict[str, Any]:
    """Retrieves live 3D LiDAR LAI, LVDT stem shrinkage MDS, and spray-savings ROI."""
    lidar = _lidar_engine.scan_canopy_voxels()
    dendro = _dendro_engine.analyze_stem_shrinkage()
    economics = _market.evaluate_canopy_dendrometer_roi(
        spray_volume_saved_pct=lidar.spray_volume_saved_pct,
        water_deficit_stress=dendro.water_deficit_stress,
    )
    return {
        "system_status": "CANOPY_DENDROMETER_OPTIMAL",
        "lidar_canopy": lidar.model_dump(),
        "stem_dendrometer": dendro.model_dump(),
        "economics": economics,
    }


@router.post("/scan-voxels", response_model=LiDARCanopyResult)
def scan_voxels(
    occupied_voxels_m2: int = 1480,
    canopy_height_cm: float = 68.0,
) -> LiDARCanopyResult:
    """Computes 3D canopy volume, LAI, and variable-rate spray savings."""
    return _lidar_engine.scan_canopy_voxels(
        occupied_voxels_m2=occupied_voxels_m2,
        canopy_height_cm=canopy_height_cm,
    )


@router.post("/analyze-stem", response_model=StemDendrometerResult)
def analyze_stem(
    dawn_max_diameter_um: float = 12_480.0,
    afternoon_min_diameter_um: float = 12_395.0,
    prev_dawn_diameter_um: float = 12_435.0,
) -> StemDendrometerResult:
    """Evaluates diurnal stem shrinkage (MDS) and net 24h growth."""
    return _dendro_engine.analyze_stem_shrinkage(
        dawn_max_diameter_um=dawn_max_diameter_um,
        afternoon_min_diameter_um=afternoon_min_diameter_um,
        prev_dawn_diameter_um=prev_dawn_diameter_um,
    )
