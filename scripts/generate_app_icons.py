"""Generate crisp PNG app icons for CaloLens PWA / Android TWA / CH Play.

Outputs to deploy/cloudflare/assets/:
- icon-192.png (192x192 rounded green badge)
- icon-512.png (512x512 rounded green badge)
- icon-512-maskable.png (512x512 full-bleed adaptive icon with safe-zone padding)
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "deploy" / "cloudflare" / "assets"
FOREST = (23, 73, 54, 255)   # #174936
LIME = (200, 242, 104, 255)  # #C8F268


def _draw_logo(size: int, maskable: bool = False) -> Image.Image:
    # Supersample 4x for razor-sharp anti-aliasing
    ss = 4
    S = size * ss
    img = Image.new("RGBA", (S, S), FOREST if maskable else (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if not maskable:
        r = int(S * 0.226)
        d.rounded_rectangle((0, 0, S - 1, S - 1), radius=r, fill=FOREST)

    # Scale inner artwork down to 64% safe zone for maskable adaptive icons
    scale = 0.64 if maskable else 0.88
    cx, cy = S / 2, S / 2
    def tx(x: float) -> float: return cx + (x - 256) * (S / 512) * scale
    def ty(y: float) -> float: return cy + (y - 256) * (S / 512) * scale
    sw = max(2, int(26 * (S / 512) * scale))

    # 4 corner viewfinder brackets (rounded caps via ellipses at ends)
    brackets = [
        [(126, 196), (126, 126), (196, 126)],
        [(316, 126), (386, 126), (386, 196)],
        [(386, 316), (386, 386), (316, 386)],
        [(196, 386), (126, 386), (126, 316)],
    ]
    for pts in brackets:
        tpts = [(tx(x), ty(y)) for x, y in pts]
        d.line(tpts, fill=LIME, width=sw, joint="curve")
        for px, py in [tpts[0], tpts[1], tpts[2]]:
            rad = sw / 2
            d.ellipse((px - rad, py - rad, px + rad, py + rad), fill=LIME)

    # Stylized CaloLens leaf polygon (smooth Bezier-like sampling)
    def quad(p0, p1, p2, steps=28):
        out = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            out.append((tx(x), ty(y)))
        return out

    leaf = (
        quad((256, 152), (170, 200), (172, 306))
        + quad((172, 306), (196, 366), (256, 366))
        + quad((256, 366), (316, 366), (340, 306))
        + quad((340, 306), (342, 200), (256, 152))
    )
    d.polygon(leaf, fill=LIME)

    # Leaf veins (forest green cutout)
    vw = max(2, int(17 * (S / 512) * scale))
    vw2 = max(2, int(13 * (S / 512) * scale))
    d.line([(tx(256), ty(186)), (tx(256), ty(352))], fill=FOREST, width=vw)
    d.line([(tx(256), ty(264)), (tx(300), ty(228))], fill=FOREST, width=vw2)
    d.line([(tx(256), ty(298)), (tx(214), ty(266))], fill=FOREST, width=vw2)

    out = img.resize((size, size), Image.Resampling.LANCZOS)
    return out.convert("RGB") if maskable else out


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    for name, sz, msk in [
        ("icon-192.png", 192, False),
        ("icon-512.png", 512, False),
        ("icon-512-maskable.png", 512, True),
    ]:
        p = ASSETS / name
        im = _draw_logo(sz, maskable=msk)
        im.save(p, format="PNG", optimize=True)
        print(f"Wrote {p} ({im.size[0]}x{im.size[1]}, {p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
