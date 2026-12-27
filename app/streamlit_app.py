
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import rasterio
import streamlit as st
import tensorflow as tf
from huggingface_hub import hf_hub_download

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from segmentation.inference import predict_mask


REPO_ID = "ChinmayDeo2004/solar-potential-estimation-models"

MODELS = {
    "U-Net": "unet.keras",
    "U-Net++": "unetpp.keras",
}


st.set_page_config(
    page_title="Solar Potential Estimation",
    page_icon="☀️",
    layout="wide",
)

st.title("Solar Potential Estimation")

st.write(
    "Upload a GeoTIFF satellite image to identify rooftops "
    "using deep learning-based semantic segmentation."
)


@st.cache_resource(show_spinner=False)
def load_model(architecture):
    model_file = hf_hub_download(
        repo_id=REPO_ID,
        filename=MODELS[architecture],
        repo_type="model",
    )

    return tf.keras.models.load_model(
        model_file,
        compile=False,
    )


col1, col2 = st.columns(2)

with col1:
    architecture = st.selectbox(
        "Segmentation architecture",
        list(MODELS.keys()),
    )

with col2:
    threshold = st.slider(
        "Segmentation threshold",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.05,
    )

image = st.file_uploader(
    "Upload satellite imagery (GeoTIFF)",
    type=("tif", "tiff"),
)

if image is not None:
    st.info(f"Uploaded: {image.name}")

    if st.button(
        "Segment rooftops",
        type="primary",
    ):
        try:
            with TemporaryDirectory() as directory:
                input_path = Path(directory) / Path(image.name).name
                output_path = Path(directory) / "mask.tif"

                input_path.write_bytes(image.getvalue())

                # Validate input GeoTIFF.
                with rasterio.open(input_path) as source:
                    if source.count < 3:
                        raise ValueError(
                            "Input image must contain at least 3 bands."
                        )

                    if source.width == 0 or source.height == 0:
                        raise ValueError("Input image is empty.")

                    original = source.read([1, 2, 3])
                    original = original.transpose(1, 2, 0)

                # Load selected model.
                with st.spinner(
                    f"Loading {architecture} model..."
                ):
                    model = load_model(architecture)

                # Run tiled segmentation.
                with st.spinner(
                    "Processing satellite imagery..."
                ):
                    mask = predict_mask(
                        model,
                        input_path,
                        output_path,
                        threshold=threshold,
                    )

                st.success("Segmentation completed!")

                st.subheader("Results")

                result_col1, result_col2 = st.columns(2)

                with result_col1:
                    st.image(
                        original,
                        caption="Original satellite image",
                        clamp=True,
                    )

                with result_col2:
                    st.image(
                        (mask * 255).astype(np.uint8),
                        caption=f"{architecture} rooftop mask",
                        clamp=True,
                    )

                st.download_button(
                    "Download GeoTIFF mask",
                    data=output_path.read_bytes(),
                    file_name="rooftop_mask.tif",
                    mime="image/tiff",
                )

        except Exception as error:
            st.error(f"Segmentation failed: {error}")
            st.exception(error)
