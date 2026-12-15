import numpy as np


def summarize(
    magnitude: np.ndarray,
    u_component: np.ndarray,
    v_component: np.ndarray,
) -> dict:
    magnitude = np.asarray(magnitude)
    finite_magnitude = magnitude[np.isfinite(magnitude)]
    u_component = np.asarray(u_component)
    v_component = np.asarray(v_component)
    finite_u = u_component[np.isfinite(u_component)]
    finite_v = v_component[np.isfinite(v_component)]
    total = magnitude.size
    valid = finite_magnitude.size

    if valid == 0:
        return {
            "mean": np.nan,
            "median": np.nan,
            "minimum": np.nan,
            "maximum": np.nan,
            "percentiles": {},
            "mean_u": np.nan,
            "mean_v": np.nan,
            "valid": 0,
            "missing": total,
            "total": total,
        }

    percentiles = {
        f"P{value}": float(np.percentile(finite_magnitude, value))
        for value in (25, 50, 75, 90, 95, 99)
    }
    return {
        "mean": float(np.mean(finite_magnitude)),
        "median": float(np.median(finite_magnitude)),
        "minimum": float(np.min(finite_magnitude)),
        "maximum": float(np.max(finite_magnitude)),
        "percentiles": percentiles,
        "mean_u": float(np.mean(finite_u)) if finite_u.size else np.nan,
        "mean_v": float(np.mean(finite_v)) if finite_v.size else np.nan,
        "valid": int(valid),
        "missing": int(total - valid),
        "total": int(total),
    }
