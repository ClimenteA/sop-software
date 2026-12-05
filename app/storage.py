import base64
import re
import shutil
import uuid
from pathlib import Path

from PIL import Image

from app.config import settings
from app.logging import log

ALLOWED_EXTENSIONS = (".jpeg", ".jpg", ".png")


def save_file(file, filename: str) -> str:
    save_path = settings.storage_path / filename
    save_path.parent.mkdir(parents=True, exist_ok=True)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file, buffer)
    return str(save_path)


def shrink_image(imgpath: str) -> str:
    image = Image.open(imgpath)
    target_size = 500 * 1024  # 500 KB

    initial_image_size = Path(imgpath).stat().st_size
    if initial_image_size <= target_size:
        return imgpath

    for quality in range(90, 10, -10):
        image.save(imgpath, optimize=True, quality=quality)
        current_image_size = Path(imgpath).stat().st_size

        if (
            current_image_size <= target_size
            or current_image_size == initial_image_size
        ):
            break

        initial_image_size = current_image_size
        log.info(
            f"Image still too big: {current_image_size} bytes "
            f"(target {target_size}), quality {quality}"
        )

    return imgpath


def get_image_extension(img) -> str | None:
    if isinstance(img, str):
        extension = re.search(r"data:image/(.*);base64", img)
        if extension:
            ext = "." + extension.group(1)
            if ext in ALLOWED_EXTENSIONS:
                return ext
        return None

    filename = getattr(img, "filename", None)
    if not filename:
        return None
    for ext in ALLOWED_EXTENSIONS:
        if filename.endswith(ext):
            return ext
    return None


def save_image(img, folder: str) -> str | None:
    extension = get_image_extension(img)
    if not extension:
        return None

    folder_path = settings.storage_path / folder
    folder_path.mkdir(parents=True, exist_ok=True)
    image_path = folder_path / f"{uuid.uuid4()}{extension}"

    try:
        if isinstance(img, str):
            match = re.search(r"data:image/.*;base64,(.*)", img)
            if not match:
                return None
            data = match.group(1)
            image_path.write_bytes(base64.b64decode(data + "=" * (-len(data) % 4)))
        else:
            with open(image_path, "wb") as buffer:
                shutil.copyfileobj(img.file, buffer)

        return shrink_image(str(image_path))
    except Exception as err:  # noqa: BLE001 - reject malformed uploads gracefully
        log.exception(err)
        image_path.unlink(missing_ok=True)
        return None
