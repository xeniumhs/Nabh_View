
import cdsapi

client = cdsapi.Client()

# ==========================================
# 1. PRESSURE-LEVEL DATA
# ==========================================

pressure_levels = [
    "1000", "975", "950", "925", "900",
    "875", "850", "825", "800", "775",
    "750", "700", "650", "600", "550",
    "500", "450", "400", "350", "300"
]

pressure_request = {
    "product_type": ["reanalysis"],
    "variable": [
        "specific_humidity",
        "u_component_of_wind",
        "v_component_of_wind"
    ],
    "pressure_level": pressure_levels,
    "year": ["2025"],
    "month": ["01"],
    "day": ["01"],
    "time": ["12:00"],
    "area": [40, 40, 5, 105],
    "data_format": "netcdf",
    "download_format": "unarchived"
}

print("Downloading pressure-level data...")

client.retrieve(
    "reanalysis-era5-pressure-levels",
    pressure_request,
    "era5_pressure_ivt.nc"
)

print("Pressure-level download complete!")


# ==========================================
# 2. SURFACE PRESSURE DATA
# ==========================================

surface_request = {
    "product_type": ["reanalysis"],
    "variable": ["surface_pressure"],
    "year": ["2025"],
    "month": ["01"],
    "day": ["01"],
    "time": ["12:00"],
    "area": [40, 40, 5, 105],
    "data_format": "netcdf",
    "download_format": "unarchived"
}

print("Downloading surface pressure...")

client.retrieve(
    "reanalysis-era5-single-levels",
    surface_request,
    "era5_surface_ivt.nc"
)

print("Surface-pressure download complete!")

print("\nAll IVT test data downloaded successfully!")
