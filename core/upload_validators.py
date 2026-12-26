"""Server-side image upload validation and sanitization."""

import io
import logging
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from PIL import Image, UnidentifiedImageError

logger = logging.getLogger("connectsphere")

ALLOWED_IMAGE_FORMATS = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp",
    "GIF": ".gif",
}
ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/gif",
}
MAX_IMAGE_WIDTH = 4096
MAX_IMAGE_HEIGHT = 4096
MAX_IMAGE_PIXELS = MAX_IMAGE_WIDTH * MAX_IMAGE_HEIGHT

Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS


def validate_and_sanitize_image(uploaded_file) -> ContentFile:
    """Validate uploaded file size, content type, decoded image data, and dimensions.

    Returns a new ContentFile with a safe UUID filename and re-encoded image bytes
    for static formats (stripping EXIF/embedded metadata).
    """
    if uploaded_file is None:
        raise ValidationError("No image file provided.")

    max_bytes = getattr(settings, "MAX_UPLOAD_IMAGE_BYTES", 5 * 1024 * 1024)
    if uploaded_file.size is None or uploaded_file.size <= 0:
        raise ValidationError("Uploaded image file is empty.")
    if uploaded_file.size > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise ValidationError(f"Image size must not exceed {max_mb} MB.")

    content_type = getattr(uploaded_file, "content_type", None)
    if content_type and content_type.lower() not in ALLOWED_MIME_TYPES:
        raise ValidationError("Unsupported image type. Allowed types: JPEG, PNG, WEBP, GIF.")

    try:
        uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            img_format = (img.format or "").upper()
            if img_format not in ALLOWED_IMAGE_FORMATS:
                raise ValidationError(
                    "Unsupported image format. Allowed formats: JPEG, PNG, WEBP, GIF."
                )
            img.verify()

        uploaded_file.seek(0)
        with Image.open(uploaded_file) as img:
            img.load()
            width, height = img.size
            if width < 1 or height < 1 or width > MAX_IMAGE_WIDTH or height > MAX_IMAGE_HEIGHT:
                raise ValidationError(
                    f"Image dimensions must be between 1x1 and {MAX_IMAGE_WIDTH}x{MAX_IMAGE_HEIGHT} pixels."
                )

            ext = ALLOWED_IMAGE_FORMATS[img_format]
            safe_name = f"{uuid.uuid4().hex}{ext}"

            if img_format == "GIF":
                uploaded_file.seek(0)
                return ContentFile(uploaded_file.read(), name=safe_name)

            output = io.BytesIO()
            save_kwargs = {}
            if img_format == "JPEG":
                if img.mode not in ("RGB", "L"):
                    img = img.convert("RGB")
                save_kwargs = {"quality": 88, "optimize": True}
            elif img_format == "WEBP":
                if img.mode not in ("RGB", "RGBA"):
                    img = img.convert("RGBA")
                save_kwargs = {"quality": 88}
            elif img_format == "PNG":
                save_kwargs = {"optimize": True}

            img.save(output, format=img_format, **save_kwargs)
            return ContentFile(output.getvalue(), name=safe_name)
    except ValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as exc:
        raise ValidationError("Invalid or corrupted image file.") from exc
