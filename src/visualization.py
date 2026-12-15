import io

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt


def create_ivt_map(
    dataset,
    scope: str,
    national,
    provinces,
    districts,
    show_provinces: bool,
    show_districts: bool,
    show_local: bool,
    show_national: bool,
    local,
    vector_density: int,
    selected_location=None,
):
    projection = ccrs.PlateCarree()
    fig = plt.figure(figsize=(13, 8), facecolor="#07111f")
    ax = plt.axes(projection=projection)
    ax.set_facecolor("#07111f")

    if scope == "Regional":
        ax.set_extent([40, 105, 5, 40], crs=projection)
    else:
        west, south, east, north = national.total_bounds
        ax.set_extent(
            [west - 1.5, east + 1.5, south - 1.5, north + 1.5],
            crs=projection,
        )

    mesh = ax.pcolormesh(
        dataset.longitude,
        dataset.latitude,
        dataset.ivt_magnitude,
        transform=projection,
        cmap="turbo",
        shading="auto",
        zorder=1,
    )

    ax.add_feature(
        cfeature.COASTLINE.with_scale("50m"),
        linewidth=0.7,
        edgecolor="#9ab5c4",
        zorder=2,
    )
    ax.add_feature(
        cfeature.BORDERS.with_scale("50m"),
        linewidth=0.55,
        edgecolor="#75909c",
        linestyle=":",
        zorder=2,
    )

    if show_districts:
        ax.add_geometries(
            list(districts.geometry),
            crs=projection,
            facecolor="none",
            edgecolor="#697d86",
            linewidth=0.28,
            zorder=4,
        )
    if show_local:
        ax.add_geometries(
            list(local.geometry),
            crs=projection,
            facecolor="none",
            edgecolor="#52666e",
            linewidth=0.12,
            zorder=3,
        )
    if show_provinces:
        ax.add_geometries(
            list(provinces.geometry),
            crs=projection,
            facecolor="none",
            edgecolor="#d7edf3",
            linewidth=0.75,
            zorder=5,
        )
    if show_national:
        ax.add_geometries(
            list(national.geometry),
            crs=projection,
            facecolor="none",
            edgecolor="#e8f8fb",
            linewidth=1.45,
            zorder=6,
        )

    step = max(1, int(vector_density))
    ax.quiver(
        dataset.longitude[::step],
        dataset.latitude[::step],
        dataset.ivt_u[::step, ::step],
        dataset.ivt_v[::step, ::step],
        transform=projection,
        color="#f4fbff",
        scale=6000,
        width=0.0013,
        headwidth=3.5,
        zorder=7,
    )

    if selected_location is not None:
        latitude, longitude = selected_location
        ax.scatter(
            [longitude],
            [latitude],
            transform=projection,
            s=80,
            facecolor="#ffce73",
            edgecolor="#1a1a1a",
            linewidth=1.2,
            zorder=8,
        )

    gl = ax.gridlines(
        crs=projection,
        draw_labels=True,
        linewidth=0.35,
        color="#718897",
        alpha=0.38,
        linestyle=":",
    )
    gl.top_labels = False
    gl.right_labels = False
    gl.xlabel_style = {"size": 8, "color": "#b7c7d0"}
    gl.ylabel_style = {"size": 8, "color": "#b7c7d0"}

    ax.set_title(
        "Integrated Vapor Transport",
        loc="left",
        color="#eafcff",
        fontsize=16,
        fontweight="bold",
        pad=12,
    )
    ax.text(
        0.0,
        -0.09,
        f"{dataset.timestamp} UTC  |  300 hPa to surface  |  ERA5",
        transform=ax.transAxes,
        fontsize=8,
        color="#9cb1bd",
    )

    colorbar = fig.colorbar(mesh, ax=ax, shrink=0.68, pad=0.025)
    colorbar.set_label(
        "IVT magnitude (kg m⁻¹ s⁻¹)",
        color="#dcebf1",
        fontsize=9,
    )
    colorbar.ax.yaxis.set_tick_params(
        color="#dcebf1",
        labelcolor="#dcebf1",
    )

    plt.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=170, bbox_inches="tight")
    plt.close(fig)
    buffer.seek(0)
    return buffer
