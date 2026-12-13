"""
Unit tests for 3D LiDAR Canopy Voxel & LAI Engine.
"""

from backend.core.lidar_canopy_voxel import LiDARCanopyVoxelEngine


def test_lidar_canopy_optimal_lai():
    """1480 voxels/m2 yields LAI ~3.26 and optimal 3D canopy volume."""
    engine = LiDARCanopyVoxelEngine()
    res = engine.scan_canopy_voxels(occupied_voxels_m2=1480, canopy_height_cm=68.0)
    assert res.canopy_vigorous is True
    assert 2.2 <= res.leaf_area_index < 4.8
    assert res.status == "OPTIMAL_3D_CANOPY_LAI"


def test_lidar_canopy_sparse_vigor_alert():
    """Low voxel count (500/m2) flags sparse canopy vigor."""
    engine = LiDARCanopyVoxelEngine()
    res = engine.scan_canopy_voxels(occupied_voxels_m2=500, canopy_height_cm=28.0)
    assert res.canopy_vigorous is False
    assert res.status == "SPARSE_CANOPY_CHECK_VIGOR"
