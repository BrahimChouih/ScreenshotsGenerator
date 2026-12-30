#!/usr/bin/env python3
"""
Helper utility for visually inspecting raw app screenshots and discovering online
Iconify vector icons before authoring a `.screenshotproject` campaign spec.

Capabilities:
- Prints exact pixel dimensions, aspect ratio, deviceType, and dominant colors.
- `--grid-out`: Writes a fine-grained normalized [0.00..1.00] coordinate ruler grid
  (10% labeled major lines, 5% labeled minor lines, 2% edge ticks) so an AI agent
  can read exact coordinates without guessing.
- `--detect-cards`: Automatically detects distinct UI cards / horizontal sections
  separated by uniform page background gutters and prints exact normalized
  [x0, y0, x1, y1] bounding boxes ready for `cropBox`.
- `--preview-crop x0,y0,x1,y1 --crop-out /tmp/crop.png`: Renders the exact cropped
  breakout card (with optional `--trim-margin`) so you can visually inspect it
  with your file-reading tool BEFORE embedding it in a project.
- `--search-iconify "<query>"`: Searches the live Iconify API (200,000+ vector
  icons) to find crisp arrows, badges, sparkles, and accents.

NOTE: Any grid or crop preview PNGs written to `/tmp` are strictly temporary
inspection aids and must be deleted before delivering the `.screenshotproject`.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_project import inspect_image_bytes  # noqa: E402


def http_get_text(url: str, timeout: int = 15) -> str:
    """Fetch UTF-8 text from an HTTPS URL, with automatic curl fallback for macOS SSL certs."""
    req = urllib.request.Request(url, headers={"User-Agent": "yuzu.shot-skill/2.0"})
    try:
        try:
            import certifi  # type: ignore
            import ssl
            ctx = ssl.create_default_context(cafile=certifi.where())
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except ImportError:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="replace")
    except Exception:
        res = subprocess.run(
            ["curl", "-fsSL", "--max-time", str(timeout), url],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0 or not res.stdout:
            raise RuntimeError(
                f"Failed to fetch {url} via urllib and curl (exit {res.returncode}): {res.stderr.strip()}"
            )
        return res.stdout


def search_iconify(query: str, limit: int = 24) -> List[str]:
    q = query.strip()
    if not q:
        return []
    url = f"https://api.iconify.design/search?query={urllib.parse.quote(q)}&limit={int(limit)}"
    data = json.loads(http_get_text(url))
    icons = data.get("icons")
    return list(icons) if isinstance(icons, list) else []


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


def _color_dist(a: Tuple[int, int, int], b: Tuple[int, int, int]) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5


def detect_ui_cards(img_path: Path, min_height_frac: float = 0.045) -> List[Tuple[float, float, float, float]]:
    """
    Detect distinct horizontal UI cards / bars separated by uniform background gutters.
    Samples the page background from the outer left/right 2% strips across the middle 75%
    of the screen, then finds contiguous non-background vertical bands and tightens their
    left/right bounds.
    """
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Pillow (PIL) is required for --detect-cards.") from exc

    im = Image.open(img_path).convert("RGB")
    orig_w, orig_h = im.size
    # Downscale to ~300px wide for fast, clean edge detection
    sw = min(320, orig_w)
    sh = max(1, int(round(orig_h * (sw / orig_w))))
    small = im.resize((sw, sh), Image.Resampling.BILINEAR)
    px = small.load()

    # Estimate page background color using median of outer edge columns (excluding status bar/home indicator)
    edge_samples: List[Tuple[int, int, int]] = []
    y_start = int(sh * 0.08)
    y_end = int(sh * 0.92)
    for y in range(y_start, y_end, 2):
        for x in (2, 4, sw - 5, sw - 3):
            edge_samples.append(px[x, y])

    if not edge_samples:
        return []

    rs = sorted(c[0] for c in edge_samples)
    gs = sorted(c[1] for c in edge_samples)
    bs = sorted(c[2] for c in edge_samples)
    mid = len(edge_samples) // 2
    bg = (rs[mid], gs[mid], bs[mid])

    # A row is a "gutter" if >= 94% of pixels across its width match bg (within tolerance)
    tol = 18.0
    row_active: List[bool] = []
    row_x_bounds: List[Optional[Tuple[int, int]]] = []
    for y in range(sh):
        non_bg_xs = [x for x in range(sw) if _color_dist(px[x, y], bg) > tol]
        active = len(non_bg_xs) >= int(sw * 0.10)
        row_active.append(active)
        if non_bg_xs:
            row_x_bounds.append((non_bg_xs[0], non_bg_xs[-1]))
        else:
            row_x_bounds.append(None)

    # Group contiguous active rows into candidate card bands (skip top 5% status bar)
    bands: List[Tuple[float, float, float, float]] = []
    y = int(sh * 0.055)
    min_h = max(8, int(sh * min_height_frac))
    while y < sh:
        if not row_active[y]:
            y += 1
            continue
        start_y = y
        while y < sh and row_active[y]:
            y += 1
        end_y = y - 1
        if (end_y - start_y + 1) < min_h:
            continue

        # Robust 5th/95th percentile left/right bounds inside the band
        lefts = sorted(row_x_bounds[r][0] for r in range(start_y, end_y + 1) if row_x_bounds[r])
        rights = sorted(row_x_bounds[r][1] for r in range(start_y, end_y + 1) if row_x_bounds[r])
        if not lefts or not rights:
            continue
        lx = lefts[max(0, int(len(lefts) * 0.05))]
        rx = rights[min(len(rights) - 1, int(len(rights) * 0.95))]
        if (rx - lx) < int(sw * 0.20):
            continue

        x0 = round(max(0.0, lx / sw), 3)
        y0 = round(max(0.0, start_y / sh), 3)
        x1 = round(min(1.0, (rx + 1) / sw), 3)
        y1 = round(min(1.0, (end_y + 1) / sh), 3)
        bands.append((x0, y0, x1, y1))

    return bands


def trim_uniform_margin(im, max_trim_frac: float = 0.05, tol: float = 16.0):
    """Trim uniform outer background gutter strips (up to max_trim_frac per side) from a cropped PIL Image."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    if w < 20 or h < 20:
        return im
    px = rgb.load()

    # Sample the 4 corners to see if they share a uniform gutter color
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    avg_c = (
        sum(c[0] for c in corners) // 4,
        sum(c[1] for c in corners) // 4,
        sum(c[2] for c in corners) // 4,
    )
    if any(_color_dist(c, avg_c) > tol for c in corners):
        return im

    max_tx = int(w * max_trim_frac)
    max_ty = int(h * max_trim_frac)

    def row_is_gutter(y: int) -> bool:
        step = max(1, w // 80)
        samples = range(0, w, step)
        matches = sum(1 for x in samples if _color_dist(px[x, y], avg_c) <= tol)
        return matches >= int(len(samples) * 0.96)

    def col_is_gutter(x: int) -> bool:
        step = max(1, h // 80)
        samples = range(0, h, step)
        matches = sum(1 for y in samples if _color_dist(px[x, y], avg_c) <= tol)
        return matches >= int(len(samples) * 0.96)

    top = 0
    while top < max_ty and row_is_gutter(top):
        top += 1
    bottom = h - 1
    while (h - 1 - bottom) < max_ty and bottom > top + 10 and row_is_gutter(bottom):
        bottom -= 1
    left = 0
    while left < max_tx and col_is_gutter(left):
        left += 1
    right = w - 1
    while (w - 1 - right) < max_tx and right > left + 10 and col_is_gutter(right):
        right -= 1

    if left > 0 or top > 0 or right < w - 1 or bottom < h - 1:
        return im.crop((left, top, right + 1, bottom + 1))
    return im


def render_grid_overlay(img_path: Path, grid_out: Path) -> Tuple[int, int]:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise RuntimeError("Pillow (PIL) is required to render coordinate grid overlays.") from exc

    im = Image.open(img_path).convert("RGBA")
    w, h = im.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font_size = max(16, int(w * 0.020))
    small_font_size = max(12, int(w * 0.015))
    font = None
    small_font = None
    for candidate in (
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNS.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(candidate).is_file():
            try:
                font = ImageFont.truetype(candidate, font_size)
                small_font = ImageFont.truetype(candidate, small_font_size)
                break
            except Exception:
                pass
    if font is None:
        font = ImageFont.load_default()
        small_font = font

    # Fine 2% edge ticks for ~0.01 reading precision
    tick_len = max(10, int(w * 0.016))
    for step in range(2, 100, 2):
        if step % 5 == 0:
            continue
        frac = step / 100.0
        x = int(round(w * frac))
        y = int(round(h * frac))
        tick_col = (0, 230, 255, 140)
        draw.line([(x, 0), (x, tick_len)], fill=tick_col, width=2)
        draw.line([(x, h - tick_len), (x, h)], fill=tick_col, width=2)
        draw.line([(0, y), (tick_len, y)], fill=tick_col, width=2)
        draw.line([(w - tick_len, y), (w, y)], fill=tick_col, width=2)

    # 5% labeled minor lines and 10% bold labeled major lines
    for step in range(5, 100, 5):
        frac = step / 100.0
        major = step % 10 == 0
        line_color = (255, 45, 85, 195) if major else (255, 214, 10, 125)
        width_px = 3 if major else 2

        x = int(round(w * frac))
        y = int(round(h * frac))
        draw.line([(x, 0), (x, h)], fill=line_color, width=width_px)
        draw.line([(0, y), (w, y)], fill=line_color, width=width_px)

        if major:
            label = f"{frac:.2f}"
            bw = int(font_size * 2.5)
            bh = font_size + 8
            # Top & bottom X labels
            draw.rectangle([x + 3, 4, x + 3 + bw, 4 + bh], fill=(0, 0, 0, 210))
            draw.text((x + 6, 6), label, fill=(255, 255, 255, 255), font=font)
            # Left & right Y labels
            draw.rectangle([4, y + 3, 4 + bw, y + 3 + bh], fill=(0, 0, 0, 210))
            draw.text((7, y + 5), label, fill=(255, 255, 255, 255), font=font)
            draw.rectangle([w - bw - 4, y + 3, w - 4, y + 3 + bh], fill=(0, 0, 0, 210))
            draw.text((w - bw - 1, y + 5), label, fill=(255, 255, 255, 255), font=font)
        else:
            label = f"{frac:.2f}"
            bw = int(small_font_size * 2.5)
            bh = small_font_size + 6
            draw.rectangle([4, y + 2, 4 + bw, y + 2 + bh], fill=(20, 20, 20, 185))
            draw.text((7, y + 4), label, fill=(255, 230, 80, 255), font=small_font)

    combined = Image.alpha_composite(im, overlay).convert("RGB")
    grid_out.parent.mkdir(parents=True, exist_ok=True)
    combined.save(grid_out, "PNG")
    return w, h


def preview_crop(
    img_path: Path,
    crop_box: List[float],
    crop_out: Path,
    trim_margin: bool = False,
) -> Tuple[int, int]:
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("Pillow (PIL) is required for --preview-crop.") from exc

    im = Image.open(img_path)
    w, h = im.size
    x0, y0, x1, y1 = [float(v) for v in crop_box]
    if max(abs(x0), abs(y0), abs(x1), abs(y1)) <= 1.0:
        px0, py0 = int(round(x0 * w)), int(round(y0 * h))
        px1, py1 = int(round(x1 * w)), int(round(y1 * h))
    else:
        px0, py0, px1, py1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))

    px0, px1 = max(0, min(w, px0)), max(0, min(w, px1))
    py0, py1 = max(0, min(h, py0)), max(0, min(h, py1))
    if px1 <= px0 + 4 or py1 <= py0 + 4:
        raise ValueError(f"Invalid crop box {crop_box} for {w}x{h} image.")

    cropped = im.crop((px0, py0, px1, py1))
    if trim_margin:
        cropped = trim_uniform_margin(cropped)
    crop_out.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(crop_out, "PNG")
    return cropped.size


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect a raw app screenshot (dimensions, palette, card detection, grid, crop preview) or search Iconify."
    )
    parser.add_argument("image", type=Path, nargs="?", default=None, help="Path to raw screenshot image")
    parser.add_argument(
        "--grid-out",
        type=Path,
        default=None,
        help="Optional scratch path to write a fine normalized [0.00..1.00] coordinate grid PNG.",
    )
    parser.add_argument(
        "--detect-cards",
        action="store_true",
        help="Automatically detect horizontal UI card/bar bounding boxes [x0, y0, x1, y1].",
    )
    parser.add_argument(
        "--preview-crop",
        type=str,
        default=None,
        help="Comma-separated cropBox 'x0,y0,x1,y1' to preview-crop into --crop-out for visual verification.",
    )
    parser.add_argument(
        "--crop-out",
        type=Path,
        default=None,
        help="Scratch output PNG path for --preview-crop.",
    )
    parser.add_argument(
        "--trim-margin",
        action="store_true",
        help="Trim uniform outer gutter margins during --preview-crop.",
    )
    parser.add_argument(
        "--search-iconify",
        type=str,
        default=None,
        help="Search the online Iconify API for vector icons (e.g. 'arrow-bend', 'curved arrow', 'sparkle').",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=24,
        help="Max results for --search-iconify (default 24).",
    )
    args = parser.parse_args()

    if args.search_iconify:
        icons = search_iconify(args.search_iconify, limit=args.limit)
        print(f"Iconify results for {args.search_iconify!r} ({len(icons)}):")
        for icon_id in icons:
            print(f"  - {icon_id}")
        if args.image is None:
            return 0

    if args.image is None:
        parser.error("Provide an image path or --search-iconify <query>.")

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

    if args.detect_cards:
        cards = detect_ui_cards(args.image)
        print(f"Detected UI card/bar bands ({len(cards)}):")
        for i, (x0, y0, x1, y1) in enumerate(cards, start=1):
            print(
                f"  [{i}] cropBox=[{x0:.3f}, {y0:.3f}, {x1:.3f}, {y1:.3f}] "
                f"(w={x1 - x0:.3f}, h={y1 - y0:.3f}, center=[{(x0 + x1) / 2:.3f}, {(y0 + y1) / 2:.3f}])"
            )

    if args.grid_out:
        render_grid_overlay(args.image, args.grid_out)
        print(f"Grid overlay written to: {args.grid_out}")

    if args.preview_crop:
        if not args.crop_out:
            parser.error("--preview-crop requires --crop-out <scratch-path.png>")
        parts = [float(p.strip()) for p in args.preview_crop.split(",")]
        cw, ch = preview_crop(args.image, parts, args.crop_out, trim_margin=args.trim_margin)
        print(f"Crop preview ({cw}x{ch}) written to: {args.crop_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
