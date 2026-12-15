import streamlit as st


st.markdown(
    "<div style='color:#54d7d1;font-size:.8rem;letter-spacing:.14em'>नभ View</div>",
    unsafe_allow_html=True,
)
st.title("Methodology and limitations")

st.markdown(
    """
## What IVT measures

Integrated Vapor Transport describes the horizontal transport of atmospheric
water vapour through a vertical atmospheric column. It is not rainfall and
it does not, by itself, identify a moisture source or predict precipitation.

The zonal and meridional components are:

**IVT_u = (1/g) ∫ q u dp**  
**IVT_v = (1/g) ∫ q v dp**

The magnitude is:

**IVT = sqrt(IVT_u² + IVT_v²)**

Units are kg m⁻¹ s⁻¹.

## ERA5 variables and processing

The existing processing pipeline uses ERA5 pressure-level specific humidity,
zonal wind, meridional wind, and surface pressure. Pressure levels are
converted to pascals and integrated using trapezoidal integration.

The main application uses the processed `era5_ivt.nc` dataset. It does not
rerun the scientific calculation during Streamlit interactions.

## Existing limitations

- Integration is limited to 300 hPa and excludes the atmospheric column above 300 hPa.
- The bottom partial layer uses approximate extrapolation.
- Himalayan terrain and steep pressure gradients may not be fully resolved.
- Nepal statistics use grid-cell-centre masking and are not area-weighted.
- A single timestamp cannot establish seasonal patterns or rainfall relationships.
- IVT direction alone should not be interpreted as a moisture source attribution.

## Masking

Regional statistics use all finite grid cells in the loaded regional domain.
Nepal statistics use grid-cell centres covered by the national boundary.
This is an approximate area diagnostic and should not be interpreted as a
district or municipal observation.
"""
)
