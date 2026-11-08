import xarray as xr

ds = xr.open_dataset("era5_test.nc")

print("\n--- Dataset Information ---")
print(ds)

print("\n--- Variables ---")
print(ds.data_vars)

print("\n--- Coordinates ---")
print(ds.coords)

print("\n--- Temperature Data ---")
print(ds["t"])

print("\n--- Statistics ---")
print("Minimum:", float(ds["t"].min()))
print("Maximum:", float(ds["t"].max()))
print("Mean:", float(ds["t"].mean()))

ds.close()