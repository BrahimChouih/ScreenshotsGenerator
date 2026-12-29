#!/usr/bin/env python3
"""
Helper utility for visually inspecting raw app screenshots before authoring a
`.screenshotproject` campaign spec.

Prints exact pixel dimensions, aspect ratio, dominant colors, and optionally
saves a temporary 10%-increment coordinate ruler grid overlay image (to a
scratch/tmp path) so an AI agent can measure exact normalized [x0, y0, x1, y1]
coordinates for UI breakout crops and callout arrow anchors without guessing.

NOTE: Grid images are strictly temporary inspection aids and must never be
delivered as final outputs.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_project import inspect_image_bytes  # noqa: E402


def sample_palette(img_path: Path) -> List[str]:
    try:
        from PIL import Image
    except ImportError:
        return []

    im = Image.open(img_path).convert("RGB")
    small = im.resize((120, 240))
    pal = small.quantize(colors=8, method=Image.Quantize.MEDIANCUT)
    palette = pal.getpalette() or []
    counts = sorted(pal.getcolors() or [], reverse=True)
    hexes: List[str] = []
    for _, idx in counts[:8]:
        r, g, b = palette[idx * 3 : idx * 3 + 3]
        hx = f"#{r:02x}{g:02x}{b:02x}"
        if hx not in hexes:
            hexes.append(hx)
    return hexes


def render_grid_overlay(img_path: Path, grid_out: Path) -> Tuple[int, int]:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise RuntimeError("Pillow (PIL) is required to render coordinate grid overlays.") from exc

    im = Image.open(img_path).convert("RGBA")
    w, h = im.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Try to load a crisp legible font; fall back to default
    font_size = max(18, int(w * 0.022))
    font = None
    for candidate in (
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNS.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(candidate).is_file():
            try:
                font = ImageFont.truetype(candidate, font_size)
                break
            except Exception:
                pass
    if font is None:
        font = ImageFont.load_default()

    # Draw 5% minor lines and 10% labeled major lines
    for step in range(5, 100, 5):
        frac = step / 100.0
        major = step % 10 == 0
        line_color = (255, 60, 60, 170) if major else (255, 255, 0, 85)
        width_px = 3 if major else 1

        x = int(round(w * frac))
        y = int(round(h * frac))
        draw.line([(x, 0), (x, h)], fill=line_color, width=width_px)
        draw.line([(0, y), (w, y)], fill=line_color, width=width_px)

        if major:
            label = f"{frac:.1f}"
            # X label near top and bottom
            draw.rectangle([x + 3, 4, x + font_size * 2.2, 4 + font_size + 6], fill=(0, 0, 0, 190))
            draw.text((x + 6, 6), label, fill=(255, 255, 255, 255), font=font)
            # Y label near left and right
            draw.rectangle([4, y + 3, 4 + font_size * 2.2, y + font_size + 9], fill=(0, 0, 0, 190))
            draw.text((7, y + 5), label, fill=(255, 255, 255, 255), font=font)

    combined = Image.alpha_composite(im, overlay).convert("RGB")
    grid_out.parent.mkdir(parents=True, exist_ok=True)
    combined.save(grid_out, "PNG")
    return w, h


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect a raw app screenshot (dimensions, palette, optional coordinate grid)."
    )
    parser.add_argument("image", type=Path, help="Path to raw screenshot image")
    parser.add_argument(
        "--grid-out",
        type=Path,
        default=None,
        help="Optional scratch path to write a normalized [0.0..1.0] coordinate grid overlay PNG.",
    )
    args = parser.parse_args()

    if not args.image.is_file():
        print(f"ERROR: Image not found: {args.image}", file=sys.stderr)
        return 1

    raw = args.image.read_bytes()
    mime, w, h = inspect_image_bytes(raw)
    ratio = w / h
    device_type = "iPad" if ratio > 0.6 else "iPhone"
    palette = sample_palette(args.image)

    print(
        f"Image: {args.image.name} | {w}x{h} ({mime}) | aspect={ratio:.3f} | "
        f"deviceType={device_type} | size={len(raw) / 1024:.1f} KB"
    )
    if palette:
        print(f"Dominant colors: {', '.join(palette)}")

    if args.grid_out:
        render_grid_overlay(args.image, args.grid_out)
        print(f"Grid overlay written to: {args.grid_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
