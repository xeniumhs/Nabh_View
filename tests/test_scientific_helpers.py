import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

from src.data_loader import open_ivt_dataset, select_timestamp
from src.statistics import summarize


class StatisticsTests(unittest.TestCase):
    def test_summary_excludes_missing_cells_and_counts_them(self):
        result = summarize(
            np.array([10.0, np.nan, 30.0]),
            np.array([2.0, 4.0, np.nan]),
            np.array([1.0, 3.0, 5.0]),
        )

        self.assertEqual(result["valid"], 2)
        self.assertEqual(result["missing"], 1)
        self.assertEqual(result["mean"], 20.0)
        self.assertEqual(result["mean_u"], 3.0)

    def test_summary_with_no_valid_cells_returns_empty_statistics(self):
        result = summarize(
            np.array([np.nan]),
            np.array([np.nan]),
            np.array([np.nan]),
        )

        self.assertEqual(result["valid"], 0)
        self.assertEqual(result["missing"], 1)
        self.assertTrue(np.isnan(result["mean"]))


class DatasetTests(unittest.TestCase):
    def _dataset(self):
        return xr.Dataset(
            {
                "ivt_u": (
                    ("time", "latitude", "longitude"),
                    np.arange(8, dtype=float).reshape(2, 2, 2),
                ),
                "ivt_v": (
                    ("time", "latitude", "longitude"),
                    np.ones((2, 2, 2), dtype=float),
                ),
                "ivt_magnitude": (
                    ("time", "latitude", "longitude"),
                    np.ones((2, 2, 2), dtype=float),
                ),
            },
            coords={
                "time": pd.date_range(
                    "2025-01-01T00:00:00",
                    periods=2,
                    freq="6h",
                ),
                "latitude": [28.0, 27.75],
                "longitude": [85.0, 85.25],
            },
        )

    def test_timestamp_selection_reads_requested_slice(self):
        selected = select_timestamp(self._dataset(), 1)

        self.assertEqual(selected.timestamp, "2025-01-01T06:00:00+00:00")
        np.testing.assert_array_equal(
            selected.ivt_u,
            np.array([[4.0, 5.0], [6.0, 7.0]]),
        )

    def test_dataset_loader_reports_missing_explicit_path(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            missing_path = Path(temporary_directory) / "missing.nc"
            with self.assertRaises(FileNotFoundError):
                open_ivt_dataset(str(missing_path))


if __name__ == "__main__":
    unittest.main()
