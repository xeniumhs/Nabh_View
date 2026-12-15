import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
_configured_ivt_path = os.environ.get("NABH_IVT_DATA")
PROCESSED_DATA_PATH = (
    Path(_configured_ivt_path).expanduser()
    if _configured_ivt_path
    else BASE_DIR / "data" / "processed" / "era5_ivt.nc"
)
PROCESSED_DATA_CANDIDATES = (
    (PROCESSED_DATA_PATH,)
    if _configured_ivt_path
    else (
        PROCESSED_DATA_PATH,
        BASE_DIR / "era5_ivt.nc",
        BASE_DIR / "test" / "era5_ivt.nc",
    )
)
BOUNDARY_ROOT = BASE_DIR / "data" / "boundaries" / "Nepal"

REGIONAL_EXTENT = (40.0, 105.0, 5.0, 40.0)
NEPAL_EXTENT = (80.0, 88.5, 26.0, 30.8)

IVT_REQUIRED_VARIABLES = ("ivt_u", "ivt_v", "ivt_magnitude")
IVT_OPTIONAL_VARIABLES = (
    "bottom_ivt_u",
    "bottom_ivt_v",
    "bottom_ivt_magnitude",
)
