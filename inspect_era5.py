
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt

# Load ERA5 dataset
ds = xr.open_dataset("era5_test.nc")

# Extract temperature
temperature = ds["t"]

# Convert Kelvin to Celsius
temperature_c = temperature - 273.15

# Missing value analysis
total = temperature.size
missing = int(temperature.isnull().sum().values)
valid = total - missing

print("========== DATA QUALITY ==========")
print(f"Total grid points: {total}")
print(f"Valid grid points: {valid}")
print(f"Missing grid points: {missing}")
print(f"Missing percentage: {missing / total * 100:.2f}%")

print("\n========== TEMPERATURE ==========")
print(f"Minimum: {float(temperature_c.min()):.2f} °C")
print(f"Maximum: {float(temperature_c.max()):.2f} °C")
print(f"Mean: {float(temperature_c.mean()):.2f} °C")

# Select the single timestamp and pressure level
temperature_map = temperature_c.isel(
    valid_time=0,
    pressure_level=0
)

# Plot
plt.figure(figsize=(11, 7))

temperature_map.plot(
    cmap="coolwarm",
    cbar_kwargs={"label": "Temperature (°C)"}
)

plt.title("ERA5 Temperature at 850 hPa")
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.tight_layout()

plt.savefig("era5_temperature.png", dpi=200)
plt.show()

ds.close()