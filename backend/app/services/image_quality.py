"""Upload validation, real pixel-level image quality checks, and preprocessing.

Checks:
- Format (JPEG/PNG/WebP/HEIC via magic bytes)
- Size limit (`max_upload_mb`)
- Dimensions (minimum & recommended resolution)
- Pixel-level darkness (mean luminance), overexposure ratio, and sharpness (edge variance)
  via Pillow when decodable (gracefully falls back for HEIC/minimal headers).
"""

from __future__ import annotations

import io
import struct
from dataclasses import dataclass, field
from typing import Literal

SUPPORTED_FORMATS = frozenset({"jpeg", "png", "webp", "heic"})


@dataclass(frozen=True)
class ImageQualityReport:
    """Result of pre-inference image validation and optional pixel analysis."""

    status: Literal["pass", "warning", "reject"]
    detected_format: str | None
    size_bytes: int
    width_px: int | None = None
    height_px: int | None = None
    mean_brightness: float | None = None
    overexposed_ratio: float | None = None
    sharpness_score: float | None = None
    issues: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def is_usable(self) -> bool:
        return self.status in {"pass", "warning"}


def detect_image_format(data: bytes) -> str | None:
    """Detect supported image format from magic bytes."""
    if len(data) < 12:
        return None
    if data[:3] == b"\xff\xd8\xff":
        return "jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data[4:8] == b"ftyp" and data[8:12] in {b"heic", b"heix", b"hevc", b"mif1", b"msf1"}:
        return "heic"
    return None


def _parse_png_size(data: bytes) -> tuple[int, int] | None:
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return (int(w), int(h))
    return None


def _parse_jpeg_size(data: bytes) -> tuple[int, int] | None:
    idx = 2
    length = len(data)
    while idx + 9 < length:
        if data[idx] != 0xFF:
            idx += 1
            continue
        marker = data[idx + 1]
        if marker in {0xC0, 0xC1, 0xC2}:
            h, w = struct.unpack(">HH", data[idx + 5 : idx + 9])
            return (int(w), int(h))
        if idx + 4 >= length:
            break
        seg_len = struct.unpack(">H", data[idx + 2 : idx + 4])[0]
        if seg_len < 2:
            break
        idx += 2 + seg_len
    return None


def _analyze_pixels_with_pillow(
    data: bytes,
) -> tuple[tuple[int, int], float, float, float] | None:
    """Return ((w, h), mean_brightness, overexposed_ratio, sharpness_score) or None."""
    try:
        from PIL import Image, ImageFilter, ImageStat

        with Image.open(io.BytesIO(data)) as img:
            width, height = img.size
            gray = img.convert("L")
            # Downsample large images solely for fast quality metrics
            sample = gray.copy()
            sample.thumbnail((512, 512))
            mean_brightness = float(ImageStat.Stat(sample).mean[0])
            hist = sample.histogram()
            total_pixels = max(1, sum(hist))
            overexposed_ratio = sum(hist[245:]) / total_pixels
            edges = sample.filter(ImageFilter.FIND_EDGES)
            sharpness_score = float(ImageStat.Stat(edges).var[0])
            return (width, height), mean_brightness, overexposed_ratio, sharpness_score
    except Exception:
        return None


def preprocess_meal_image(
    data: bytes,
    *,
    max_side_px: int = 1280,
    rotate_degrees: int = 0,
    jpeg_quality: int = 85,
) -> bytes:
    """Normalize meal photo (EXIF orientation, optional rotation, resize, JPEG compression)."""
    from PIL import Image, ImageOps

    with Image.open(io.BytesIO(data)) as img:
        normalized = ImageOps.exif_transpose(img)
        if rotate_degrees % 360 != 0:
            normalized = normalized.rotate(-rotate_degrees, expand=True)
        normalized = normalized.convert("RGB")
        normalized.thumbnail((max_side_px, max_side_px))
        buf = io.BytesIO()
        normalized.save(buf, format="JPEG", quality=jpeg_quality, optimize=True)
        return buf.getvalue()


def inspect_image_quality(
    data: bytes,
    *,
    max_upload_mb: int = 10,
    min_dimension_px: int = 320,
    recommended_dimension_px: int = 640,
    dark_threshold: float = 45.0,
    overexposed_threshold: float = 0.35,
    blur_variance_threshold: float = 120.0,
) -> ImageQualityReport:
    """Validate uploaded meal photograph bytes and return an honest quality report."""
    size_bytes = len(data)
    max_bytes = max_upload_mb * 1024 * 1024
    issues: list[str] = []
    warnings: list[str] = []

    if size_bytes == 0:
        return ImageQualityReport(
            status="reject",
            detected_format=None,
            size_bytes=0,
            issues=["Empty image file."],
        )

    fmt = detect_image_format(data)
    if fmt not in SUPPORTED_FORMATS:
        return ImageQualityReport(
            status="reject",
            detected_format=fmt,
            size_bytes=size_bytes,
            issues=["Unsupported image format. Supported: JPEG, PNG, WebP, HEIC."],
        )

    if size_bytes > max_bytes:
        issues.append(f"Image exceeds max upload size ({max_upload_mb} MB).")

    mean_brightness: float | None = None
    overexposed_ratio: float | None = None
    sharpness_score: float | None = None
    dims: tuple[int, int] | None = None

    pixel_info = _analyze_pixels_with_pillow(data) if fmt != "heic" else None
    if pixel_info is not None:
        dims, mean_brightness, overexposed_ratio, sharpness_score = pixel_info
        if mean_brightness < dark_threshold:
            warnings.append(
                f"Ảnh quá tối / thiếu sáng (độ sáng TB {mean_brightness:.0f}/255). "
                "Nên bật flash hoặc chụp ở nơi đủ sáng."
            )
        if overexposed_ratio > overexposed_threshold:
            warnings.append(
                f"Ảnh bị cháy sáng mạnh ({overexposed_ratio * 100:.0f}% vùng sáng gắt). "
                "Nên tránh ánh đèn chiếu thẳng vào đĩa."
            )
        if sharpness_score < blur_variance_threshold:
            warnings.append(
                f"Ảnh có dấu hiệu bị mờ (chỉ số nét {sharpness_score:.0f}). "
                "Giữ chắc máy để AI nhận diện chính xác hơn."
            )
    else:
        if fmt == "png":
            dims = _parse_png_size(data)
        elif fmt == "jpeg":
            dims = _parse_jpeg_size(data)

    width_px, height_px = dims if dims else (None, None)
    if width_px is not None and height_px is not None:
        if min(width_px, height_px) < min_dimension_px:
            warnings.append(
                f"Độ phân giải ảnh thấp ({width_px}x{height_px}). Nên chụp gần hơn để rõ món ăn."
            )
        elif min(width_px, height_px) < recommended_dimension_px:
            warnings.append(
                f"Ảnh hơi nhỏ ({width_px}x{height_px}); ước lượng khẩu phần có thể kém chính xác."
            )
    elif fmt in {"webp", "heic"}:
        warnings.append("Chưa đọc được kích thước ảnh trực tiếp; sẽ chuyển đổi khi phân tích.")

    if size_bytes < 5 * 1024 and pixel_info is None:
        warnings.append("Dung lượng ảnh rất nhỏ — có thể bị mờ hoặc nén quá mức.")

    status: Literal["pass", "warning", "reject"]
    if issues:
        status = "reject"
    elif warnings:
        status = "warning"
    else:
        status = "pass"

    return ImageQualityReport(
        status=status,
        detected_format=fmt,
        size_bytes=size_bytes,
        width_px=width_px,
        height_px=height_px,
        mean_brightness=round(mean_brightness, 1) if mean_brightness is not None else None,
        overexposed_ratio=(round(overexposed_ratio, 3) if overexposed_ratio is not None else None),
        sharpness_score=round(sharpness_score, 1) if sharpness_score is not None else None,
        issues=issues,
        warnings=warnings,
    )
