
from pathlib import Path

import numpy as np
import rasterio


def predict_mask(
    model,
    image_path,
    output_path,
    threshold=0.5,
):
    with rasterio.open(image_path) as source:
        if source.count < 3:
            raise ValueError(
                "Input GeoTIFF must contain at least 3 bands."
            )

        image = (
            source.read([1, 2, 3])
            .transpose(1, 2, 0)
            .astype(np.float32)
            / 255.0
        )

        profile = source.profile.copy()

    prediction = model.predict(
        image[None, ...],
        verbose=0,
    )

    mask = (
        prediction[0, ..., 0] >= threshold
    ).astype(np.uint8)

    profile.update(
        count=1,
        dtype="uint8",
    )

    Path(output_path).parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with rasterio.open(output_path, "w", **profile) as target:
        target.write(mask, 1)

    return mask
