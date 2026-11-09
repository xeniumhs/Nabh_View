
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import geopandas as gpd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "era5_test.nc"

BOUNDARY_PATH = BASE_DIR / "data" / "boundaries" / "nepal"

OUTPUT_FILE = BASE_DIR / "era5_temperature_map.png"


# ==========================================
# 2. LOAD ERA5 DATA
# ==========================================

ds = xr.open_dataset(DATA_FILE)

try:
    temperature = ds["t"].isel(
        valid_time=0,
        pressure_level=0
    ).squeeze()

    # Kelvin to Celsius
    temperature_c = temperature - 273.15

    lat = temperature.latitude.values
    lon = temperature.longitude.values
    values = temperature_c.values

    print("Temperature range:")
    print(f"Minimum: {np.nanmin(values):.2f} °C")
    print(f"Maximum: {np.nanmax(values):.2f} °C")
    print(f"Mean: {np.nanmean(values):.2f} °C")


    # ==========================================
    # 3. LOAD NEPAL BOUNDARIES
    # ==========================================

    national = gpd.read_file(
        BOUNDARY_PATH / "national" / "hermes_NPL_new_wgs_0.shp"
    ).to_crs("EPSG:4326")

    provinces = gpd.read_file(
        BOUNDARY_PATH / "provincial" / "hermes_NPL_new_wgs_1.shp"
    ).to_crs("EPSG:4326")

    districts = gpd.read_file(
        BOUNDARY_PATH / "district" / "hermes_NPL_new_wgs_2.shp"
    ).to_crs("EPSG:4326")

    local_units = gpd.read_file(
        BOUNDARY_PATH / "local" / "hermes_NPL_new_wgs_3.shp"
    ).to_crs("EPSG:4326")

    print("\nBoundary data loaded:")
    print(f"National features: {len(national)}")
    print(f"Provinces: {len(provinces)}")
    print(f"Districts: {len(districts)}")
    print(f"Local polygons: {len(local_units)}")


    # ==========================================
    # 4. CREATE GEOGRAPHICAL MAP
    # ==========================================

    projection = ccrs.PlateCarree()

    fig = plt.figure(figsize=(14, 10))

    ax = plt.axes(projection=projection)

    # Regional study area
    ax.set_extent(
        [78, 95, 20, 33],
        crs=projection
    )

    # ERA5 temperature layer
    mesh = ax.pcolormesh(
        lon,
        lat,
        values,
        transform=projection,
        cmap="coolwarm",
        shading="auto",
        zorder=1
    )

    # Color scale
    cbar = plt.colorbar(
        mesh,
        ax=ax,
        shrink=0.75,
        pad=0.03
    )

    cbar.set_label("Temperature (°C)")


    # ==========================================
    # 5. ADD ADMINISTRATIVE BOUNDARIES
    # ==========================================

    # District boundaries
    ax.add_geometries(
        list(districts.geometry),
        crs=projection,
        facecolor="none",
        edgecolor="#777777",
        linewidth=0.35,
        zorder=4
    )

    # Provincial boundaries
    ax.add_geometries(
        list(provinces.geometry),
        crs=projection,
        facecolor="none",
        edgecolor="black",
        linewidth=1.0,
        zorder=5
    )

    # National boundary
    ax.add_geometries(
        list(national.geometry),
        crs=projection,
        facecolor="none",
        edgecolor="black",
        linewidth=1.8,
        zorder=6
    )


    # ==========================================
    # 6. LATITUDE / LONGITUDE GRID
    # ==========================================

    gridlines = ax.gridlines(
        crs=projection,
        draw_labels=True,
        linewidth=0.5,
        color="gray",
        alpha=0.5,
        linestyle=":"
    )

    gridlines.top_labels = False
    gridlines.right_labels = False


    # ==========================================
    # 7. TITLE AND SOURCE
    # ==========================================

    timestamp = str(ds.valid_time.values[0])

    ax.set_title(
        "NABH VIEW | ERA5 Atmospheric Temperature",
        fontsize=16,
        fontweight="bold",
        pad=20
    )

    plt.figtext(
        0.5,
        0.035,
        f"850 hPa | {timestamp} | Source: Copernicus ERA5",
        ha="center",
        fontsize=9
    )

    plt.tight_layout()

    plt.savefig(
        OUTPUT_FILE,
        dpi=300,
        bbox_inches="tight"
    )

    print(f"\nMap saved to: {OUTPUT_FILE}")

    plt.show()

finally:
    ds.close()
