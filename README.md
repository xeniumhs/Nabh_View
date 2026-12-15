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

## Project structure

```text
NabhView/
|-- app.py                    Streamlit entry point and page navigation
|-- pages/                    Additional Streamlit pages
|-- src/
|   |-- config.py             Project paths and application constants
|   |-- data_loader.py        NetCDF loading and timestamp selection
|   |-- geographic_analysis.py Boundary loading and Nepal grid mask
|   |-- dashboard.py          Main dashboard UI and page composition
|   |-- ivt_analysis.py       Geographic selection and grid inspection
|   |-- statistics.py         Reusable NaN-aware summaries
|   |-- visualization.py      IVT map generation
|-- tests/                    Automated tests for reusable logic
|-- scripts/                  Intended home for maintained CLI workflows
|-- data/
|   |-- raw/                  Downloaded source datasets (not committed)
|   |-- processed/            Processed NetCDF datasets (not committed)
|   |-- boundaries/Nepal/     Administrative boundary shapefiles
|-- test/                     Existing prototype scripts and local sample data
|-- requirements.txt
|-- README.md
```

The application code is separated by responsibility: the UI composes the
modules in `src/`, while data access, geographic operations, statistics, and
rendering remain independently maintainable. The existing prototype files
under `test/` are retained in place; they are not yet a maintained
command-line workflow.

The preferred processed-data location is `data/processed/era5_ivt.nc`. For
backward compatibility, the application also checks the previous root and
`test/` locations. To use a dataset elsewhere, set `NABH_IVT_DATA` before
starting Streamlit:

```powershell
$env:NABH_IVT_DATA = "D:\path\to\era5_ivt.nc"
streamlit run app.py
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

The historical CDS connectivity check is retained at `test\test_cds.py`.

## Usage

### Launch the Streamlit application

```powershell
.\venv\Scripts\Activate.ps1
streamlit run app.py
```

Open the local URL printed by Streamlit. The Phase 1 application provides a
regional and Nepal-focused IVT map, directional vectors, administrative
boundaries, location inspection, dynamic statistics, and a methodology page.

The original download, calculation, and inspection scripts currently reside
under `test/` alongside local data snapshots. They are retained as prototypes,
not presented as supported commands: their paths need updating before they
can become the maintained workflow under `scripts/`. The Streamlit application
is the current supported entry point.

## Tests

Run the focused automated tests with Python's standard-library test runner:

```powershell
python -m unittest discover -s tests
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
- Move prototype processing scripts from `test/` into `scripts/` and make them
  call reusable functions from `src/`
- Add focused tests for the IVT calculation and validation workflow
- Automated environment setup and dependency management
- Improved handling of missing, below-ground, and boundary-adjacent data
- Interactive or web-based visualization
- Better documentation of scientific assumptions and validation criteria
