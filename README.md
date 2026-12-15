# NABH View

NABH View is a Python-based atmospheric and geospatial visualization project for exploring ERA5 reanalysis data over Nepal and the surrounding region.

The project is currently a prototype. It includes working scripts for downloading ERA5 data, calculating Integrated Vapor Transport (IVT), validating the results, and producing map images with Nepal's administrative boundaries.

## Project status

### Implemented

- ERA5 temperature download and inspection
- ERA5 pressure-level and surface-pressure download for IVT analysis
- IVT component and magnitude calculation
- Trapezoidal vertical integration with surface-pressure masking
- IVT NetCDF output and validation reports
- Temperature and IVT map generation
- National, provincial, district, and local administrative boundary datasets

### Prototype limitations

- The workflow is primarily a collection of standalone scripts rather than a package or application
- The default IVT configuration uses one timestamp: 12:00 UTC on 2025-01-01
- IVT integration starts at 300 hPa and stops at the valid surface pressure
- The bottom partial layer is estimated using constant extrapolation from the deepest valid pressure level
- ERA5 and generated NetCDF datasets may be stored locally and are generally not tracked
- Copernicus Climate Data Store credentials are required for data downloads
- Some scripts assume the repository layout and local data filenames documented below

## Data outputs

Tracked example outputs include:

- `era5_temperature.png`
- `era5_temperature_map.png`
- `era5_ivt_map.png`

The scripts can also generate local data files such as:

- `era5_test.nc` - ERA5 temperature test data
- `era5_pressure_ivt.nc` - pressure-level humidity and wind data
- `era5_surface_ivt.nc` - ERA5 surface pressure
- `era5_ivt.nc` - calculated IVT components and magnitude

The `.gitignore` excludes scientific datasets and large NetCDF/GRIB files.

## Repository layout

```text
NabhView/
|-- calculate_ivt.py          Calculate IVT and create a map
|-- download_ivt_data.py      Download IVT input datasets
|-- inspect_era5.py           Inspect ERA5 temperature data and produce a map
|-- inspect_boundaries.py     Inspect Nepal boundary geometries
|-- inspect_ivt_data.py       Inspect downloaded IVT input datasets
|-- validate_ivt.py           Validate IVT output and regional statistics
|-- test_cds.py               Test CDS API client initialization
|-- test_era5.py              Download ERA5 temperature test data
|-- requirements.txt          Python dependencies
|-- data/boundaries/Nepal/    National, provincial, district, and local shapefiles
|-- era5_*.png               Generated example visualizations
```

## Requirements

- Windows or another system supported by the listed Python packages
- Python 3.10 or newer recommended
- A Copernicus Climate Data Store account for ERA5 downloads
- A CDS API configuration with valid credentials

Install dependencies in a virtual environment:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

Configure the CDS API client using its standard credentials file before running download scripts:

```text
%USERPROFILE%\.cdsapirc
```

`test_cds.py` can verify that the client initializes correctly.

## Usage

### 1. Download a temperature test dataset

```powershell
python test_era5.py
```

This downloads `era5_test.nc` for the 850 hPa temperature level.

Create a temperature map:

```powershell
python inspect_era5.py
```

The output is written to `era5_temperature_map.png`.

### 2. Download IVT input data

```powershell
python download_ivt_data.py
```

This downloads:

- `era5_pressure_ivt.nc`
- `era5_surface_ivt.nc`

Inspect the downloaded variables:

```powershell
python inspect_ivt_data.py
```

### 3. Calculate IVT

```powershell
python calculate_ivt.py
```

This creates:

- `era5_ivt.nc`
- `era5_ivt_map.png`

### 4. Validate the IVT results

```powershell
python validate_ivt.py
```

The validation script reports grid coverage, IVT magnitude statistics, pressure-level coverage, maximum-IVT location, and Nepal-specific statistics.

### 5. Inspect boundary data

```powershell
python inspect_boundaries.py
```

## IVT method

The IVT calculation is based on vertically integrated humidity and wind:

```text
IVT = (1 / g) * integral(q * v) dp
```

where `q` is specific humidity, `v` is the wind vector, `p` is pressure, and `g` is gravitational acceleration.

The implementation:

1. Sorts pressure levels from 300 hPa toward surface pressure
2. Converts pressure levels from hPa to Pa
3. Masks levels below ground using surface pressure
4. Uses trapezoidal integration across adjacent valid pressure levels
5. Estimates the bottom partial layer from the deepest valid level
6. Calculates zonal and meridional IVT components
7. Computes the IVT magnitude as `sqrt(ivt_u^2 + ivt_v^2)`

## Development status

NABH View is in active prototype development. The next likely improvements include:

- A configurable date range and bounding box
- A single command-line entry point
- Reusable processing modules and a test suite
- Automated environment setup and dependency management
- Improved handling of missing, below-ground, and boundary-adjacent data
- Interactive or web-based visualization
- Better documentation of scientific assumptions and validation criteria
