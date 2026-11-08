
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from cartopy.io import shapereader

# ==========================================
# 1. LOAD ERA5 DATA
# ==========================================

ds = xr.open_dataset("era5_test.nc")

temperature = ds["t"].isel(
    valid_time=0,
    pressure_level=0
)

# Kelvin to Celsius
temperature_c = temperature - 273.15

lat = ds["latitude"].values
lon = ds["longitude"].values
values = temperature_c.values

print("Temperature range:")
print(f"Minimum: {np.nanmin(values):.2f} °C")
print(f"Maximum: {np.nanmax(values):.2f} °C")
print(f"Mean: {np.nanmean(values):.2f} °C")

# ==========================================
# 2. CREATE GEOGRAPHICAL MAP
# ==========================================

projection = ccrs.PlateCarree()

fig = plt.figure(figsize=(13, 9))

ax = plt.axes(projection=projection)

# Match the map to our downloaded region
ax.set_extent([78, 95, 20, 33], crs=projection)

# ==========================================
# 3. ADD TEMPERATURE LAYER
# ==========================================

mesh = ax.pcolormesh(
    lon,
    lat,
    values,
    transform=projection,
    cmap="coolwarm",
    shading="auto"
)

colorbar = plt.colorbar(
    mesh,
    ax=ax,
    orientation="vertical",
    shrink=0.75,
    pad=0.04
)

colorbar.set_label("Temperature (°C)", fontsize=11)

# ==========================================
# 4. ADD GEOGRAPHICAL FEATURES
# ==========================================

ax.add_feature(
    cfeature.COASTLINE.with_scale("50m"),
    linewidth=0.8
)

ax.add_feature(
    cfeature.BORDERS.with_scale("50m"),
    linewidth=0.7,
    linestyle="--"
)

ax.add_feature(
    cfeature.LAKES.with_scale("50m"),
    alpha=0.4
)

# ==========================================
# 5. HIGHLIGHT NEPAL
# ==========================================

shapefile = shapereader.natural_earth(
    resolution="50m",
    category="cultural",
    name="admin_0_countries"
)

reader = shapereader.Reader(shapefile)

for record in reader.records():

    if record.attributes.get("ADMIN") == "Nepal":

        ax.add_geometries(
            [record.geometry],
            crs=projection,
            facecolor="none",
            edgecolor="black",
            linewidth=2.0,
            zorder=5
        )

        break

# ==========================================
# 6. LATITUDE / LONGITUDE GRID
# ==========================================

gridlines = ax.gridlines(
    crs=projection,
    draw_labels=True,
    linewidth=0.5,
    color="gray",
    alpha=0.6,
    linestyle=":"
)

gridlines.top_labels = False
gridlines.right_labels = False

# ==========================================
# 7. TITLE AND SOURCE
# ==========================================

timestamp = str(ds["valid_time"].values[0])

ax.set_title(
    "NABH VIEW | ERA5 Atmospheric Temperature",
    fontsize=15,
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
    "era5_temperature_map.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

ds.close()