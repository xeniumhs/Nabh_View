
import xarray as xr
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

files = {
    "Pressure-level data": BASE_DIR / "era5_pressure_ivt.nc",
    "Surface-pressure data": BASE_DIR / "era5_surface_ivt.nc",
}

for name, file_path in files.items():

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    if not file_path.exists():
        print(f"FILE NOT FOUND: {file_path}")
        continue

    with xr.open_dataset(file_path) as ds:

        print("\nDimensions:")
        print(ds.sizes)

        print("\nCoordinates:")
        for coord in ds.coords:
            print(f"{coord}: {ds[coord].values}")

        print("\nVariables:")

        for variable in ds.data_vars:

            data = ds[variable]

            print(f"\nName: {variable}")
            print(f"Description: {data.attrs.get('long_name', 'N/A')}")
            print(f"Units: {data.attrs.get('units', 'N/A')}")
            print(f"Dimensions: {data.dims}")

            values = data.values

            print(f"Minimum: {np.nanmin(values):.6f}")
            print(f"Maximum: {np.nanmax(values):.6f}")
            print(f"Mean: {np.nanmean(values):.6f}")

print("\nInspection complete.")
