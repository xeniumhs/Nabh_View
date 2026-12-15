
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import geopandas as gpd
from pathlib import Path

# ==========================================
# 1. PATHS AND CONSTANTS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

PRESSURE_FILE = BASE_DIR / "era5_pressure_ivt.nc"
SURFACE_FILE = BASE_DIR / "era5_surface_ivt.nc"

BOUNDARY_PATH = BASE_DIR / "data" / "boundaries" / "nepal"

OUTPUT_NETCDF = BASE_DIR / "era5_ivt.nc"
OUTPUT_MAP = BASE_DIR / "era5_ivt_map.png"

G = 9.80665  # Gravitational acceleration (m/s²)


# ==========================================
# 2. LOAD DATA
# ==========================================

print("Loading ERA5 datasets...")

with xr.open_dataset(PRESSURE_FILE) as pressure_ds, \
     xr.open_dataset(SURFACE_FILE) as surface_ds:

    q = pressure_ds["q"].isel(valid_time=0)
    u = pressure_ds["u"].isel(valid_time=0)
    v = pressure_ds["v"].isel(valid_time=0)

    sp = surface_ds["sp"].isel(valid_time=0)

    # Pressure levels: hPa -> Pa
    pressure = pressure_ds["pressure_level"].values * 100

    # Surface pressure: Pa
    surface_pressure = sp.values

    # Convert data to NumPy arrays
    q_values = q.transpose(
        "pressure_level", "latitude", "longitude"
    ).values

    u_values = u.transpose(
        "pressure_level", "latitude", "longitude"
    ).values

    v_values = v.transpose(
        "pressure_level", "latitude", "longitude"
    ).values

    lat = pressure_ds["latitude"].values
    lon = pressure_ds["longitude"].values

    timestamp = str(pressure_ds.valid_time.values[0])


# ==========================================
# 3. SORT PRESSURE LEVELS
# ==========================================

# Integration requires increasing pressure:
# 300 hPa -> 1000 hPa

order = np.argsort(pressure)

pressure = pressure[order]
q_values = q_values[order]
u_values = u_values[order]
v_values = v_values[order]

print("Pressure levels:", pressure / 100, "hPa")


# ==========================================
# 4. MASK BELOW-GROUND LEVELS
# ==========================================

# A pressure level is valid only if its
# pressure is less than or equal to
# the local surface pressure.

valid_levels = (
    pressure[:, None, None]
    <= surface_pressure[None, :, :]
)

print(
    "Valid pressure-level samples:",
    np.sum(valid_levels),
    "out of",
    valid_levels.size
)



# ==========================================
# 5. CALCULATE IVT COMPONENTS
# ==========================================

# Pressure thickness between adjacent levels
dp = np.diff(pressure)[:, None, None]

# Both ends of a layer must be above ground
valid_layers = (
    valid_levels[:-1]
    & valid_levels[1:]
)

# Humidity-weighted wind
qu = q_values * u_values
qv = q_values * v_values

# Trapezoidal integration between pressure levels
ivt_u_layers = (
    0.5 * (qu[:-1] + qu[1:]) * dp
)

ivt_v_layers = (
    0.5 * (qv[:-1] + qv[1:]) * dp
)

# Exclude below-ground layers
ivt_u_layers = np.where(
    valid_layers,
    ivt_u_layers,
    0.0
)

ivt_v_layers = np.where(
    valid_layers,
    ivt_v_layers,
    0.0
)

# Integrate the resolved pressure layers
ivt_u_integral = np.sum(ivt_u_layers, axis=0)
ivt_v_integral = np.sum(ivt_v_layers, axis=0)


# ==========================================
# 5A. ADD PARTIAL BOTTOM LAYER
# ==========================================

# Number of valid pressure levels at each grid cell
valid_count = np.sum(valid_levels, axis=0)

# Index of the deepest valid pressure level
last_index = np.maximum(valid_count - 1, 0)

# Pressure of the deepest valid level
last_pressure = pressure[last_index]

# Values of q*u and q*v at that level
last_qu = np.take_along_axis(
    qu,
    last_index[None, :, :],
    axis=0
)[0]

last_qv = np.take_along_axis(
    qv,
    last_index[None, :, :],
    axis=0
)[0]

# Pressure difference from deepest level to surface
bottom_dp = np.maximum(
    surface_pressure - last_pressure,
    0.0
)

# Approximate the missing bottom layer using
# the deepest valid pressure-level values
ivt_u_integral += last_qu * bottom_dp
ivt_v_integral += last_qv * bottom_dp

# Convert to IVT components
ivt_u = ivt_u_integral / G
ivt_v = ivt_v_integral / G

# Locations without any valid pressure level
no_valid_levels = valid_count == 0

ivt_u = np.where(no_valid_levels, np.nan, ivt_u)
ivt_v = np.where(no_valid_levels, np.nan, ivt_v)

# Total IVT magnitude
ivt_magnitude = np.sqrt(
    ivt_u**2 + ivt_v**2
)


# ==========================================
# 6. PRINT RESULTS
# ==========================================

print("\nIVT calculation complete!")

print(
    f"IVT U range: "
    f"{np.nanmin(ivt_u):.2f} to "
    f"{np.nanmax(ivt_u):.2f}"
)

print(
    f"IVT V range: "
    f"{np.nanmin(ivt_v):.2f} to "
    f"{np.nanmax(ivt_v):.2f}"
)

print(
    f"IVT magnitude range: "
    f"{np.nanmin(ivt_magnitude):.2f} to "
    f"{np.nanmax(ivt_magnitude):.2f}"
)

print(
    f"Mean IVT: "
    f"{np.nanmean(ivt_magnitude):.2f} "
    f"kg m-1 s-1"
)


# ==========================================
# 7. SAVE IVT AS NETCDF
# ==========================================


ivt_ds = xr.Dataset(
    {
        "ivt_u": (
            ("latitude", "longitude"),
            ivt_u
        ),
        "ivt_v": (
            ("latitude", "longitude"),
            ivt_v
        ),
        "ivt_magnitude": (
            ("latitude", "longitude"),
            ivt_magnitude
        ),
        "valid_pressure_level_count": (
            ("latitude", "longitude"),
            valid_count.astype(np.int16)
        ),
        "bottom_layer_dp": (
            ("latitude", "longitude"),
            bottom_dp
        )
    },
    coords={
        "latitude": lat,
        "longitude": lon
    },
    attrs={
        "title": "NABH VIEW - Integrated Vapor Transport",
        "source": "Copernicus ERA5",
        "timestamp": timestamp,
        "integration_top": "300 hPa",
        "integration_method": (
            "Trapezoidal integration between valid pressure "
            "levels with constant extrapolation from the "
            "deepest valid level to surface pressure."
        ),
        "gravity": G,
        "limitation": (
            "Integration is limited to 300 hPa at the top. "
            "The bottom partial layer uses constant extrapolation."
        )
    }
)

ivt_ds["ivt_u"].attrs["units"] = "kg m-1 s-1"
ivt_ds["ivt_v"].attrs["units"] = "kg m-1 s-1"
ivt_ds["ivt_magnitude"].attrs["units"] = "kg m-1 s-1"

ivt_ds["valid_pressure_level_count"].attrs["units"] = "count"
ivt_ds["bottom_layer_dp"].attrs["units"] = "Pa"

ivt_ds.to_netcdf(OUTPUT_NETCDF)

print(f"\nSaved IVT dataset: {OUTPUT_NETCDF}")


ivt_ds["ivt_u"].attrs["units"] = "kg m-1 s-1"
ivt_ds["ivt_v"].attrs["units"] = "kg m-1 s-1"
ivt_ds["ivt_magnitude"].attrs["units"] = "kg m-1 s-1"

ivt_ds.to_netcdf(OUTPUT_NETCDF)

print(f"\nSaved IVT dataset: {OUTPUT_NETCDF}")


# ==========================================
# 8. LOAD NEPAL BOUNDARIES
# ==========================================

national = gpd.read_file(
    BOUNDARY_PATH / "national" /
    "hermes_NPL_new_wgs_0.shp"
).to_crs("EPSG:4326")

provinces = gpd.read_file(
    BOUNDARY_PATH / "provincial" /
    "hermes_NPL_new_wgs_1.shp"
).to_crs("EPSG:4326")

districts = gpd.read_file(
    BOUNDARY_PATH / "district" /
    "hermes_NPL_new_wgs_2.shp"
).to_crs("EPSG:4326")


# ==========================================
# 9. CREATE IVT MAP
# ==========================================

projection = ccrs.PlateCarree()

fig = plt.figure(figsize=(16, 10))

ax = plt.axes(projection=projection)

ax.set_extent(
    [40, 105, 5, 40],
    crs=projection
)

# IVT magnitude background
mesh = ax.pcolormesh(
    lon,
    lat,
    ivt_magnitude,
    transform=projection,
    cmap="YlOrRd",
    shading="auto",
    zorder=1
)

cbar = plt.colorbar(
    mesh,
    ax=ax,
    shrink=0.75,
    pad=0.03
)

cbar.set_label(
    "Integrated Vapor Transport "
    "(kg m⁻¹ s⁻¹)"
)

# IVT direction arrows
step = 12

ax.quiver(
    lon[::step],
    lat[::step],
    ivt_u[::step, ::step],
    ivt_v[::step, ::step],
    transform=projection,
    color="black",
    scale=5000,
    width=0.0015,
    zorder=3
)

# Administrative boundaries
ax.add_geometries(
    list(districts.geometry),
    crs=projection,
    facecolor="none",
    edgecolor="#777777",
    linewidth=0.35,
    zorder=4
)

ax.add_geometries(
    list(provinces.geometry),
    crs=projection,
    facecolor="none",
    edgecolor="black",
    linewidth=0.9,
    zorder=5
)

ax.add_geometries(
    list(national.geometry),
    crs=projection,
    facecolor="none",
    edgecolor="black",
    linewidth=1.8,
    zorder=6
)

# Coordinate grid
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

ax.set_title(
    "NABH VIEW | Integrated Vapor Transport",
    fontsize=16,
    fontweight="bold",
    pad=20
)

plt.figtext(
    0.5,
    0.035,
    f"ERA5 | 300 hPa to valid surface layers | {timestamp}",
    ha="center",
    fontsize=9
)

plt.tight_layout()

plt.savefig(
    OUTPUT_MAP,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

ivt_ds.close()

print("\nIVT processing finished successfully!")
