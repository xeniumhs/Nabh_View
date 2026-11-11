
import xarray as xr
import numpy as np
import geopandas as gpd

from pathlib import Path
from shapely.geometry import Point


# ==========================================
# 1. PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

IVT_FILE = BASE_DIR / "era5_ivt.nc"

NEPAL_BOUNDARY = (
    BASE_DIR
    / "data"
    / "boundaries"
    / "nepal"
    / "national"
    / "hermes_NPL_new_wgs_0.shp"
)


# ==========================================
# 2. LOAD DATA
# ==========================================

print("Loading IVT dataset...")

with xr.open_dataset(IVT_FILE) as ds:

    ivt_u = ds["ivt_u"].values
    ivt_v = ds["ivt_v"].values
    ivt_mag = ds["ivt_magnitude"].values

    valid_count = ds[
        "valid_pressure_level_count"
    ].values

    bottom_dp = ds["bottom_layer_dp"].values

    lat = ds["latitude"].values
    lon = ds["longitude"].values

    timestamp = ds.attrs.get("timestamp", "Unknown")

    # Copy arrays into memory before closing
    ivt_u = np.array(ivt_u)
    ivt_v = np.array(ivt_v)
    ivt_mag = np.array(ivt_mag)
    valid_count = np.array(valid_count)
    bottom_dp = np.array(bottom_dp)


# ==========================================
# 3. GENERAL VALIDATION
# ==========================================

print("\n" + "=" * 55)
print("NABH VIEW | IVT VALIDATION REPORT")
print("=" * 55)

print(f"Timestamp: {timestamp}")
print(f"Grid dimensions: {ivt_mag.shape}")

total_cells = ivt_mag.size
valid_cells = np.isfinite(ivt_mag).sum()
missing_cells = total_cells - valid_cells

print("\nGrid coverage:")
print(f"Total cells: {total_cells:,}")
print(f"Valid cells: {valid_cells:,}")
print(f"Missing cells: {missing_cells:,}")
print(
    f"Valid percentage: "
    f"{100 * valid_cells / total_cells:.2f}%"
)


# ==========================================
# 4. REGIONAL IVT STATISTICS
# ==========================================

finite = np.isfinite(ivt_mag)

regional_magnitude = ivt_mag[finite]
regional_u = ivt_u[finite]
regional_v = ivt_v[finite]

if regional_magnitude.size == 0:
    raise ValueError("No valid IVT values found.")

percentiles = [25, 50, 75, 90, 95, 99]

print("\nRegional IVT magnitude:")
print(f"Minimum: {np.min(regional_magnitude):.2f}")
print(f"Maximum: {np.max(regional_magnitude):.2f}")
print(f"Mean magnitude: {np.mean(regional_magnitude):.2f}")
print(f"Median magnitude: {np.median(regional_magnitude):.2f}")

print("\nIVT magnitude percentiles:")

for p in percentiles:
    value = np.percentile(regional_magnitude, p)
    print(f"P{p}: {value:.2f} kg m-1 s-1")

print("\nMean vector components:")
print(f"Mean IVT U: {np.mean(regional_u):.2f}")
print(f"Mean IVT V: {np.mean(regional_v):.2f}")


# ==========================================
# 5. MAXIMUM IVT LOCATION
# ==========================================

max_index = np.nanargmax(ivt_mag)

max_lat_index, max_lon_index = np.unravel_index(
    max_index,
    ivt_mag.shape
)

print("\nMaximum IVT location:")
print(f"Magnitude: {ivt_mag[max_lat_index, max_lon_index]:.2f}")
print(f"Latitude: {lat[max_lat_index]:.2f}")
print(f"Longitude: {lon[max_lon_index]:.2f}")


# ==========================================
# 6. PRESSURE-LEVEL COVERAGE
# ==========================================

print("\nPressure-level coverage:")

print(
    f"Minimum valid levels: "
    f"{np.min(valid_count)}"
)

print(
    f"Maximum valid levels: "
    f"{np.max(valid_count)}"
)

print(
    f"Mean valid levels: "
    f"{np.mean(valid_count):.2f}"
)

print(
    f"Grid cells with zero valid levels: "
    f"{np.sum(valid_count == 0):,}"
)

print(
    f"Mean bottom-layer thickness: "
    f"{np.mean(bottom_dp):.2f} Pa"
)


# ==========================================
# 7. CREATE NEPAL MASK
# ==========================================

print("\nLoading Nepal boundary...")

nepal = gpd.read_file(
    NEPAL_BOUNDARY
).to_crs("EPSG:4326")

nepal_geometry = nepal.geometry.union_all()

lon_grid, lat_grid = np.meshgrid(lon, lat)

# Vectorized point-in-polygon operation
points = gpd.GeoSeries(
    gpd.points_from_xy(
        lon_grid.ravel(),
        lat_grid.ravel()
    ),
    crs="EPSG:4326"
)

nepal_mask = np.asarray(
    points.covered_by(nepal_geometry)
).reshape(ivt_mag.shape)

# ==========================================
# 8. NEPAL-SPECIFIC STATISTICS
# ==========================================

nepal_valid = nepal_mask & np.isfinite(ivt_mag)

nepal_mag = ivt_mag[nepal_valid]
nepal_u = ivt_u[nepal_valid]
nepal_v = ivt_v[nepal_valid]

print("\nNepal statistics:")
print(f"Grid cells inside Nepal: {np.sum(nepal_mask)}")
print(f"Valid Nepal cells: {nepal_mag.size}")

if nepal_mag.size > 0:

    print(f"Mean IVT magnitude: {np.mean(nepal_mag):.2f}")
    print(f"Median IVT magnitude: {np.median(nepal_mag):.2f}")
    print(f"Maximum IVT magnitude: {np.max(nepal_mag):.2f}")

    print(f"Mean IVT U: {np.mean(nepal_u):.2f}")
    print(f"Mean IVT V: {np.mean(nepal_v):.2f}")

    print("\nNepal IVT percentiles:")

    for p in percentiles:
        print(
            f"P{p}: "
            f"{np.percentile(nepal_mag, p):.2f}"
        )

else:
    print("No valid grid cells found inside Nepal.")


# ==========================================
# 9. FINAL CHECKS
# ==========================================

print("\nFinal checks:")

print(
    "All IVT magnitudes non-negative:",
    np.all(ivt_mag[finite] >= 0)
)

print(
    "All valid IVT values finite:",
    np.all(np.isfinite(ivt_mag[finite]))
)

print(
    "Any negative bottom-layer thickness:",
    np.any(bottom_dp < 0)
)

print("\nValidation report completed.")
