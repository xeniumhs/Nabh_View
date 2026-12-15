import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from src.config import IVT_OPTIONAL_VARIABLES
from src.data_loader import open_ivt_dataset, select_timestamp, get_timestamps
from src.geographic_analysis import load_boundaries
from src.ivt_analysis import grid_mask, nearest_location
from src.statistics import summarize
from src.visualization import create_ivt_map


st.markdown(
    """
    <style>
    .stApp { background: #07111f; }
    [data-testid="stSidebar"] { background: #0a1627; border-right: 1px solid #17324a; }
    [data-testid="stMetric"] { background: #0d1d30; border: 1px solid #17324a; border-radius: 10px; padding: 10px; }
    [data-testid="stMetricValue"] { color: #72e0d8; }
    [data-testid="stMetricLabel"] { color: #a9bdc9; }
    h1,h2,h3,p,span,label { color: #dceaf1; }
    .nabh-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        padding: 1.15rem 1.4rem;
        margin: 0.25rem 0 1.2rem;
        border: 1px solid #173c50;
        border-left: 4px solid #54d7d1;
        border-radius: 12px;
        background: linear-gradient(110deg, #10243a 0%, #0b1828 70%);
    }
    .nabh-brand { color: #f2fbff; font-size: 2rem; font-weight: 750; line-height: 1.15; }
    .nabh-module { color: #a9bdc9; font-size: 0.98rem; margin-top: 0.35rem; }
    .nabh-tagline { color: #7893a3; font-size: 0.82rem; margin-top: 0.3rem; }
    .nabh-meta { color: #dceaf1; text-align: right; white-space: nowrap; font-size: 0.9rem; }
    .nabh-status { color: #54d7d1; font-size: 0.7rem; font-weight: 700; letter-spacing: 0.12em; margin-bottom: 0.3rem; }
    @media (max-width: 700px) {
        .nabh-header { align-items: flex-start; flex-direction: column; }
        .nabh-meta { text-align: left; white-space: normal; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


try:
    ds = open_ivt_dataset()
except (FileNotFoundError, ValueError) as error:
    st.markdown("<div class='nabh-brand'>नभ View</div>", unsafe_allow_html=True)
    st.error(str(error))
    st.stop()

timestamps = get_timestamps(ds)

with st.sidebar:
    st.markdown("### Observation controls")
    scope = st.radio("Geographic scope", ["Regional", "Nepal"], horizontal=True)

    if len(timestamps) == 1:
        st.caption("One timestamp available")
        timestamp_index = 0
    else:
        timestamp_index = st.selectbox(
            "Timestamp",
            range(len(timestamps)),
            format_func=lambda index: str(timestamps[index]),
        )

    st.divider()
    st.markdown("### Map layers")
    show_national = st.checkbox("National boundary", True)
    show_provinces = st.checkbox("Province boundaries", True)
    show_districts = st.checkbox("District boundaries", True)
    show_local = st.checkbox("Local boundaries", False)
    vector_density = st.slider(
        "Vector density",
        min_value=4,
        max_value=20,
        value=10,
        step=2,
    )

    st.divider()
    st.markdown("### Location inspection")
    inspect_lat = st.number_input(
        "Latitude",
        min_value=float(np.nanmin(ds["latitude"].values)),
        max_value=float(np.nanmax(ds["latitude"].values)),
        value=27.7,
        step=0.25,
    )
    inspect_lon = st.number_input(
        "Longitude",
        min_value=float(np.nanmin(ds["longitude"].values)),
        max_value=float(np.nanmax(ds["longitude"].values)),
        value=85.3,
        step=0.25,
    )

dataset = select_timestamp(ds, timestamp_index)
national, provinces, districts, local = load_boundaries()
scope_mask = grid_mask(dataset, scope)

scope_magnitude = dataset.ivt_magnitude[scope_mask]
scope_u = dataset.ivt_u[scope_mask]
scope_v = dataset.ivt_v[scope_mask]
statistics = summarize(scope_magnitude, scope_u, scope_v)
scope_values = scope_magnitude[np.isfinite(scope_magnitude)]

display_timestamp = pd.Timestamp(dataset.timestamp).strftime(
    "%d %b %Y · %H:%M UTC"
)
st.markdown(
    f"""
    <header class="nabh-header">
        <div>
            <div class="nabh-brand">नभ View</div>
            <div class="nabh-module">Atmospheric Moisture Transport Explorer</div>
            <div class="nabh-tagline">Understanding atmospheric moisture movement across South Asia</div>
        </div>
        <div class="nabh-meta">
            <div class="nabh-status">ERA5 REANALYSIS</div>
            <div>{display_timestamp}</div>
        </div>
    </header>
    """,
    unsafe_allow_html=True,
)

lat, lon, lat_index, lon_index = nearest_location(
    dataset,
    inspect_lat,
    inspect_lon,
)
map_buffer = create_ivt_map(
    dataset=dataset,
    scope=scope,
    national=national,
    provinces=provinces,
    districts=districts,
    show_provinces=show_provinces,
    show_districts=show_districts,
    show_local=show_local,
    show_national=show_national,
    local=local,
    vector_density=vector_density,
    selected_location=(lat, lon),
)
st.image(map_buffer, width="stretch")

st.markdown(f"### {scope} summary")
summary_cards = st.columns(6)
summary_cards[0].metric("Mean IVT", f"{statistics['mean']:.2f}")
summary_cards[1].metric("Median IVT", f"{statistics['median']:.2f}")
summary_cards[2].metric("Maximum", f"{statistics['maximum']:.2f}")
summary_cards[3].metric("Minimum", f"{statistics['minimum']:.2f}")
summary_cards[4].metric("Mean U", f"{statistics['mean_u']:.2f}")
summary_cards[5].metric("Mean V", f"{statistics['mean_v']:.2f}")
quality_text = (
    f"Valid grid cells: **{statistics['valid']:,}**"
    f" · Missing grid cells: **{statistics['missing']:,}**"
)
if scope == "Nepal":
    quality_text += (
        f" · Cells within Nepal: **{int(scope_mask.sum()):,}**"
        " · Grid-cell-centre masking approximation"
    )
st.markdown(quality_text)
st.caption(
    "IVT in kg m⁻¹ s⁻¹ · Positive U is eastward; negative U is westward. "
    "Positive V is northward; negative V is southward."
)

st.markdown("### Location measurement")
loc_col1, loc_col2, loc_col3, loc_col4 = st.columns(4)
with loc_col1:
    st.metric("Selected latitude", f"{lat:.2f}°")
with loc_col2:
    st.metric("Selected longitude", f"{lon:.2f}°")
with loc_col3:
    st.metric(
        "IVT magnitude",
        f"{dataset.ivt_magnitude[lat_index, lon_index]:.2f}",
    )
with loc_col4:
    st.metric(
        "IVT vector",
        f"U {dataset.ivt_u[lat_index, lon_index]:.2f} · "
        f"V {dataset.ivt_v[lat_index, lon_index]:.2f}",
    )
st.caption(
    "This is a gridded cell estimate, not a city or district observation."
)

st.markdown("### Scientific analysis")
chart_left, chart_right = st.columns(2)

with chart_left:
    st.markdown("#### IVT magnitude distribution")
    fig, ax = plt.subplots(figsize=(7, 3.2), facecolor="#07111f")
    ax.set_facecolor("#0d1d30")
    ax.hist(
        scope_magnitude,
        bins=40,
        color="#50d3cc",
        edgecolor="#07111f",
        alpha=0.95,
    )
    ax.set_xlabel("IVT magnitude (kg m⁻¹ s⁻¹)", color="#b7c7d0")
    ax.set_ylabel("Grid-cell count", color="#b7c7d0")
    ax.tick_params(colors="#91a9b7")
    for spine in ax.spines.values():
        spine.set_edgecolor("#17324a")
    st.pyplot(fig, clear_figure=True)

with chart_right:
    st.markdown("#### Regional versus Nepal")
    regional_magnitude = np.asarray(dataset.ivt_magnitude)[
        np.isfinite(dataset.ivt_magnitude)
    ]
    nepal_mask = grid_mask(dataset, "Nepal")
    nepal_magnitude = np.asarray(dataset.ivt_magnitude)[
        nepal_mask & np.isfinite(dataset.ivt_magnitude)
    ]
    labels = ["Regional", "Nepal"]
    means = [
        float(np.mean(regional_magnitude)) if regional_magnitude.size else np.nan,
        float(np.mean(nepal_magnitude)) if nepal_magnitude.size else np.nan,
    ]
    fig, ax = plt.subplots(figsize=(7, 3.2), facecolor="#07111f")
    ax.set_facecolor("#0d1d30")
    bars = ax.bar(labels, means, color=["#4aa6bd", "#55d2c9"], width=0.55)
    ax.bar_label(bars, fmt="%.2f", color="#eafcff", padding=4)
    ax.set_ylabel("Mean IVT (kg m⁻¹ s⁻¹)", color="#b7c7d0")
    ax.tick_params(colors="#91a9b7")
    for spine in ax.spines.values():
        spine.set_edgecolor("#17324a")
    st.pyplot(fig, clear_figure=True)

available_optional = [
    name for name in IVT_OPTIONAL_VARIABLES if name in ds.data_vars
]
if available_optional:
    st.markdown("### Bottom-layer diagnostics")
    bottom_name = "bottom_ivt_magnitude"
    if bottom_name in ds.data_vars:
        bottom = np.asarray(ds[bottom_name].values)
        st.metric("Mean bottom magnitude", f"{np.nanmean(bottom):.2f}")
else:
    st.info(
        "Bottom-layer IVT diagnostics are unavailable in the current processed "
        "dataset."
    )

st.markdown("### Dataset metadata")
metadata_left, metadata_right = st.columns(2)
with metadata_left:
    st.write(f"**Source:** {ds.attrs.get('source', 'Not provided')}")
    st.write(f"**Timestamp:** {dataset.timestamp} UTC")
    st.write(f"**Integration top:** {ds.attrs.get('integration_top', 'Not provided')}")
    st.write(
        f"**Grid:** {dataset.ivt_magnitude.shape[0]} × "
        f"{dataset.ivt_magnitude.shape[1]}"
    )
with metadata_right:
    st.write(
        "**Coverage:** "
        f"{float(dataset.longitude.min()):.2f}°E–"
        f"{float(dataset.longitude.max()):.2f}°E, "
        f"{float(dataset.latitude.min()):.2f}°N–"
        f"{float(dataset.latitude.max()):.2f}°N"
    )
    st.write("**Resolution:** 0.25° from the coordinate spacing")
    st.write("**Variables:** ivt_u, ivt_v, ivt_magnitude")
    st.write("**Unit:** kg m⁻¹ s⁻¹")
