
from pathlib import Path

import numpy as np
import rasterio


PATCH_SIZE = 256


def predict_mask(
    model,
    image_path,
    output_path,
    threshold=0.5,
    batch_size=8,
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

    height, width, _ = image.shape

    # Pad dimensions to multiples of 256.
    pad_h = (-height) % PATCH_SIZE
    pad_w = (-width) % PATCH_SIZE

    padded_image = np.pad(
        image,
        ((0, pad_h), (0, pad_w), (0, 0)),
        mode="edge",
    )

    padded_h, padded_w, _ = padded_image.shape

    # Generate tile coordinates.
    coordinates = [
        (y, x)
        for y in range(0, padded_h, PATCH_SIZE)
        for x in range(0, padded_w, PATCH_SIZE)
    ]

    mask = np.zeros(
        (padded_h, padded_w),
        dtype=np.uint8,
    )

    # Predict tiles in batches.
    for start in range(0, len(coordinates), batch_size):
        batch_coordinates = coordinates[
            start:start + batch_size
        ]

        batch = np.stack([
            padded_image[
                y:y + PATCH_SIZE,
                x:x + PATCH_SIZE,
                :
            ]
            for y, x in batch_coordinates
        ])

        predictions = model.predict(
            batch,
            verbose=0,
        )

        for i, (y, x) in enumerate(batch_coordinates):
            mask[
                y:y + PATCH_SIZE,
                x:x + PATCH_SIZE
            ] = (
                predictions[i, ..., 0] >= threshold
            ).astype(np.uint8)

    # Remove padding.
    mask = mask[:height, :width]

    # Preserve geospatial metadata.
    profile.update(
        count=1,
        dtype="uint8",
        photometric="minisblack",
    )

    Path(output_path).parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with rasterio.open(output_path, "w", **profile) as target:
        target.write(mask, 1)

    return mask
