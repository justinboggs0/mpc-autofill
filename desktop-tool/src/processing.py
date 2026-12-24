import io
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Optional

from src.constants import (
    BLEED_EDGE_INCHES,
    DPI_HEIGHT_RATIO,
    SAFE_AREA_SCALE,
    ImageResizeMethods,
)

if TYPE_CHECKING:
    from PIL import Image


@dataclass
class ImagePostProcessingConfig:
    max_dpi: Optional[int]  # images are not downscaled if this is `None`
    downscale_alg: ImageResizeMethods
    fit_to_safe_area: bool = False
    # jpeg: bool


def calculate_dpi(img: "Image") -> int:
    return 10 * round(int(img.height) * DPI_HEIGHT_RATIO / 10)


def fit_image_to_safe_area(img: "Image", resize_alg: ImageResizeMethods) -> "Image":
    """
    Shrink the image within its original dimensions and fill the gap around it by stretching the image's own edges.
    Only artwork in the bleed is stretched, so the printed card isn't distorted.
    """

    bleed = round(BLEED_EDGE_INCHES * calculate_dpi(img))

    def get_spans(length: int) -> list[tuple[tuple[float, float], tuple[int, int]]]:
        gap = length * (1 - SAFE_AREA_SCALE) / 2
        edge = (bleed - gap) / SAFE_AREA_SCALE
        return [
            ((0, edge), (0, bleed)),
            ((edge, length - edge), (bleed, length - bleed)),
            ((length - edge, length), (length - bleed, length)),
        ]

    canvas = img.copy()
    for (source_left, source_right), (left, right) in get_spans(img.width):
        for (source_top, source_bottom), (top, bottom) in get_spans(img.height):
            region = img.resize(
                (right - left, bottom - top),
                resize_alg.value,
                box=(source_left, source_top, source_right, source_bottom),
            )
            canvas.paste(region, (left, top))
    return canvas


def get_save_options(img: "Image", config: ImagePostProcessingConfig) -> dict[str, Any]:
    if not config.fit_to_safe_area:
        return {}
    dpi = calculate_dpi(img)
    return {"dpi": (dpi, dpi), "quality": 95, "icc_profile": img.info.get("icc_profile")}


def post_process_image(raw_image: bytes, config: ImagePostProcessingConfig) -> "Image":
    from PIL import Image

    img = Image.open(io.BytesIO(raw_image))

    # downscale the image to `max_dpi`
    img_dpi = calculate_dpi(img)
    if config.max_dpi is not None and img_dpi > config.max_dpi:
        new_height = round((config.max_dpi / img_dpi) * img.height)
        new_width = round((config.max_dpi / img_dpi) * img.width)
        img = img.resize((new_width, new_height), config.downscale_alg.value)

    if config.fit_to_safe_area:
        img = fit_image_to_safe_area(img=img, resize_alg=config.downscale_alg)

    return img
