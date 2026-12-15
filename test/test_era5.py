import cdsapi

client = cdsapi.Client()

dataset = "reanalysis-era5-pressure-levels"

request = {
    "product_type": ["reanalysis"],
    "variable": ["temperature"],
    "pressure_level": ["850"],
    "year": ["2025"],
    "month": ["01"],
    "day": ["01"],
    "time": ["12:00"],
    "area": [33, 78, 20, 95],
    "data_format": "netcdf",
}

client.retrieve(
    dataset,
    request,
    "era5_test.nc"
)

print("ERA5 download completed!")