"""Pad reference images to one aspect ratio, for models that share one canvas."""
from __future__ import annotations


def padded_size(width: int, height: int, target_width: int, target_height: int) -> tuple[int, int]:
    """Smallest canvas with the target's aspect ratio that holds width x height."""
    return (
        max(width, round(height * target_width / target_height)),
        max(height, round(width * target_height / target_width)),
    )


def pad_to_shape(image, target):
    """Centre an IMAGE batch (B, H, W, C) on white, matching target's aspect ratio.

    The picture is never scaled here, so the model's own resize stays the only one.
    """
    height, width = image.shape[1:3]
    canvas_width, canvas_height = padded_size(width, height, target.shape[2], target.shape[1])
    if (canvas_width, canvas_height) == (width, height):
        return image
    top, left = (canvas_height - height) // 2, (canvas_width - width) // 2
    canvas = image.new_ones((image.shape[0], canvas_height, canvas_width, image.shape[3]))
    canvas[:, top:top + height, left:left + width] = image
    return canvas
