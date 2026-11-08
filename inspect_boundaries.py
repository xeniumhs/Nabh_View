
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import geopandas as gpd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

# ==========================================
# 1. LOAD ERA5 DATA
# ==========================================

ds = xr.open_dataset(BASE_DIR / "era5_test.nc")

temperature = ds["t"].isel(
    valid_time=0,
    pressure_level=0
).squeeze()

temperature_c = temperature - 273.15

lat = temperature.latitude.values
lon = temperature.longitude.values
values = np.asarray(temperature_c.values)

# ==========================================
# 2. LOAD NEPAL BOUNDARIES
# ==========================================

boundary_path = BASE_DIR / "data" / "boundaries" / "nepal"

national = gpd.read_file(
    boundary_path / "national" / "hermes_NPL_new_wgs_0.shp"
)

provinces = gpd.read_file(
    boundary_path / "provincial" / "hermes_NPL_new_wgs_1.shp"
)

districts = gpd.read_file(
    boundary_path / "district" / "hermes_NPL_new_wgs_2.shp"
)

local_units = gpd.read_file(
    boundary_path / "local" / "hermes_NPL_new_wgs_3.shp"
)

# Ensure WGS84
national = national.to_crs("EPSG:4326")
provinces = provinces.to_crs("EPSG:4326")
districts = districts.to_crs("EPSG:4326")
local_units = local_units.to_crs("EPSG:4326")

# ==========================================
# 3. CREATE MAP
# ==========================================

projection = ccrs.PlateCarree()

fig = plt.figure(figsize=(14, 10))

ax = plt.axes(projection=projection)

# Regional study area
ax.set_extent(
    [78, 95, 20, 33],
    crs=projection
)

# ==========================================
# 4. TEMPERATURE LAYER
# ==========================================

mesh = ax.pcolormesh(
    lon,
    lat,
    values,
    transform=projection,
    cmap="coolwarm",
    shading="auto",
    zorder=1
)

cbar = plt.colorbar(
    mesh,
    ax=ax,
    shrink=0.75,
    pad=0.03
)

cbar.set_label("Temperature (°C)")

# ==========================================
# 5. REGIONAL GEOGRAPHY
# ==========================================

ax.add_feature(
    cfeature.COASTLINE.with_scale("50m"),
    linewidth=0.8,
    zorder=2
)

ax.add_feature(
    cfeature.BORDERS.with_scale("50m"),
    linewidth=0.6,
    linestyle="--",
    zorder=2
)

# ==========================================
# 6. NEPAL DISTRICT BOUNDARIES
# ==========================================

districts.boundary.plot(
    ax=ax,
    edgecolor="#444444",
    linewidth=0.45,
    zorder=5
)

# ==========================================
# 7. PROVINCIAL BOUNDARIES
# ==========================================

provinces.boundary.plot(
    ax=ax,
    edgecolor="black",
    linewidth=1.2,
    zorder=6
)

# ==========================================
# 8. NATIONAL BOUNDARY
# ==========================================

national.boundary.plot(
    ax=ax,
    edgecolor="black",
    linewidth=2.0,
    zorder=7
)

# ==========================================
# 9. GRIDLINES
# ==========================================

gl = ax.gridlines(
    crs=projection,
    draw_labels=True,
    linewidth=0.5,
    color="gray",
    alpha=0.5,
    linestyle=":"
)

gl.top_labels = False
gl.right_labels = False

# ==========================================
# 10. TITLE AND METADATA
# ==========================================

timestamp = str(ds.valid_time.values[0])

ax.set_title(
    "NABH VIEW | Atmospheric Temperature",
    fontsize=16,
    fontweight="bold",
    pad=20
)

plt.figtext(
    0.5,
    0.035,
    f"ERA5 | 850 hPa | {timestamp} | "
    "Temperature in °C",
    ha="center",
    fontsize=9
)

plt.tight_layout()

plt.savefig(
    BASE_DIR / "era5_temperature_map.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

ds.close()
