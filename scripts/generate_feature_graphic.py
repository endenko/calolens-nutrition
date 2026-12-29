"""Generate Google Play Store Feature Graphic (1024x500 PNG) for CaloLens.

Outputs:
- deploy/cloudflare/assets/feature-graphic.png (also served live for og:image)
- deploy/android/play_store_assets/feature-graphic-1024x500.png
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "deploy" / "cloudflare" / "assets"
STORE_DIR = ROOT / "deploy" / "android" / "play_store_assets"


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


def main() -> None:
    W, H = 1024, 500
    img = Image.new("RGB", (W, H), (23, 73, 54))  # #174936
    px = img.load()
    # Subtle smooth diagonal gradient from Deep Forest to darker emerald
    for y in range(H):
        for x in range(W):
            t = (x * 0.6 + y * 0.4) / (W * 0.6 + H * 0.4)
            r = int(26 - 10 * t)
            g = int(84 - 30 * t)
            b = int(62 - 22 * t)
            px[x, y] = (r, g, b)

    draw = ImageDraw.Draw(img, "RGBA")
    # Decorative soft lime glow circle (top right)
    draw.ellipse((680, -140, 1140, 320), fill=(200, 242, 104, 34))
    draw.ellipse((740, 220, 1120, 600), fill=(189, 235, 212, 22))

    # Place real CaloLens icon on left
    icon_path = ASSETS / "icon-192.png"
    if icon_path.exists():
        icon = Image.open(icon_path).convert("RGBA").resize((120, 120), Image.Resampling.LANCZOS)
        img.paste(icon, (68, 72), icon)

    # Typography
    f_brand = _load_font(58, bold=True)
    f_tag = _load_font(30, bold=True)
    f_sub = _load_font(20, bold=False)
    f_pill = _load_font(17, bold=True)

    draw.text((210, 92), "CaloLens", fill=(255, 255, 255, 255), font=f_brand)
    draw.text((68, 220), "Chụp món ăn, hiểu dinh dưỡng.", fill=(200, 242, 104, 255), font=f_tag)
    draw.text(
        (68, 272),
        "Tra cứu 170 món Việt · 8 chế độ quét · Minh bạch sai số ±15%",
        fill=(216, 237, 225, 255),
        font=f_sub,
    )

    # Feature pills
    pills = ["AI Vision & Depth V2", "Mã vạch & OCR", "Offline PWA", "Phi y tế"]
    px_x = 68
    for label in pills:
        bbox = draw.textbbox((0, 0), label, font=f_pill)
        tw = bbox[2] - bbox[0]
        pw = tw + 30
        draw.rounded_rectangle(
            (px_x, 340, px_x + pw, 384),
            radius=22,
            fill=(200, 242, 104, 38),
            outline=(200, 242, 104, 170),
            width=2,
        )
        draw.text((px_x + 15, 350), label, fill=(233, 249, 195, 255), font=f_pill)
        px_x += pw + 12

    # Right side: paste real Vietnamese meal photo card (Cơm tấm WebP)
    sample_path = ASSETS / "samples" / "com_tam_suon_trung.webp"
    if sample_path.exists():
        meal = Image.open(sample_path).convert("RGB")
        # Center crop to 270x270
        mw, mh = meal.size
        s = min(mw, mh)
        meal = meal.crop(((mw - s) // 2, (mh - s) // 2, (mw + s) // 2, (mh + s) // 2)).resize(
            (256, 256), Image.Resampling.LANCZOS
        )
        mask = Image.new("L", (256, 256), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 255, 255), radius=30, fill=255)
        card_x, card_y = 708, 102
        draw.rounded_rectangle(
            (card_x - 10, card_y - 10, card_x + 266, card_y + 266),
            radius=36,
            fill=(255, 255, 255, 26),
            outline=(200, 242, 104, 210),
            width=3,
        )
        img.paste(meal, (card_x, card_y), mask)
        # Small honest estimate badge
        draw.rounded_rectangle(
            (card_x + 18, card_y + 206, card_x + 238, card_y + 244),
            radius=19,
            fill=(23, 73, 54, 232),
            outline=(200, 242, 104, 255),
            width=2,
        )
        draw.text((card_x + 36, card_y + 214), "Cơm tấm · ~740 kcal", fill=(200, 242, 104, 255), font=_load_font(17, bold=True))

    draw.text((68, 434), "calolens-v6.vercel.app · Android TWA & Offline PWA", fill=(189, 235, 212, 200), font=_load_font(16))

    ASSETS.mkdir(parents=True, exist_ok=True)
    STORE_DIR.mkdir(parents=True, exist_ok=True)
    out1 = ASSETS / "feature-graphic.png"
    out2 = STORE_DIR / "feature-graphic-1024x500.png"
    img.save(out1, format="PNG", optimize=True)
    img.save(out2, format="PNG", optimize=True)
    print(f"Wrote {out1} ({img.size[0]}x{img.size[1]}, {out1.stat().st_size:,} bytes)")
    print(f"Wrote {out2} ({img.size[0]}x{img.size[1]}, {out2.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
