"""Modular portion estimation strategies (Master Prompt Section 6.4).

Supports 6 explicit strategies:
1. Food-Specific Serving Prior
2. Reference Object Calibration
3. Segmentation-Based Area Estimation (requires calibrated scale)
4. Monocular Depth Estimation (marked non-metric unless calibrated)
5. Multi-Angle Estimation
6. User-Assisted Estimation (highest priority)
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Literal

Uncertainty = Literal["low", "medium", "high"]

_DEFAULT_SERVING_PRIORS: dict[str, tuple[float, float, float]] = {
    "nước dùng mì quảng": (90.0, 60.0, 130.0),
    "nước dùng phở": (250.0, 180.0, 320.0),
    "nước dùng": (200.0, 140.0, 280.0),
    "mì quảng": (400.0, 320.0, 500.0),
    "mỳ quảng": (400.0, 320.0, 500.0),
    "mì xào": (280.0, 210.0, 360.0),
    "mì ăn liền": (300.0, 230.0, 380.0),
    "cao lầu": (380.0, 300.0, 470.0),
    "bánh tráng cuốn thịt heo": (240.0, 180.0, 320.0),
    "bánh tráng nướng": (25.0, 15.0, 40.0),
    "bánh tráng trộn": (180.0, 130.0, 250.0),
    "bánh bèo": (180.0, 130.0, 250.0),
    "bánh bột lọc": (140.0, 100.0, 200.0),
    "bánh quy": (30.0, 18.0, 50.0),
    "cá viên chiên": (120.0, 80.0, 170.0),
    "khoai tây chiên": (100.0, 65.0, 145.0),
    "snack": (35.0, 25.0, 50.0),
    "pizza": (110.0, 80.0, 160.0),
    "hamburger": (220.0, 165.0, 285.0),
    "ngũ cốc": (40.0, 25.0, 60.0),
    "sữa chua": (100.0, 80.0, 150.0),
    "sữa tươi": (180.0, 150.0, 250.0),
    "sữa đậu nành": (250.0, 200.0, 350.0),
    "cà phê sữa": (250.0, 180.0, 330.0),
    "trà đào": (400.0, 300.0, 520.0),
    "mayonnaise": (15.0, 8.0, 25.0),
    "tương ớt": (15.0, 8.0, 25.0),
    "đậu phộng rang": (15.0, 8.0, 25.0),
    "đậu hũ sốt cà chua": (160.0, 110.0, 220.0),
    "đậu phụ": (120.0, 80.0, 170.0),
    "nấm xào": (140.0, 95.0, 190.0),
    "chả lụa": (50.0, 30.0, 80.0),
    "tôm luộc": (100.0, 65.0, 145.0),
    "cua hấp": (120.0, 80.0, 175.0),
    "cá hấp": (140.0, 95.0, 195.0),
    "mực luộc": (120.0, 80.0, 170.0),
    "nghêu hấp": (120.0, 80.0, 170.0),
    "thịt heo luộc": (100.0, 70.0, 140.0),
    "thịt bò": (100.0, 70.0, 140.0),
    "thịt vịt": (120.0, 85.0, 165.0),
    "cải xanh": (120.0, 80.0, 175.0),
    "cà chua": (80.0, 50.0, 120.0),
    "táo": (150.0, 110.0, 210.0),
    "thanh long": (180.0, 120.0, 260.0),
    "dưa hấu": (200.0, 130.0, 290.0),
    "dưa lưới": (180.0, 120.0, 250.0),
    "dứa": (150.0, 100.0, 210.0),
    "đu đủ": (160.0, 110.0, 230.0),
    "nho": (120.0, 80.0, 175.0),
    "mận": (120.0, 80.0, 170.0),
    "cóc": (100.0, 70.0, 140.0),
    "hủ tiếu": (500.0, 400.0, 620.0),
    "bánh canh": (480.0, 380.0, 580.0),
    "mì vịt tiềm": (520.0, 420.0, 640.0),
    "bún bò": (550.0, 440.0, 660.0),
    "bún chả": (420.0, 340.0, 520.0),
    "bún đậu": (380.0, 300.0, 480.0),
    "bún mọc": (480.0, 380.0, 580.0),
    "bún cá": (480.0, 380.0, 580.0),
    "bánh mì": (175.0, 140.0, 220.0),
    "bánh bao": (140.0, 100.0, 190.0),
    "bánh cuốn": (250.0, 190.0, 320.0),
    "bánh xèo": (220.0, 160.0, 300.0),
    "bánh chưng": (125.0, 90.0, 180.0),
    "bánh flan": (80.0, 60.0, 110.0),
    "xôi": (200.0, 140.0, 270.0),
    "cháo": (380.0, 280.0, 480.0),
    "gỏi cuốn": (80.0, 60.0, 110.0),
    "chả giò": (45.0, 30.0, 65.0),
    "nem rán": (45.0, 30.0, 65.0),
    "bò kho": (320.0, 240.0, 420.0),
    "thịt kho": (140.0, 100.0, 200.0),
    "cá kho": (120.0, 85.0, 165.0),
    "canh chua": (300.0, 220.0, 400.0),
    "canh ": (220.0, 160.0, 300.0),
    "cơm tấm": (400.0, 320.0, 490.0),
    "cơm gà": (380.0, 300.0, 460.0),
    "cơm sườn": (360.0, 290.0, 440.0),
    "cơm chiên dương châu": (300.0, 230.0, 380.0),
    "cơm chiên": (300.0, 230.0, 380.0),
    "cơm niêu": (220.0, 170.0, 290.0),
    "cơm cháy kho quẹt": (160.0, 110.0, 220.0),
    "bún thang": (480.0, 390.0, 580.0),
    "bún ốc": (480.0, 390.0, 580.0),
    "cháo vịt": (400.0, 310.0, 500.0),
    "bánh mì chảo": (320.0, 250.0, 410.0),
    "lẩu thái": (350.0, 260.0, 460.0),
    "lẩu gà lá é": (350.0, 260.0, 460.0),
    "gỏi gà xé phay": (200.0, 140.0, 270.0),
    "gỏi ngó sen": (200.0, 140.0, 270.0),
    "bò lá lốt": (125.0, 75.0, 175.0),
    "bò né": (250.0, 190.0, 330.0),
    "ốc luộc": (250.0, 160.0, 350.0),
    "cà phê đen": (250.0, 180.0, 320.0),
    "trà tắc": (400.0, 300.0, 520.0),
    "bạc xỉu": (260.0, 200.0, 340.0),
    "matcha latte": (350.0, 260.0, 450.0),
    "bánh tráng phơi sương": (80.0, 50.0, 120.0),
    "chè bưởi": (260.0, 190.0, 340.0),
    "cơm rang": (320.0, 250.0, 400.0),
    "cơm cháy": (50.0, 30.0, 80.0),
    "cơm chay": (350.0, 280.0, 430.0),
    "bún mắm": (520.0, 420.0, 630.0),
    "bánh đa cua": (500.0, 400.0, 620.0),
    "bánh mì cay": (55.0, 40.0, 85.0),
    "bánh khọt": (180.0, 130.0, 240.0),
    "bánh căn": (190.0, 140.0, 250.0),
    "bánh giò": (200.0, 150.0, 260.0),
    "bánh đúc": (220.0, 160.0, 290.0),
    "bánh pía": (75.0, 50.0, 110.0),
    "bánh tét": (120.0, 85.0, 175.0),
    "bánh cu đơ": (40.0, 25.0, 65.0),
    "bánh đậu xanh": (15.0, 10.0, 30.0),
    "cháo lòng": (420.0, 320.0, 520.0),
    "nem chua": (30.0, 20.0, 50.0),
    "nem nướng": (80.0, 55.0, 120.0),
    "bò bía": (65.0, 45.0, 95.0),
    "cơm": (180.0, 140.0, 220.0),
    "sườn": (120.0, 90.0, 150.0),
    "gà": (150.0, 115.0, 185.0),
    "trứng": (50.0, 40.0, 60.0),
    "rau": (80.0, 50.0, 120.0),
    "dưa leo": (40.0, 25.0, 60.0),
    "nước mắm": (20.0, 10.0, 35.0),
    "dầu ăn": (5.0, 2.0, 12.0),
    "mỡ hành": (10.0, 5.0, 18.0),
    "phở": (500.0, 400.0, 620.0),
    "bún": (500.0, 400.0, 620.0),
    "trà sữa": (500.0, 350.0, 700.0),
    "sinh tố": (350.0, 250.0, 450.0),
    "nước mía": (350.0, 250.0, 500.0),
    "nước dừa": (300.0, 220.0, 420.0),
    "trà chanh": (350.0, 250.0, 500.0),
    "chè": (280.0, 200.0, 380.0),
    "sầu riêng": (90.0, 60.0, 150.0),
    "bưởi": (200.0, 120.0, 280.0),
    "bơ sáp": (85.0, 60.0, 125.0),
    "ổi": (150.0, 100.0, 220.0),
    "cam": (130.0, 90.0, 180.0),
    "chuối": (100.0, 75.0, 130.0),
    "xoài": (150.0, 100.0, 220.0),
    "mít": (120.0, 75.0, 180.0),
    "nhãn": (60.0, 40.0, 100.0),
    "vải": (100.0, 60.0, 150.0),
    "chôm chôm": (75.0, 50.0, 120.0),
    "măng cụt": (90.0, 60.0, 140.0),
    "na": (110.0, 80.0, 150.0),
    "lê": (170.0, 120.0, 230.0),
    "hồng xiêm": (100.0, 70.0, 140.0),
}


@dataclass(frozen=True)
class PortionEstimateResult:
    """Deterministic portion estimate with explicit uncertainty and assumptions."""

    estimated_weight_g: Decimal
    lower_weight_g: Decimal
    upper_weight_g: Decimal
    measurement_unit: str
    estimation_method: str
    uncertainty_level: Uncertainty
    requires_clarification: bool
    assumptions: list[str] = field(default_factory=list)


def estimate_by_serving_prior(
    food_name: str,
    *,
    size: Literal["small", "medium", "large"] = "medium",
) -> PortionEstimateResult:
    """Method 1: Food-specific serving prior (small / medium / large)."""
    lower_name = food_name.lower()
    base = (150.0, 100.0, 210.0)
    matched = False
    for key, triple in sorted(_DEFAULT_SERVING_PRIORS.items(), key=lambda kv: -len(kv[0])):
        if key.endswith(" "):
            pattern = rf"(?<!\w){re.escape(key.rstrip())}\s+"
        else:
            pattern = rf"(?<!\w){re.escape(key)}(?!\w)"
        if re.search(pattern, lower_name):
            base = triple
            matched = True
            break

    scale = {"small": 0.75, "medium": 1.0, "large": 1.35}[size]
    est = Decimal(str(round(base[0] * scale, 1)))
    low = Decimal(str(round(base[1] * scale, 1)))
    high = Decimal(str(round(base[2] * scale, 1)))
    return PortionEstimateResult(
        estimated_weight_g=est,
        lower_weight_g=low,
        upper_weight_g=high,
        measurement_unit="g",
        estimation_method="visual_serving_prior",
        uncertainty_level="medium" if matched else "high",
        requires_clarification=True,
        assumptions=[f"Ước lượng theo khẩu phần tham chiếu mức '{size}'."],
    )


def estimate_by_reference_object(
    observed_food_ratio: float,
    reference_diameter_cm: float,
    *,
    estimated_height_cm: float = 2.5,
    bulk_density_g_per_cm3: float = 0.85,
) -> PortionEstimateResult:
    """Method 2: Estimate volume/weight using a user-supplied reference diameter."""
    if observed_food_ratio <= 0 or reference_diameter_cm <= 0 or estimated_height_cm <= 0:
        raise ValueError("Reference object dimensions and ratio must be positive.")
    ref_area_cm2 = 3.14159265 * (reference_diameter_cm / 2.0) ** 2
    food_area_cm2 = ref_area_cm2 * observed_food_ratio
    est_g = food_area_cm2 * estimated_height_cm * bulk_density_g_per_cm3
    return PortionEstimateResult(
        estimated_weight_g=Decimal(str(round(est_g, 1))),
        lower_weight_g=Decimal(str(round(est_g * 0.75, 1))),
        upper_weight_g=Decimal(str(round(est_g * 1.25, 1))),
        measurement_unit="g",
        estimation_method="reference_object",
        uncertainty_level="medium",
        requires_clarification=False,
        assumptions=[
            f"Vật chuẩn đường kính {reference_diameter_cm} cm, chiều cao giả định "
            f"{estimated_height_cm} cm, mật độ {bulk_density_g_per_cm3} g/cm³."
        ],
    )


def estimate_by_segmentation_area(
    mask_area_px: float,
    *,
    px_per_cm: float | None,
    assumed_thickness_cm: float,
    bulk_density_g_per_cm3: float,
) -> PortionEstimateResult:
    """Method 3: Convert mask pixel area ONLY when a calibrated px_per_cm scale is provided."""
    if px_per_cm is None or px_per_cm <= 0:
        raise ValueError("Calibrated px_per_cm scale is required; cannot convert raw pixels to g.")
    area_cm2 = mask_area_px / (px_per_cm**2)
    est_g = area_cm2 * assumed_thickness_cm * bulk_density_g_per_cm3
    return PortionEstimateResult(
        estimated_weight_g=Decimal(str(round(est_g, 1))),
        lower_weight_g=Decimal(str(round(est_g * 0.7, 1))),
        upper_weight_g=Decimal(str(round(est_g * 1.3, 1))),
        measurement_unit="g",
        estimation_method="segmentation_area",
        uncertainty_level="medium",
        requires_clarification=True,
        assumptions=[f"Quy đổi mask theo tỉ lệ hiệu chuẩn {px_per_cm} px/cm."],
    )


def estimate_with_monocular_depth(
    prior_weight_g: Decimal,
    relative_depth_factor: float,
    *,
    is_metric_calibrated: bool = False,
) -> PortionEstimateResult:
    """Method 4: Adjust prior using depth; explicitly flags non-metric relative depth."""
    bounded = max(0.6, min(1.5, relative_depth_factor))
    est = float(prior_weight_g) * bounded
    spread = 0.2 if is_metric_calibrated else 0.3
    note = (
        "Độ sâu đã hiệu chuẩn hệ mét."
        if is_metric_calibrated
        else "Độ sâu đơn mắt tương đối (chưa hiệu chuẩn mét tuyệt đối)."
    )
    return PortionEstimateResult(
        estimated_weight_g=Decimal(str(round(est, 1))),
        lower_weight_g=Decimal(str(round(est * (1 - spread), 1))),
        upper_weight_g=Decimal(str(round(est * (1 + spread), 1))),
        measurement_unit="g",
        estimation_method="monocular_depth",
        uncertainty_level="medium" if is_metric_calibrated else "high",
        requires_clarification=not is_metric_calibrated,
        assumptions=[note],
    )


def estimate_multi_angle(
    top_down_estimate_g: Decimal,
    side_angle_estimate_g: Decimal,
) -> PortionEstimateResult:
    """Method 5: Combine top-down and side/45° estimates to narrow uncertainty."""
    avg = (top_down_estimate_g + side_angle_estimate_g) / Decimal("2")
    diff = abs(top_down_estimate_g - side_angle_estimate_g) / Decimal("2")
    half_band = max(diff, avg * Decimal("0.12"))
    low = max(Decimal("0"), avg - half_band)
    high = avg + half_band
    return PortionEstimateResult(
        estimated_weight_g=round(avg, 1),
        lower_weight_g=round(low, 1),
        upper_weight_g=round(high, 1),
        measurement_unit="g",
        estimation_method="multi_angle",
        uncertainty_level="medium",
        requires_clarification=False,
        assumptions=["Kết hợp ước lượng từ góc chụp trên xuống và góc nghiêng."],
    )


def estimate_user_assisted(
    measured_weight_g: Decimal,
    *,
    consumed_pct: Decimal = Decimal("100"),
) -> PortionEstimateResult:
    """Method 6: User-measured weight (highest priority, lowest uncertainty)."""
    if measured_weight_g < 0 or consumed_pct < 0 or consumed_pct > 100:
        raise ValueError("Invalid measured weight or consumed percentage.")
    consumed = (measured_weight_g * consumed_pct) / Decimal("100")
    rounded = Decimal(str(round(float(consumed), 1)))
    return PortionEstimateResult(
        estimated_weight_g=rounded,
        lower_weight_g=rounded,
        upper_weight_g=rounded,
        measurement_unit="g",
        estimation_method="user_measured",
        uncertainty_level="low",
        requires_clarification=False,
        assumptions=[f"Người dùng xác nhận {measured_weight_g} g ({consumed_pct}%)."],
    )
