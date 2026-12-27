from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO
import hashlib
import json
import sys

import matplotlib.pyplot as plt
import numpy as np
import rasterio
import streamlit as st
from huggingface_hub import hf_hub_download
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from segmentation.inference import predict_mask
from geospatial.polygonize import mask_to_polygons
from solar.irradiance import annual_poa_irradiance
from solar.potential import annual_energy_kwh


HF_REPO_ID = "ChinmayDeo2004/solar-potential-estimation-models"

MODEL_FILES = {
    "U-Net": "unet.keras",
    "U-Net++": "unetpp.keras",
}

PAPER_CITATION = (
    'C. Deo and M. Singh, "Comparative Analysis of U-Net and U-Net++ '
    'for Rooftop Segmentation in Solar Potential Estimation," '
    '2025 IEEE International Conference on Intelligent Signal '
    'Processing and Effective Communication Technologies (INSPECT), '
    'Gwalior, India, 2025, pp. 1-5, '
    'doi: 10.1109/INSPECT67393.2025.11350341.'
)

PAPER_URL = "https://doi.org/10.1109/INSPECT67393.2025.11350341"


# ================================================================
# PAGE CONFIGURATION AND SESSION STATE
# ================================================================

st.set_page_config(
    page_title="Rooftop Solar Potential Estimation",
    page_icon="☀️",
    layout="wide",
)

if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = None

if "uploaded_digest" not in st.session_state:
    st.session_state.uploaded_digest = None


st.title("Rooftop Solar Potential Estimation")

st.write(
    "Upload a georeferenced RGB GeoTIFF to identify rooftops, "
    "calculate the total rooftop area, estimate annual clear-sky "
    "irradiance, and visualise the spatial distribution of solar potential."
)


# ================================================================
# SIDEBAR
# ================================================================

with st.sidebar:

    st.header("Model and solar assumptions")

    architecture = st.selectbox(
        "Segmentation model",
        list(MODEL_FILES),
    )

    threshold = st.slider(
        "Segmentation threshold",
        0.05,
        0.95,
        0.50,
        0.05,
        format="%.2f",
    )

    efficiency = st.number_input(
        "PV module efficiency (%)",
        min_value=1.0,
        max_value=35.0,
        value=18.0,
        step=0.5,
        format="%.2f",
    )

    tilt = st.number_input(
        "Panel tilt (degrees)",
        min_value=0.0,
        max_value=90.0,
        value=30.0,
        step=1.0,
        format="%.2f",
    )

    azimuth = st.number_input(
        "Panel azimuth (degrees from North)",
        min_value=0.0,
        max_value=360.0,
        value=180.0,
        step=1.0,
        format="%.2f",
    )

    year = st.number_input(
        "Clear-sky reference year",
        min_value=2000,
        max_value=2050,
        value=2023,
        step=1,
    )

    with st.expander("About these parameters"):

        st.markdown(
            """
            **Segmentation threshold**

            The model assigns a prediction score to each image pixel.
            The threshold determines which pixels are retained as rooftops.
            Lower values generally include more pixels, while higher values
            apply a stricter selection.

            **PV module efficiency**

            The assumed percentage of incident solar energy converted into
            electrical energy. The reference setting is 18%.

            **Panel tilt**

            The inclination of the panels relative to the horizontal plane.
            The reference setting is 30°.

            **Panel azimuth**

            The direction in which panels face, measured clockwise from
            geographic North: 0° North, 90° East, 180° South, 270° West.
            The reference setting is 180°.

            **Clear-sky reference year**

            The calendar year used to generate the annual clear-sky
            irradiance profile. The reference setting is 2023.

            ---

            **Reference paper**

            C. Deo and M. Singh, "Comparative Analysis of U-Net and U-Net++
            for Rooftop Segmentation in Solar Potential Estimation,"
            *2025 IEEE International Conference on Intelligent Signal
            Processing and Effective Communication Technologies (INSPECT)*,
            Gwalior, India, 2025, pp. 1–5.

            [Read the paper on IEEE Xplore](https://doi.org/10.1109/INSPECT67393.2025.11350341)

            The default solar assumptions reproduce the reference
            configuration used in the paper.
            """
        )


# ================================================================
# MODEL LOADING
# ================================================================

@st.cache_resource(show_spinner="Downloading and loading model...")
def load_model(model_name):

    model_path = hf_hub_download(
        repo_id=HF_REPO_ID,
        filename=MODEL_FILES[model_name],
        repo_type="model",
    )

    import tensorflow as tf

    return tf.keras.models.load_model(
        model_path,
        compile=False,
    )


# ================================================================
# IMAGE DISPLAY AND FIGURE EXPORT
# ================================================================

def image_for_display(path):

    with rasterio.open(path) as src:

        rgb = (
            src.read([1, 2, 3])
            .transpose(1, 2, 0)
            .astype(np.float32)
        )

    channels = []

    for band in range(3):

        channel = rgb[..., band]

        lo, hi = np.nanpercentile(channel, [2, 98])

        if hi <= lo:

            channels.append(
                np.zeros_like(channel, dtype=np.float32)
            )

        else:

            channels.append(
                np.clip((channel - lo) / (hi - lo), 0, 1)
            )

    return np.stack(channels, axis=-1)


def figure_to_png(fig, dpi=300):

    buffer = BytesIO()

    fig.savefig(
        buffer,
        format="png",
        dpi=dpi,
        bbox_inches="tight",
    )

    buffer.seek(0)

    return buffer.getvalue()


# ================================================================
# OVERALL SOLAR-POTENTIAL HEATMAP
# ================================================================

def create_heatmap(rooftops):

    fig, ax = plt.subplots(figsize=(13, 10))

    rooftops.plot(
        column="energy_kWh",
        ax=ax,
        cmap="YlOrRd",
        legend=True,
        legend_kwds={
            "label": "Estimated annual energy (kWh/year)"
        },
        edgecolor="black",
        linewidth=0.15,
    )

    ax.set_title(
        "Rooftop Solar Potential",
        fontsize=15,
    )

    ax.set_xlabel("Easting / longitude")
    ax.set_ylabel("Northing / latitude")

    ax.set_aspect(
        "equal",
        adjustable="datalim",
    )

    fig.tight_layout()

    return fig


# ================================================================
# INPUT
# ================================================================

uploaded = st.file_uploader(
    "Satellite image (RGB GeoTIFF)",
    type=["tif", "tiff"],
)

uploaded_bytes = (
    uploaded.getvalue()
    if uploaded is not None
    else None
)

current_digest = (
    hashlib.sha256(uploaded_bytes).hexdigest()
    if uploaded_bytes is not None
    else None
)


# A different upload invalidates previous results.

if current_digest != st.session_state.uploaded_digest:

    st.session_state.uploaded_digest = current_digest
    st.session_state.analysis_results = None


# ================================================================
# ANALYSIS
# ================================================================

if uploaded is None:

    st.info("Upload an RGB GeoTIFF to begin.")

else:

    st.caption(
        f"Uploaded file: {uploaded.name}"
    )

    if st.button(
        "Run complete solar-potential analysis",
        type="primary",
    ):

        st.session_state.analysis_results = None

        with st.spinner(
            "Running the complete solar-potential analysis..."
        ):

            try:

                with TemporaryDirectory() as tmp:

                    tmp = Path(tmp)

                    input_path = tmp / "input.tif"
                    mask_path = tmp / "rooftop_mask.tif"

                    input_path.write_bytes(uploaded_bytes)

                    # ------------------------------------------------
                    # RASTER VALIDATION AND IMAGE CENTRE
                    # ------------------------------------------------

                    with rasterio.open(input_path) as src:

                        if src.count < 3:

                            raise ValueError(
                                "The input GeoTIFF must contain at least "
                                "three bands (RGB)."
                            )

                        if src.crs is None:

                            raise ValueError(
                                "The input GeoTIFF has no CRS. "
                                "A georeferenced CRS is required."
                            )

                        if src.width < 1 or src.height < 1:

                            raise ValueError(
                                "The uploaded raster is empty."
                            )

                        raster_crs = src.crs
                        bounds = src.bounds

                        center_x = (
                            bounds.left + bounds.right
                        ) / 2

                        center_y = (
                            bounds.bottom + bounds.top
                        ) / 2

                        transformer = Transformer.from_crs(
                            raster_crs,
                            "EPSG:4326",
                            always_xy=True,
                        )

                        center_lon, center_lat = transformer.transform(
                            center_x,
                            center_y,
                        )

                    # ------------------------------------------------
                    # ROOFTOP SEGMENTATION
                    # ------------------------------------------------

                    model = load_model(architecture)

                    mask = predict_mask(
                        model,
                        input_path,
                        mask_path,
                        threshold=threshold,
                    )

                    # ------------------------------------------------
                    # POLYGON EXTRACTION AND AREA
                    # ------------------------------------------------

                    rooftops = mask_to_polygons(mask_path)

                    if rooftops.empty:

                        raise ValueError(
                            "No rooftops were detected. "
                            "Try a lower segmentation threshold."
                        )

                    utm_zone = int(
                        (center_lon + 180) / 6
                    ) + 1

                    utm_epsg = (
                        (32600 if center_lat >= 0 else 32700)
                        + utm_zone
                    )

                    rooftops_utm = rooftops.to_crs(
                        epsg=utm_epsg
                    )

                    rooftops["area_m2"] = (
                        rooftops_utm.geometry.area.to_numpy()
                    )

                    # ------------------------------------------------
                    # ANNUAL IRRADIANCE AND ENERGY
                    # ------------------------------------------------

                    annual_irrad = annual_poa_irradiance(
                        latitude=center_lat,
                        longitude=center_lon,
                        tilt=float(tilt),
                        azimuth=float(azimuth),
                        year=int(year),
                    )

                    rooftops["energy_kWh"] = annual_energy_kwh(
                        rooftops["area_m2"],
                        annual_irrad,
                        float(efficiency),
                    )

                    total_area = float(
                        rooftops["area_m2"].sum()
                    )

                    total_energy = float(
                        rooftops["energy_kWh"].sum()
                    )

                    # ------------------------------------------------
                    # PRESERVE OUTPUTS FOR STREAMLIT RERUNS
                    # ------------------------------------------------

                    rgb = image_for_display(input_path)

                    mask_image = (
                        np.asarray(mask)
                        .astype(np.uint8)
                        .copy()
                    )

                    mask_bytes = mask_path.read_bytes()

                    metadata = {

                        "model": architecture,

                        "model_repository": HF_REPO_ID,

                        "segmentation_threshold": float(threshold),

                        "pv_module_efficiency_percent": float(efficiency),

                        "panel_tilt_degrees": float(tilt),

                        "panel_azimuth_degrees_from_north": float(azimuth),

                        "clear_sky_reference_year": int(year),

                        "annual_poa_irradiance_kWh_m2_year": float(
                            annual_irrad
                        ),

                        "total_rooftop_area_m2": total_area,

                        "total_estimated_annual_energy_kWh": total_energy,

                        "number_of_rooftops": int(len(rooftops)),

                        "image_center_latitude": float(center_lat),

                        "image_center_longitude": float(center_lon),

                        "paper": PAPER_CITATION,

                        "paper_doi": PAPER_URL,

                        "energy_model": (
                            "Rooftop area x annual POA irradiance "
                            "x module efficiency"
                        ),

                        "limitations": [
                            "Shading is not modelled.",
                            "Roof obstacles are not modelled.",
                            "System losses are not modelled.",
                            "Detailed PV module placement is not modelled.",
                        ],
                    }

                    st.session_state.analysis_results = {

                        "rooftops": rooftops.copy(),

                        "rgb": rgb,

                        "mask": mask_image,

                        "mask_bytes": mask_bytes,

                        "metadata": metadata,

                        "annual_irrad": float(annual_irrad),

                        "total_area": total_area,

                        "total_energy": total_energy,

                        "center_lat": float(center_lat),

                        "center_lon": float(center_lon),

                        "architecture": architecture,

                        "threshold": float(threshold),
                    }

                st.success("Analysis complete.")

            except Exception as exc:

                st.session_state.analysis_results = None

                st.error(
                    f"Analysis failed: {exc}"
                )


# ================================================================
# RESULTS DISPLAY — AGGREGATE VIEW ONLY
# ================================================================

results = st.session_state.analysis_results

if results is not None:

    rooftops = results["rooftops"]

    st.divider()

    st.subheader("Analysis overview")

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Total rooftop area",
            f"{results['total_area']:,.2f} m²",
        )

        st.metric(
            "Number of rooftops detected",
            f"{len(rooftops):,}",
        )

    with col2:

        st.metric(
            "Annual POA irradiance",
            f"{results['annual_irrad']:,.2f} kWh/m²/year",
        )

        st.metric(
            "Estimated annual energy",
            f"{results['total_energy']:,.2f} kWh/year",
        )

    st.caption(
        f"Image centre: {results['center_lat']:.6f}° latitude, "
        f"{results['center_lon']:.6f}° longitude | "
        f"Model: {results['architecture']} | "
        f"Threshold: {results['threshold']:.2f}"
    )

    # ------------------------------------------------------------
    # SATELLITE IMAGE AND MASK
    # ------------------------------------------------------------

    image_col, mask_col = st.columns(2)

    with image_col:

        st.subheader("Satellite image")

        st.image(
            results["rgb"],
            use_container_width=True,
        )

    with mask_col:

        st.subheader("Predicted rooftop mask")

        st.image(
            results["mask"] * 255,
            clamp=True,
            use_container_width=True,
        )

    # ------------------------------------------------------------
    # OVERALL HEATMAP
    # ------------------------------------------------------------

    st.subheader("Rooftop solar-potential heatmap")

    heatmap_fig = create_heatmap(rooftops)

    st.pyplot(
        heatmap_fig,
        use_container_width=True,
    )

    heatmap_png = figure_to_png(
        heatmap_fig,
        dpi=300,
    )

    plt.close(heatmap_fig)

    # ------------------------------------------------------------
    # DOWNLOADS
    # ------------------------------------------------------------

    st.divider()

    st.subheader("Download results")

    metadata_json = json.dumps(
        results["metadata"],
        indent=4,
    ).encode("utf-8")

    download_col1, download_col2 = st.columns(2)

    with download_col1:

        st.download_button(
            "Download rooftop mask (GeoTIFF)",
            data=results["mask_bytes"],
            file_name="rooftop_mask.tif",
            mime="image/tiff",
        )

    with download_col2:

        st.download_button(
            "Download solar-potential heatmap (PNG)",
            data=heatmap_png,
            file_name="solar_potential_heatmap.png",
            mime="image/png",
        )

    st.download_button(
        "Download analysis metadata (JSON)",
        data=metadata_json,
        file_name="solar_analysis_metadata.json",
        mime="application/json",
    )
