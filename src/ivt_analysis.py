import numpy as np

from .data_loader import IvtDataset
from .geographic_analysis import nepal_grid_mask


def grid_mask(dataset: IvtDataset, scope: str) -> np.ndarray:
    if scope == "Nepal":
        return nepal_grid_mask(
            tuple(dataset.latitude),
            tuple(dataset.longitude),
        )
    return np.ones(dataset.ivt_magnitude.shape, dtype=bool)


def nearest_location(dataset: IvtDataset, latitude: float, longitude: float):
    lat_index = int(np.abs(dataset.latitude - latitude).argmin())
    lon_index = int(np.abs(dataset.longitude - longitude).argmin())
    return (
        float(dataset.latitude[lat_index]),
        float(dataset.longitude[lon_index]),
        lat_index,
        lon_index,
    )
