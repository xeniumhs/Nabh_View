from functools import lru_cache

import geopandas as gpd
import numpy as np
import streamlit as st

from .config import BOUNDARY_ROOT


@st.cache_resource(show_spinner=False)
def load_boundaries():
    national = gpd.read_file(
        BOUNDARY_ROOT / "national" / "hermes_NPL_new_wgs_0.shp"
    ).to_crs("EPSG:4326")
    provinces = gpd.read_file(
        BOUNDARY_ROOT / "provincial" / "hermes_NPL_new_wgs_1.shp"
    ).to_crs("EPSG:4326")
    districts = gpd.read_file(
        BOUNDARY_ROOT / "district" / "hermes_NPL_new_wgs_2.shp"
    ).to_crs("EPSG:4326")
    local = gpd.read_file(
        BOUNDARY_ROOT / "local" / "hermes_NPL_new_wgs_3.shp"
    ).to_crs("EPSG:4326")
    return national, provinces, districts, local


@lru_cache(maxsize=4)
def nepal_grid_mask(latitude: tuple, longitude: tuple) -> np.ndarray:
    national, _, _, _ = load_boundaries()
    lon_grid, lat_grid = np.meshgrid(np.asarray(longitude), np.asarray(latitude))
    points = gpd.GeoSeries(
        gpd.points_from_xy(lon_grid.ravel(), lat_grid.ravel()),
        crs="EPSG:4326",
    )
    mask = np.asarray(
        points.covered_by(national.geometry.union_all())
    ).reshape(lat_grid.shape)
    return mask
