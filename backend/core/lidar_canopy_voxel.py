"""
Solid-State 3D LiDAR Canopy Voxel & Leaf Area Index (LAI) Engine.

Models 905nm solid-state LiDAR point-cloud voxelization across crop rows
to quantify 3D canopy volume (m3/ha), Leaf Area Index (LAI), and
precision variable-rate foliar spray volume.
"""

from pydantic import BaseModel, Field


class LiDARCanopyResult(BaseModel):
    """Telemetry output for 3D LiDAR canopy voxel scanning."""

    occupied_voxels_m2: int = Field(..., description="Occupied 5cm canopy voxels per m2")
    canopy_height_cm: float = Field(..., description="Mean canopy height (cm)")
    leaf_area_index: float = Field(..., description="Estimated 3D Leaf Area Index (LAI)")
    canopy_volume_m3_ha: float = Field(..., description="3D vegetative biomass volume (m3/ha)")
    spray_volume_saved_pct: float = Field(..., description="Variable-rate spray reduction vs fixed (%)")
    canopy_vigorous: bool = Field(..., description="True when leaf_area_index >= 2.2")
    status: str = Field(..., description="LiDAR canopy telemetry verdict")


class LiDARCanopyVoxelEngine:
    """Computes 3D canopy volume, LAI, and variable-rate spray optimization."""

    def scan_canopy_voxels(
        self,
        occupied_voxels_m2: int = 1480,
        canopy_height_cm: float = 68.0,
    ) -> LiDARCanopyResult:
        """Converts 5cm LiDAR voxel density into LAI and canopy volume."""
        # 5cm voxel = 0.000125 m3 -> 1480 voxels/m2 ~ 0.185 m3/m2 = 1850 m3/ha
        canopy_volume_m3_ha = round(occupied_voxels_m2 * 1.25, 1)
        lai = round(min(6.5, occupied_voxels_m2 * 0.0022), 2)
        spray_saved_pct = round(max(12.0, min(55.0, 58.0 - lai * 6.5)), 1)
        canopy_vigorous = lai >= 2.2

        if not canopy_vigorous:
            status = "SPARSE_CANOPY_CHECK_VIGOR"
        elif lai >= 4.8:
            status = "DENSE_CANOPY_PRUNE_FOR_AIRFLOW"
        else:
            status = "OPTIMAL_3D_CANOPY_LAI"

        return LiDARCanopyResult(
            occupied_voxels_m2=occupied_voxels_m2,
            canopy_height_cm=round(canopy_height_cm, 1),
            leaf_area_index=lai,
            canopy_volume_m3_ha=canopy_volume_m3_ha,
            spray_volume_saved_pct=spray_saved_pct,
            canopy_vigorous=canopy_vigorous,
            status=status,
        )
