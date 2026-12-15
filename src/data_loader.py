from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import xarray as xr

from .config import PROCESSED_DATA_CANDIDATES


@dataclass
class IvtDataset:
    ds: xr.Dataset
    ivt_u: np.ndarray
    ivt_v: np.ndarray
    ivt_magnitude: np.ndarray
    latitude: np.ndarray
    longitude: np.ndarray
    timestamp: str
    timestamps: list[str]
    selected_index: int


def _timestamp_from_dataset(ds: xr.Dataset) -> pd.Timestamp:
    for name in ("valid_time", "time", "datetime", "timestamp"):
        if name in ds.coords:
            values = np.asarray(ds[name].values).reshape(-1)
            if values.size:
                try:
                    return pd.Timestamp(values[0])
                except Exception:
                    continue
    if "timestamp" in ds.attrs:
        try:
            return pd.Timestamp(ds.attrs["timestamp"])
        except Exception:
            pass
    return pd.Timestamp("1970-01-01T00:00:00Z")


@st.cache_resource(show_spinner=False)
def open_ivt_dataset(path: str | None = None) -> xr.Dataset:
    candidates = (Path(path).expanduser(),) if path else PROCESSED_DATA_CANDIDATES
    path_obj = next((candidate for candidate in candidates if candidate.exists()), None)
    if path_obj is None:
        searched = ", ".join(str(candidate) for candidate in candidates)
        raise FileNotFoundError(
            "Processed IVT dataset was not found. Searched: "
            f"{searched}. Set NABH_IVT_DATA to its full path or place it at "
            "data\\processed\\era5_ivt.nc."
        )
    ds = xr.open_dataset(path_obj)
    required = ("ivt_u", "ivt_v", "ivt_magnitude")
    missing = [name for name in required if name not in ds.data_vars]
    if missing:
        raise ValueError(
            "The processed dataset is missing required variables: "
            + ", ".join(missing)
        )
    if "latitude" not in ds.coords or "longitude" not in ds.coords:
        raise ValueError(
            "The processed dataset must contain latitude and longitude coordinates."
        )
    return ds


def get_timestamps(ds: xr.Dataset) -> list[pd.Timestamp]:
    for name in ("valid_time", "time", "datetime"):
        if name in ds.coords:
            values = np.asarray(ds[name].values).reshape(-1)
            if values.size:
                try:
                    return [pd.Timestamp(value) for value in values]
                except Exception:
                    pass
    return [_timestamp_from_dataset(ds)]


def select_timestamp(ds: xr.Dataset, index: int) -> IvtDataset:
    timestamps = get_timestamps(ds)
    index = max(0, min(index, len(timestamps) - 1))
    selected = timestamps[index]

    time_name = next(
        (name for name in ("valid_time", "time", "datetime") if name in ds.coords),
        None,
    )

    def data_for(name: str) -> np.ndarray:
        if name not in ds:
            return np.full(
                (ds.sizes["latitude"], ds.sizes["longitude"]),
                np.nan,
                dtype=float,
            )
        data = ds[name]
        if time_name is not None and time_name in data.dims:
            data = data.isel({time_name: index})
        return np.asarray(data.transpose("latitude", "longitude").values, dtype=float)

    latitude = np.asarray(ds["latitude"].values)
    longitude = np.asarray(ds["longitude"].values)
    if selected.tzinfo is None:
        timestamp_text = selected.tz_localize("UTC").isoformat()
    else:
        timestamp_text = selected.tz_convert("UTC").isoformat()

    return IvtDataset(
        ds=ds,
        ivt_u=data_for("ivt_u"),
        ivt_v=data_for("ivt_v"),
        ivt_magnitude=data_for("ivt_magnitude"),
        latitude=latitude,
        longitude=longitude,
        timestamp=timestamp_text,
        timestamps=[value.isoformat() for value in timestamps],
        selected_index=index,
    )
