import io
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Optional

from src.constants import DPI_HEIGHT_RATIO, SAFE_AREA_SCALE, ImageResizeMethods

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
    Shrink the image within its original dimensions and fill the gap around it by mirroring its edges.
    """

    from PIL import ImageOps

    width, height = round(img.width * SAFE_AREA_SCALE), round(img.height * SAFE_AREA_SCALE)
    left, top = (img.width - width) // 2, (img.height - height) // 2
    card = img.resize((width, height), resize_alg.value)
    canvas = img.copy()
    for column in (-1, 0, 1):
        for row in (-1, 0, 1):
            tile = ImageOps.mirror(card) if column else card
            tile = ImageOps.flip(tile) if row else tile
            canvas.paste(tile, (left + column * width, top + row * height))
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
