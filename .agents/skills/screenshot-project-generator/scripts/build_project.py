#!/usr/bin/env python3
"""
Build a native, self-contained Screenshot Editor (yuzu.shot) `.screenshotproject` file
from a campaign specification JSON and raw screenshot image files.

Supports:
- Two-tier heroic typography (giant ALL-CAPS opening action verb in `headline` +
  bold ALL-CAPS connected continuation in `subheadline`, or single-block headline)
- Native base64 embedding of raw screenshots & multi-language `localizedImages`
- Native editable UI breakout overlays cropped directly from raw screenshots
  (`cropBox: [x0, y0, x1, y1]`) with automatic exact canvas anchoring (`anchorToCrop`)
  and optional `trimMargin: true` gutter cleanup
- Native editable vector elements from Screenshot Editor's built-in library
  (`type: "shape"`, `shapeId`) OR online Iconify API (`type: "svg"`, `iconify: "prefix:name"`)
  with automatic exact geometric arrow targeting (`pointTo`) and stroke width control
  (`strokeWidth` 0..24)

Pure Python 3 standard library for core project building; uses Pillow (PIL) when
generating cropped UI breakout cards.
"""

from __future__ import annotations

import argparse
import base64
import copy
import datetime as dt
import io
import json
import math
import re
import sys
import urllib.parse
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from inspect_screenshot import http_get_text, trim_uniform_margin  # noqa: E402
from validate_project import (  # noqa: E402
    DEVICE_DIMENSIONS,
    inspect_image_bytes,
    validate_project_data,
)

POSITION_PRESETS: Dict[str, Dict[str, Any]] = {
    "centered": {"scale": 70, "x": 50, "y": 50, "rotation": 0, "perspective": 0},
    "bleed-bottom": {"scale": 85, "x": 50, "y": 120, "rotation": 0, "perspective": 0},
    "bleed-top": {"scale": 85, "x": 50, "y": -20, "rotation": 0, "perspective": 0},
    "float-center": {"scale": 60, "x": 50, "y": 50, "rotation": 0, "perspective": 0},
    "tilt-left": {"scale": 65, "x": 50, "y": 60, "rotation": -8, "perspective": 0},
    "tilt-right": {"scale": 65, "x": 50, "y": 60, "rotation": 8, "perspective": 0},
    "perspective": {"scale": 65, "x": 50, "y": 50, "rotation": 0, "perspective": 15},
    "float-bottom": {"scale": 55, "x": 50, "y": 70, "rotation": 0, "perspective": 0},
    "studio-full": {"scale": 72, "x": 50, "y": 95, "rotation": 0, "perspective": 0},
}

# Built-in library shape geometry: (viewBox_w, viewBox_h, is_stroke_shape, default_stroke_width)
BUILTIN_SHAPE_META: Dict[str, Tuple[float, float, bool, float]] = {
    "ribbon-banner": (120.0, 50.0, False, 0.0),
    "pill-shape": (120.0, 56.0, False, 0.0),
    "five-stars": (200.0, 44.0, False, 0.0),
    "squiggle-wave": (120.0, 48.0, True, 8.0),
    "brush-underline": (160.0, 44.0, True, 9.0),
    "sunburst-rays": (100.0, 100.0, True, 6.0),
    "highlight-pop": (100.0, 100.0, True, 7.0),
    "arrow-curved-up": (100.0, 100.0, True, 7.0),
    "arrow-loop": (100.0, 100.0, True, 6.5),
    "arrow-dashed-curve": (100.0, 100.0, True, 6.0),
    "circle-ring": (100.0, 100.0, True, 10.0),
}

# Exact normalized (tail_x, tail_y, tip_x, tip_y) inside untransformed SVG viewBox [0..1]
# for built-in arrows and curated Iconify curved/directional arrows.
ARROW_GEOMETRY: Dict[str, Dict[str, Tuple[float, float]]] = {
    # Built-in library shapes (elements-library.js)
    "arrow-curved-up": {"tail": (0.16, 0.78), "tip": (0.82, 0.28)},
    "arrow-loop": {"tail": (0.16, 0.74), "tip": (0.83, 0.26)},
    "arrow-dashed-curve": {"tail": (0.14, 0.76), "tip": (0.82, 0.30)},
    "arrow-straight": {"tail": (0.12, 0.50), "tip": (0.88, 0.50)},
    "cursor-pointer": {"tail": (0.64, 0.83), "tip": (0.24, 0.14)},
    # Curated Iconify Phosphor bold curved arrows
    "ph:arrow-bend-right-down-bold": {"tail": (0.22, 0.13), "tip": (0.59, 0.88)},
    "ph:arrow-bend-left-down-bold": {"tail": (0.78, 0.13), "tip": (0.41, 0.88)},
    "ph:arrow-bend-down-right-bold": {"tail": (0.13, 0.22), "tip": (0.88, 0.59)},
    "ph:arrow-bend-down-left-bold": {"tail": (0.88, 0.22), "tip": (0.12, 0.59)},
    "ph:arrow-bend-right-up-bold": {"tail": (0.22, 0.88), "tip": (0.59, 0.12)},
    "ph:arrow-bend-left-up-bold": {"tail": (0.78, 0.88), "tip": (0.41, 0.12)},
    "ph:arrow-bend-up-right-bold": {"tail": (0.13, 0.78), "tip": (0.88, 0.41)},
    "ph:arrow-bend-up-left-bold": {"tail": (0.88, 0.78), "tip": (0.12, 0.41)},
    # Curated Iconify stroke arrows (Tabler / Lucide)
    "tabler:arrow-curve-right": {"tail": (0.33, 0.88), "tip": (0.58, 0.13)},
    "tabler:arrow-curve-left": {"tail": (0.67, 0.88), "tip": (0.42, 0.13)},
    "lucide:corner-down-right": {"tail": (0.17, 0.17), "tip": (0.83, 0.63)},
    "lucide:corner-down-left": {"tail": (0.83, 0.17), "tip": (0.17, 0.63)},
    "lucide:corner-up-right": {"tail": (0.17, 0.83), "tip": (0.83, 0.37)},
    "lucide:corner-up-left": {"tail": (0.83, 0.83), "tip": (0.17, 0.37)},
}

# Desired tail->tip direction vectors for `pointTo.from`
FROM_DIRECTION_VECTORS: Dict[str, Tuple[float, float]] = {
    "top-left": (0.707, 0.707),
    "top-right": (-0.707, 0.707),
    "bottom-left": (0.707, -0.707),
    "bottom-right": (-0.707, -0.707),
    "left": (1.0, 0.0),
    "right": (-1.0, 0.0),
    "top": (0.0, 1.0),
    "bottom": (0.0, -1.0),
}

DEFAULT_BACKGROUND: Dict[str, Any] = {
    "type": "gradient",
    "gradient": {
        "angle": 135,
        "stops": [
            {"color": "#008a78", "position": 0},
            {"color": "#00c8ad", "position": 100},
        ],
    },
    "solid": "#008a78",
    "image": None,
    "imageFit": "cover",
    "imageBlur": 0,
    "overlayColor": "#000000",
    "overlayOpacity": 0,
    "noise": False,
    "noiseIntensity": 10,
}

DEFAULT_SCREENSHOT: Dict[str, Any] = {
    "scale": 72,
    "y": 95,
    "x": 50,
    "rotation": 0,
    "perspective": 0,
    "cornerRadius": 48,
    "use3D": False,
    "device3D": "iphone",
    "rotation3D": {"x": 0, "y": 0, "z": 0},
    "shadow": {
        "enabled": True,
        "color": "#000000",
        "blur": 45,
        "opacity": 30,
        "x": 0,
        "y": 18,
    },
    "frame": {
        "enabled": True,
        "color": "#1d1d1f",
        "width": 9,
        "opacity": 92,
    },
    "overlays": [],
}

DEFAULT_OVERLAY: Dict[str, Any] = {
    "enabled": True,
    "opacity": 100,
    "flipX": False,
    "flipY": False,
    "scale": 80,
    "x": 50,
    "y": 50,
    "rotation": 0,
    "cornerRadius": 16,
    "shadow": {
        "enabled": True,
        "color": "#000000",
        "blur": 40,
        "opacity": 45,
        "x": 0,
        "y": 18,
    },
}

DEFAULT_POPOUT: Dict[str, Any] = {
    "cropX": 25,
    "cropY": 25,
    "cropWidth": 30,
    "cropHeight": 30,
    "x": 70,
    "y": 30,
    "width": 30,
    "rotation": 0,
    "opacity": 100,
    "cornerRadius": 12,
    "shadow": {
        "enabled": True,
        "color": "#000000",
        "blur": 30,
        "opacity": 40,
        "x": 0,
        "y": 15,
    },
    "border": {
        "enabled": True,
        "color": "#ffffff",
        "width": 3,
        "opacity": 100,
    },
}

DEFAULT_TEXT: Dict[str, Any] = {
    "headlineEnabled": True,
    "headlines": {"en": ""},
    "headlineLanguages": ["en"],
    "currentHeadlineLang": "en",
    "headlineFont": "'Plus Jakarta Sans', sans-serif",
    "headlineSize": 176,
    "headlineWeight": "800",
    "headlineItalic": False,
    "headlineUnderline": False,
    "headlineStrikethrough": False,
    "headlineColor": "#ffffff",
    "position": "top",
    "offsetY": 5,
    "lineHeight": 145,
    "subheadlineEnabled": False,
    "subheadlines": {"en": ""},
    "subheadlineLanguages": ["en"],
    "currentSubheadlineLang": "en",
    "subheadlineFont": "'Plus Jakarta Sans', sans-serif",
    "subheadlineSize": 96,
    "subheadlineWeight": "700",
    "subheadlineItalic": False,
    "subheadlineUnderline": False,
    "subheadlineStrikethrough": False,
    "subheadlineColor": "#ffffff",
    "subheadlineOpacity": 100,
}


def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Deep-merge dictionaries without mutating inputs; lists replace wholesale."""
    out = copy.deepcopy(base)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def encode_image_bytes(raw: bytes, name: str) -> Dict[str, Any]:
    mime, w, h = inspect_image_bytes(raw)
    b64 = base64.b64encode(raw).decode("ascii")
    return {
        "data_url": f"data:{mime};base64,{b64}",
        "width": w,
        "height": h,
        "name": name,
    }


def encode_image_file(img_path: Path) -> Dict[str, Any]:
    if not img_path.is_file():
        raise FileNotFoundError(f"Image file not found: {img_path}")
    return encode_image_bytes(img_path.read_bytes(), img_path.name)


def parse_svg_aspect(svg_text: str) -> float:
    """Return height / width aspect ratio of an SVG string from its viewBox or width/height."""
    m = re.search(r'viewBox\s*=\s*["\']([^"\']+)["\']', svg_text, re.IGNORECASE)
    if m:
        parts = [float(p) for p in re.split(r"[\s,]+", m.group(1).strip()) if p]
        if len(parts) == 4 and parts[2] > 0 and parts[3] > 0:
            return parts[3] / parts[2]
    mw = re.search(r'\bwidth\s*=\s*["\']([0-9.]+)', svg_text)
    mh = re.search(r'\bheight\s*=\s*["\']([0-9.]+)', svg_text)
    if mw and mh:
        w, h = float(mw.group(1)), float(mh.group(1))
        if w > 0 and h > 0:
            return h / w
    return 1.0


def compute_screenshot_rect(
    canvas_dims: Tuple[int, int],
    img_dims: Tuple[int, int],
    ss: Dict[str, Any],
) -> Tuple[float, float, float, float]:
    """Exact mirror of app.js drawScreenshotToContext() -> (left, top, width, height)."""
    cw, ch = canvas_dims
    iw, ih = img_dims
    scale = float(ss.get("scale", 72)) / 100.0
    draw_w = cw * scale
    draw_h = (ih / iw) * draw_w
    if draw_h > ch * scale:
        draw_h = ch * scale
        draw_w = (iw / ih) * draw_h
    left = (cw - draw_w) * (float(ss.get("x", 50)) / 100.0)
    top = (ch - draw_h) * (float(ss.get("y", 95)) / 100.0)
    return left, top, draw_w, draw_h


def _transform_norm_point(
    pt: Tuple[float, float],
    flip_x: bool,
    flip_y: bool,
    rotation_deg: float,
) -> Tuple[float, float]:
    """Transform a normalized [0..1, 0..1] point in an overlay box the same way app.js does."""
    lx = pt[0] - 0.5
    ly = pt[1] - 0.5
    if flip_x:
        lx = -lx
    if flip_y:
        ly = -ly
    rad = math.radians(rotation_deg)
    c, s = math.cos(rad), math.sin(rad)
    rx = lx * c - ly * s
    ry = lx * s + ly * c
    return (rx + 0.5, ry + 0.5)


def _choose_arrow_orientation(
    tail: Tuple[float, float],
    tip: Tuple[float, float],
    desired_dir: Tuple[float, float],
) -> Tuple[bool, bool, float]:
    """
    Pick the cleanest (flipX, flipY, rotationDeg) combination so tail->tip matches desired_dir
    with minimal rotation (keeping curves natural and un-distorted).
    """
    best = (False, False, 0.0)
    best_cost = 1e9
    dx_want, dy_want = desired_dir
    want_ang = math.atan2(dy_want, dx_want)

    for fx in (False, True):
        for fy in (False, True):
            t0 = _transform_norm_point(tail, fx, fy, 0.0)
            t1 = _transform_norm_point(tip, fx, fy, 0.0)
            vx, vy = t1[0] - t0[0], t1[1] - t0[1]
            cur_ang = math.atan2(vy, vx)
            diff = math.degrees(want_ang - cur_ang)
            # Normalize to [-180, 180]
            while diff > 180:
                diff -= 360
            while diff < -180:
                diff += 360
            # Prefer smallest absolute rotation, tiny tie-breaker against unnecessary flips
            cost = abs(diff) + (2.0 if fx else 0.0) + (2.0 if fy else 0.0)
            if cost < best_cost:
                best_cost = cost
                best = (fx, fy, round(diff, 1))
    return best


def crop_ui_breakout(
    img_path: Path,
    crop_box: List[float],
    name: str,
    trim_margin: bool = False,
    debug_crops_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Crop a UI widget/card directly from a raw app screenshot using normalized
    coordinates [x0, y0, x1, y1] in 0.0..1.0 (or pixel coordinates if any > 1.0).
    Returns encoded PNG data URL + cropped dimensions + normalized box actually used.
    """
    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            "Pillow (PIL) is required for 'cropFrom'/'cropBox' UI breakout overlays."
        ) from exc

    if not img_path.is_file():
        raise FileNotFoundError(f"cropFrom image not found: {img_path}")
    if not isinstance(crop_box, (list, tuple)) or len(crop_box) != 4:
        raise ValueError("cropBox must be a 4-element list [x0, y0, x1, y1]")

    im = Image.open(img_path)
    w, h = im.size
    x0, y0, x1, y1 = [float(v) for v in crop_box]

    if max(abs(x0), abs(y0), abs(x1), abs(y1)) <= 1.0:
        px0 = max(0, min(w, int(round(x0 * w))))
        py0 = max(0, min(h, int(round(y0 * h))))
        px1 = max(0, min(w, int(round(x1 * w))))
        py1 = max(0, min(h, int(round(y1 * h))))
    else:
        px0 = max(0, min(w, int(round(x0))))
        py0 = max(0, min(h, int(round(y0))))
        px1 = max(0, min(w, int(round(x1))))
        py1 = max(0, min(h, int(round(y1))))

    if px1 <= px0 + 4 or py1 <= py0 + 4:
        raise ValueError(f"Invalid cropBox {crop_box} for {w}x{h} image -> ({px0},{py0},{px1},{py1})")

    cropped = im.crop((px0, py0, px1, py1))
    if trim_margin:
        cropped = trim_uniform_margin(cropped)

    if debug_crops_dir is not None:
        debug_crops_dir.mkdir(parents=True, exist_ok=True)
        cropped.save(debug_crops_dir / name, format="PNG")

    buf = io.BytesIO()
    cropped.save(buf, format="PNG", optimize=True)
    enc = encode_image_bytes(buf.getvalue(), name)
    enc["norm_box"] = (px0 / w, py0 / h, px1 / w, py1 / h)
    return enc


def resolve_path(raw_path: str, base_dir: Path) -> Path:
    p = Path(raw_path).expanduser()
    if p.is_absolute():
        return p
    return (base_dir / p).resolve()


def normalize_text_block(
    base_text: Dict[str, Any],
    slide_spec: Dict[str, Any],
    current_lang: str,
    project_langs: List[str],
) -> Dict[str, Any]:
    txt = deep_merge(base_text, slide_spec.get("text") or {})

    txt["headlineLanguages"] = list(project_langs)
    txt["subheadlineLanguages"] = list(project_langs)
    txt["currentHeadlineLang"] = current_lang
    txt["currentSubheadlineLang"] = current_lang

    headlines = dict(txt.get("headlines") or {})
    subheadlines = dict(txt.get("subheadlines") or {})

    if "headline" in slide_spec and slide_spec["headline"] is not None:
        headlines[current_lang] = str(slide_spec["headline"])
    if isinstance(slide_spec.get("headlines"), dict):
        for lang, val in slide_spec["headlines"].items():
            headlines[lang] = str(val)

    explicit_sub_enabled = "subheadlineEnabled" in (slide_spec.get("text") or {})
    if "subheadline" in slide_spec and slide_spec["subheadline"] is not None:
        sub_val = str(slide_spec["subheadline"])
        subheadlines[current_lang] = sub_val
        if not explicit_sub_enabled:
            txt["subheadlineEnabled"] = bool(sub_val.strip())
    if isinstance(slide_spec.get("subheadlines"), dict):
        for lang, val in slide_spec["subheadlines"].items():
            subheadlines[lang] = str(val)
        if not explicit_sub_enabled:
            txt["subheadlineEnabled"] = any(str(v).strip() for v in slide_spec["subheadlines"].values())

    for lang in project_langs:
        headlines.setdefault(lang, "")
        subheadlines.setdefault(lang, "")

    txt["headlines"] = headlines
    txt["subheadlines"] = subheadlines
    txt["headlineWeight"] = str(txt.get("headlineWeight", "800"))
    txt["subheadlineWeight"] = str(txt.get("subheadlineWeight", "700"))
    return txt


def fetch_iconify_svg(icon_id: str) -> str:
    """Fetch an SVG from Iconify API (e.g. 'ph:arrow-bend-right-down-bold') for inline embedding."""
    if ":" not in icon_id:
        raise ValueError(
            f"Invalid Iconify id {icon_id!r}; expected 'prefix:name' (e.g., 'ph:arrow-bend-right-down-bold')."
        )
    prefix, name = icon_id.split(":", 1)
    url = (
        "https://api.iconify.design/"
        f"{urllib.parse.quote(prefix)}/{urllib.parse.quote(name)}.svg"
    )
    raw = http_get_text(url, timeout=15).strip()
    if "<svg" not in raw:
        raise ValueError(f"Iconify returned non-SVG content for {icon_id!r}")
    return raw


def _apply_point_to(
    ol: Dict[str, Any],
    item: Dict[str, Any],
    aspect: float,
    canvas_dims: Tuple[int, int],
    ss_rect: Optional[Tuple[float, float, float, float]],
    geom_key: Optional[str],
) -> None:
    """
    Compute exact Screenshot Editor `x`, `y` (and optional `flipX`, `flipY`, `rotation`)
    so a vector arrow's tip points cleanly at a target on the screenshot or canvas.
    """
    pt_spec = item.get("pointTo")
    if not isinstance(pt_spec, dict):
        return

    cw, ch = canvas_dims
    if "screenshot" in pt_spec:
        if ss_rect is None:
            raise ValueError("pointTo.screenshot requires a slide screenshot image.")
        u, v = [float(c) for c in pt_spec["screenshot"]]
        tx = ss_rect[0] + u * ss_rect[2]
        ty = ss_rect[1] + v * ss_rect[3]
    elif "canvas" in pt_spec:
        u, v = [float(c) for c in pt_spec["canvas"]]
        tx = u * cw
        ty = v * ch
    else:
        raise ValueError("pointTo must specify 'screenshot': [u, v] or 'canvas': [cx, cy].")

    geom = ARROW_GEOMETRY.get(geom_key or "")
    tail = tuple(pt_spec["tail"]) if "tail" in pt_spec else (geom["tail"] if geom else (0.16, 0.78))
    tip = tuple(pt_spec["tip"]) if "tip" in pt_spec else (geom["tip"] if geom else (0.82, 0.28))

    from_dir_name = pt_spec.get("from")
    if (
        from_dir_name
        and "flipX" not in item
        and "flipY" not in item
        and "rotation" not in item
    ):
        desired = FROM_DIRECTION_VECTORS.get(str(from_dir_name).lower())
        if desired is None:
            raise ValueError(
                f"Unknown pointTo.from {from_dir_name!r}; expected one of {sorted(FROM_DIRECTION_VECTORS)}"
            )
        fx, fy, rot = _choose_arrow_orientation(tail, tip, desired)
        ol["flipX"] = fx
        ol["flipY"] = fy
        ol["rotation"] = rot

    fx = bool(ol.get("flipX", False))
    fy = bool(ol.get("flipY", False))
    rot = float(ol.get("rotation", 0.0))

    scale = float(ol.get("scale", 20)) / 100.0
    ol_w = cw * scale
    ol_h = aspect * ol_w

    t_tail = _transform_norm_point(tail, fx, fy, rot)
    t_tip = _transform_norm_point(tip, fx, fy, rot)

    # Back off along incoming tail->tip direction by gapPx so arrowhead sits beside target cleanly
    gap_px = float(pt_spec.get("gapPx", 18.0))
    dir_x = (t_tip[0] - t_tail[0]) * ol_w
    dir_y = (t_tip[1] - t_tail[1]) * ol_h
    dlen = math.hypot(dir_x, dir_y) or 1.0
    tip_target_x = tx - (dir_x / dlen) * gap_px
    tip_target_y = ty - (dir_y / dlen) * gap_px

    ol_left = tip_target_x - t_tip[0] * ol_w
    ol_top = tip_target_y - t_tip[1] * ol_h

    denom_x = cw - ol_w
    denom_y = ch - ol_h
    if abs(denom_x) > 1.0:
        ol["x"] = round(max(-50.0, min(150.0, (ol_left / denom_x) * 100.0)), 1)
    if abs(denom_y) > 1.0:
        ol["y"] = round(max(-50.0, min(150.0, (ol_top / denom_y) * 100.0)), 1)


def build_overlays(
    raw_overlays: List[Dict[str, Any]],
    base_dir: Path,
    default_source_image: Optional[Path] = None,
    canvas_dims: Tuple[int, int] = (1320, 2868),
    ss_rect: Optional[Tuple[float, float, float, float]] = None,
    debug_crops_dir: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    built: List[Dict[str, Any]] = []
    cw, ch = canvas_dims

    for idx, item in enumerate(raw_overlays):
        if isinstance(item.get("arrow"), dict):
            raise ValueError(
                f"Overlay {idx + 1}: Baked PNG 'arrow' specs are no longer supported. "
                "Use native vector library shapes (type='shape', shapeId='arrow-curved-up' | "
                "'arrow-loop' | 'arrow-dashed-curve' | 'arrow-straight') or online Iconify SVGs "
                "(type='svg', iconify='ph:arrow-bend-right-down-bold' | 'lucide:corner-down-right' | "
                "'tabler:arrow-curve-right') with `pointTo` for exact placement."
            )

        ol = deep_merge(DEFAULT_OVERLAY, item)
        is_vector = False
        aspect = 1.0
        geom_key: Optional[str] = None

        if item.get("type") == "shape" or item.get("shapeId"):
            is_vector = True
            ol["type"] = "shape"
            shape_id = str(item.get("shapeId") or "lightning-flash")
            ol["shapeId"] = shape_id
            geom_key = shape_id
            vb_w, vb_h, is_stroke, def_sw = BUILTIN_SHAPE_META.get(shape_id, (100.0, 100.0, False, 0.0))
            aspect = vb_h / vb_w

            ol.setdefault("name", shape_id)
            ol.setdefault("fillColor", "#FFD60A")
            ol.setdefault("strokeColor", "#FFFFFF")
            if "strokeWidth" in item and item["strokeWidth"] is not None:
                ol["strokeWidth"] = float(item["strokeWidth"])
            else:
                ol["strokeWidth"] = def_sw if is_stroke else 0
            ol.setdefault("opacity", 100)
            ol.setdefault("flipX", False)
            ol.setdefault("flipY", False)
            ol["cornerRadius"] = 0
            if "scale" not in item:
                ol["scale"] = 20
            if "shadow" not in item or "enabled" not in (item.get("shadow") or {}):
                # Vector shapes/arrows use crisp alpha-aware shadows; enable by default when pointing
                if isinstance(item.get("pointTo"), dict) or shape_id.startswith("arrow-"):
                    ol["shadow"] = {
                        "enabled": True,
                        "color": "#000000",
                        "blur": 18,
                        "opacity": 45,
                        "x": 0,
                        "y": 6,
                    }
                else:
                    ol["shadow"]["enabled"] = False
            ol.pop("imageSrc", None)
            _apply_point_to(ol, item, aspect, canvas_dims, ss_rect, geom_key)

        elif (
            item.get("type") == "svg"
            or item.get("svgContent")
            or item.get("svgFile")
            or item.get("iconify")
        ):
            is_vector = True
            ol["type"] = "svg"
            if item.get("svgFile"):
                svg_path = resolve_path(str(item["svgFile"]), base_dir)
                ol["svgContent"] = svg_path.read_text(encoding="utf-8").strip()
                ol.setdefault("name", svg_path.stem)
            elif item.get("iconify"):
                icon_id = str(item["iconify"]).strip()
                geom_key = icon_id
                ol["svgContent"] = fetch_iconify_svg(icon_id)
                short_name = icon_id.split(":", 1)[1] if ":" in icon_id else icon_id
                ol.setdefault("name", short_name)
                ol.setdefault("useCustomColor", True)
            else:
                ol["svgContent"] = str(item.get("svgContent") or "").strip()
                ol.setdefault("name", f"custom-svg-{idx + 1}")

            aspect = parse_svg_aspect(ol["svgContent"])
            ol.setdefault("useCustomColor", True if "currentColor" in ol["svgContent"] else False)
            ol.setdefault("fillColor", "#FFD60A")
            ol.setdefault("strokeColor", ol["fillColor"])
            if "strokeWidth" in item and item["strokeWidth"] is not None:
                ol["strokeWidth"] = float(item["strokeWidth"])
            ol.setdefault("opacity", 100)
            ol.setdefault("flipX", False)
            ol.setdefault("flipY", False)
            ol["cornerRadius"] = 0
            if "scale" not in item:
                ol["scale"] = 20
            if "shadow" not in item or "enabled" not in (item.get("shadow") or {}):
                if isinstance(item.get("pointTo"), dict) or "arrow" in str(ol.get("name", "")).lower():
                    ol["shadow"] = {
                        "enabled": True,
                        "color": "#000000",
                        "blur": 18,
                        "opacity": 45,
                        "x": 0,
                        "y": 6,
                    }
                else:
                    ol["shadow"]["enabled"] = False
            ol.pop("imageSrc", None)
            _apply_point_to(ol, item, aspect, canvas_dims, ss_rect, geom_key)

        elif "cropBox" in item:
            crop_src = item.get("cropFrom")
            src_path = resolve_path(crop_src, base_dir) if isinstance(crop_src, str) else default_source_image
            if src_path is None:
                raise ValueError(
                    f"Overlay {idx + 1} specifies 'cropBox' without 'cropFrom' or slide source image."
                )
            ol_name = str(item.get("name") or f"breakout-{idx + 1}.png")
            trim_margin = bool(item.get("trimMargin", False))
            encoded = crop_ui_breakout(
                src_path,
                item["cropBox"],
                ol_name,
                trim_margin=trim_margin,
                debug_crops_dir=debug_crops_dir,
            )
            ol["imageSrc"] = encoded["data_url"]
            ol["name"] = ol_name
            crop_w, crop_h = encoded["width"], encoded["height"]
            aspect = crop_h / max(1, crop_w)

            # Anchor breakout card accurately over its exact source widget on the phone screen
            anchor = item.get("anchorToCrop")
            if anchor is None:
                anchor = ("x" not in item) or ("y" not in item) or ("scale" not in item)
            if anchor and ss_rect is not None:
                nx0, ny0, nx1, ny1 = encoded["norm_box"]
                if "scale" not in item:
                    magnify = float(item.get("magnify", 1.24))
                    nat_w = (nx1 - nx0) * ss_rect[2]
                    auto_scale = (nat_w * magnify / cw) * 100.0
                    ol["scale"] = round(max(20.0, min(92.0, auto_scale)), 1)

                ol_w = cw * (float(ol["scale"]) / 100.0)
                ol_h = aspect * ol_w
                off_x = float(item.get("offsetX", 0.0)) / 100.0 * cw
                off_y = float(item.get("offsetY", 0.0)) / 100.0 * ch

                target_cx = ss_rect[0] + ((nx0 + nx1) / 2.0) * ss_rect[2] + off_x
                target_cy = ss_rect[1] + ((ny0 + ny1) / 2.0) * ss_rect[3] + off_y
                ol_left = target_cx - ol_w / 2.0
                ol_top = target_cy - ol_h / 2.0

                if "x" not in item or item.get("anchorToCrop") is True:
                    denom_x = cw - ol_w
                    if abs(denom_x) > 1.0:
                        ol["x"] = round(max(-50.0, min(150.0, (ol_left / denom_x) * 100.0)), 1)
                if "y" not in item or item.get("anchorToCrop") is True:
                    denom_y = ch - ol_h
                    if abs(denom_y) > 1.0:
                        ol["y"] = round(max(-50.0, min(150.0, (ol_top / denom_y) * 100.0)), 1)

        elif "image" in item and isinstance(item["image"], str):
            encoded = encode_image_file(resolve_path(item["image"], base_dir))
            ol["imageSrc"] = encoded["data_url"]
            ol.setdefault("name", encoded["name"])
        elif "imageSrc" in item and isinstance(item["imageSrc"], str) and not item["imageSrc"].startswith("data:"):
            encoded = encode_image_file(resolve_path(item["imageSrc"], base_dir))
            ol["imageSrc"] = encoded["data_url"]
            ol.setdefault("name", encoded["name"])

        # Strip helper-only keys so emitted overlay matches Screenshot Editor's native schema cleanly
        for helper_key in (
            "image",
            "cropFrom",
            "cropBox",
            "trimMargin",
            "anchorToCrop",
            "magnify",
            "offsetX",
            "offsetY",
            "pointTo",
            "svgFile",
            "iconify",
        ):
            ol.pop(helper_key, None)

        if not is_vector:
            ol.setdefault("name", f"overlay-{idx + 1}.png")
        built.append(ol)
    return built


def _compute_trimmed_norm_box(
    img_path: Path,
    crop_box: List[float],
    trim_margin: bool = False,
) -> Tuple[float, float, float, float]:
    """Convert cropBox [x0, y0, x1, y1] (normalized 0..1 or pixels) to normalized [nx0, ny0, nx1, ny1]."""
    if not isinstance(crop_box, (list, tuple)) or len(crop_box) != 4:
        raise ValueError("popout cropBox must be a 4-element list [x0, y0, x1, y1]")
    x0, y0, x1, y1 = [float(v) for v in crop_box]

    if not trim_margin and max(abs(x0), abs(y0), abs(x1), abs(y1)) <= 1.0:
        return (
            max(0.0, min(1.0, x0)),
            max(0.0, min(1.0, y0)),
            max(0.0, min(1.0, x1)),
            max(0.0, min(1.0, y1)),
        )

    try:
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            "Pillow (PIL) is required for pixel cropBox or trimMargin on popouts."
        ) from exc

    im = Image.open(img_path)
    w, h = im.size
    if max(abs(x0), abs(y0), abs(x1), abs(y1)) <= 1.0:
        px0 = max(0, min(w, int(round(x0 * w))))
        py0 = max(0, min(h, int(round(y0 * h))))
        px1 = max(0, min(w, int(round(x1 * w))))
        py1 = max(0, min(h, int(round(y1 * h))))
    else:
        px0 = max(0, min(w, int(round(x0))))
        py0 = max(0, min(h, int(round(y0))))
        px1 = max(0, min(w, int(round(x1))))
        py1 = max(0, min(h, int(round(y1))))

    if trim_margin:
        cropped = im.crop((px0, py0, px1, py1))
        trimmed = trim_uniform_margin(cropped)
        # Estimate symmetric trim delta if trimmed shrank the crop
        tw, th = trimmed.size
        dw = (px1 - px0) - tw
        dh = (py1 - py0) - th
        if dw > 0:
            px0 += dw // 2
            px1 = px0 + tw
        if dh > 0:
            py0 += dh // 2
            py1 = py0 + th

    return (px0 / w, py0 / h, px1 / w, py1 / h)


def build_popouts(
    raw_popouts: List[Dict[str, Any]],
    source_image: Optional[Path] = None,
    canvas_dims: Tuple[int, int] = (1320, 2868),
    ss_rect: Optional[Tuple[float, float, float, float]] = None,
) -> List[Dict[str, Any]]:
    """
    Build native Screenshot Editor `popouts[]` entries (live-cropped from the slide's
    source screenshot with zero duplicated PNG bytes).

    Supports either explicit `cropX`/`cropY`/`cropWidth`/`cropHeight` (0..100%)
    OR `cropBox: [x0, y0, x1, y1]` (0..1 fractions) with optional `trimMargin: true`,
    `anchorToCrop: true` (default when x/y/width omitted), `magnify` (default 1.24),
    and `offsetX`/`offsetY` (% of canvas).
    """
    built: List[Dict[str, Any]] = []
    cw, ch = canvas_dims

    for item in raw_popouts:
        if not isinstance(item, dict):
            raise ValueError("Each popout entry must be an object.")
        p = deep_merge(DEFAULT_POPOUT, item)
        p["id"] = str(item.get("id") or uuid.uuid4())

        if "cropBox" in item:
            if source_image is None:
                raise ValueError("Popout specifies 'cropBox' without a slide source image.")
            nx0, ny0, nx1, ny1 = _compute_trimmed_norm_box(
                source_image,
                item["cropBox"],
                trim_margin=bool(item.get("trimMargin", False)),
            )
            p["cropX"] = round(nx0 * 100.0, 2)
            p["cropY"] = round(ny0 * 100.0, 2)
            p["cropWidth"] = round(max(5.0, min(100.0 - p["cropX"], (nx1 - nx0) * 100.0)), 2)
            p["cropHeight"] = round(max(5.0, min(100.0 - p["cropY"], (ny1 - ny0) * 100.0)), 2)

        anchor = item.get("anchorToCrop")
        if anchor is None:
            anchor = ("x" not in item) or ("y" not in item) or ("width" not in item)

        if anchor and ss_rect is not None:
            crop_x = float(p["cropX"])
            crop_y = float(p["cropY"])
            crop_w = float(p["cropWidth"])
            crop_h = float(p["cropHeight"])

            if "width" not in item:
                magnify = float(item.get("magnify", 1.24))
                nat_w = (crop_w / 100.0) * ss_rect[2]
                auto_w = (nat_w * magnify / cw) * 100.0
                p["width"] = round(max(5.0, min(130.0, auto_w)), 1)

            off_x = float(item.get("offsetX", 0.0)) / 100.0 * cw
            off_y = float(item.get("offsetY", 0.0)) / 100.0 * ch
            target_cx = ss_rect[0] + ((crop_x + crop_w / 2.0) / 100.0) * ss_rect[2] + off_x
            target_cy = ss_rect[1] + ((crop_y + crop_h / 2.0) / 100.0) * ss_rect[3] + off_y

            if "x" not in item or item.get("anchorToCrop") is True:
                p["x"] = round(max(0.0, min(100.0, (target_cx / cw) * 100.0)), 1)
            if "y" not in item or item.get("anchorToCrop") is True:
                p["y"] = round(max(0.0, min(100.0, (target_cy / ch) * 100.0)), 1)

        for helper_key in ("cropBox", "trimMargin", "anchorToCrop", "magnify", "offsetX", "offsetY"):
            p.pop(helper_key, None)

        built.append(p)
    return built


def build_project(
    spec: Dict[str, Any],
    base_dir: Path,
    debug_crops_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    project_name = str(spec.get("projectName") or spec.get("name") or "App Screenshots").strip()
    output_device = str(spec.get("outputDevice") or "iphone-6.9")

    default_w, default_h = DEVICE_DIMENSIONS.get(output_device, (1320, 2868))
    custom_width = int(spec.get("customWidth", default_w))
    custom_height = int(spec.get("customHeight", default_h))
    canvas_dims = (custom_width, custom_height) if output_device == "custom" else (default_w, default_h)

    current_lang = str(spec.get("currentLanguage") or "en")
    project_langs = list(spec.get("projectLanguages") or [current_lang])
    if current_lang not in project_langs:
        project_langs.insert(0, current_lang)

    spec_defaults = spec.get("defaults") or {}
    default_bg = deep_merge(DEFAULT_BACKGROUND, spec_defaults.get("background") or {})
    default_bg["image"] = None
    default_ss = deep_merge(DEFAULT_SCREENSHOT, spec_defaults.get("screenshot") or {})
    default_ss["overlays"] = build_overlays(
        default_ss.get("overlays") or [],
        base_dir,
        canvas_dims=canvas_dims,
        debug_crops_dir=debug_crops_dir,
    )
    default_txt = normalize_text_block(
        DEFAULT_TEXT,
        {"text": spec_defaults.get("text") or {}},
        current_lang,
        project_langs,
    )

    slides_in = spec.get("slides")
    if not isinstance(slides_in, list) or not slides_in:
        raise ValueError("Spec must define a non-empty 'slides' array.")

    screenshots: List[Dict[str, Any]] = []
    for idx, slide in enumerate(slides_in):
        if not isinstance(slide, dict):
            raise ValueError(f"Slide {idx + 1} must be an object.")

        localized_images: Dict[str, Dict[str, str]] = {}
        primary_dims: Optional[Tuple[int, int]] = None
        primary_name: Optional[str] = None
        primary_source_path: Optional[Path] = None

        if isinstance(slide.get("localizedImages"), dict) and slide["localizedImages"]:
            for lang, raw_path in slide["localizedImages"].items():
                img_path = resolve_path(str(raw_path), base_dir)
                encoded = encode_image_file(img_path)
                localized_images[lang] = {
                    "src": encoded["data_url"],
                    "name": encoded["name"],
                }
                if lang == current_lang or primary_dims is None:
                    primary_dims = (encoded["width"], encoded["height"])
                    primary_name = encoded["name"]
                    primary_source_path = img_path
                if lang not in project_langs:
                    project_langs.append(lang)
        elif slide.get("image"):
            img_path = resolve_path(str(slide["image"]), base_dir)
            encoded = encode_image_file(img_path)
            localized_images[current_lang] = {
                "src": encoded["data_url"],
                "name": encoded["name"],
            }
            primary_dims = (encoded["width"], encoded["height"])
            primary_name = encoded["name"]
            primary_source_path = img_path
        else:
            raise ValueError(f"Slide {idx + 1} must provide 'image' or 'localizedImages'.")

        slide_name = str(slide.get("name") or primary_name or f"slide-{idx + 1}.png")
        assert primary_dims is not None
        device_type = str(
            slide.get("deviceType")
            or ("iPad" if (primary_dims[0] / primary_dims[1]) > 0.6 else "iPhone")
        )

        # Background
        bg = deep_merge(default_bg, slide.get("background") or {})
        bg["image"] = None
        if bg.get("type") == "image":
            raise ValueError(
                f"Slide {idx + 1}: background.type='image' does not persist in Screenshot Editor. "
                "Use 'gradient' or 'solid'."
            )

        # Screenshot layout
        ss_override = copy.deepcopy(slide.get("screenshot") or {})
        preset_name = slide.get("preset") or ss_override.pop("preset", None)
        ss = copy.deepcopy(default_ss)
        if preset_name:
            if preset_name not in POSITION_PRESETS:
                raise ValueError(
                    f"Slide {idx + 1}: unknown preset {preset_name!r} "
                    f"(valid: {sorted(POSITION_PRESETS)})"
                )
            ss = deep_merge(ss, POSITION_PRESETS[preset_name])
        ss = deep_merge(ss, ss_override)

        ss_rect = compute_screenshot_rect(canvas_dims, primary_dims, ss)
        raw_overlays = slide.get("overlays")
        if raw_overlays is None:
            raw_overlays = ss_override.get("overlays")
        if raw_overlays is not None:
            ss["overlays"] = build_overlays(
                raw_overlays,
                base_dir,
                default_source_image=primary_source_path,
                canvas_dims=canvas_dims,
                ss_rect=ss_rect,
                debug_crops_dir=debug_crops_dir,
            )
        else:
            ss["overlays"] = copy.deepcopy(default_ss.get("overlays") or [])

        # Text
        txt = normalize_text_block(default_txt, slide, current_lang, project_langs)

        # Popouts (native live-cropped magnified UI breakouts)
        raw_popouts = slide.get("popouts") or []
        popouts = build_popouts(
            raw_popouts,
            source_image=primary_source_path,
            canvas_dims=canvas_dims,
            ss_rect=ss_rect,
        )

        screenshots.append(
            {
                "name": slide_name,
                "deviceType": device_type,
                "localizedImages": localized_images,
                "background": bg,
                "screenshot": ss,
                "text": txt,
                "popouts": popouts,
                "overrides": {},
            }
        )

    default_txt["headlineLanguages"] = list(project_langs)
    default_txt["subheadlineLanguages"] = list(project_langs)
    for lang in project_langs:
        default_txt["headlines"].setdefault(lang, "")
        default_txt["subheadlines"].setdefault(lang, "")

    exported_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    return {
        "version": 1,
        "exportedAt": exported_at,
        "appVersion": "yuzu.shot 1.0",
        "project": {
            "name": project_name,
            "formatVersion": 2,
        },
        "state": {
            "screenshots": screenshots,
            "outputDevice": output_device,
            "customWidth": custom_width,
            "customHeight": custom_height,
            "currentLanguage": current_lang,
            "projectLanguages": project_langs,
            "defaults": {
                "background": default_bg,
                "screenshot": default_ss,
                "text": default_txt,
                "popouts": [],
            },
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a native, self-contained .screenshotproject file from a campaign spec JSON."
    )
    parser.add_argument("--spec", required=True, type=Path, help="Path to campaign specification JSON")
    parser.add_argument("--out", required=True, type=Path, help="Output .screenshotproject file path")
    parser.add_argument(
        "--debug-crops",
        type=Path,
        default=None,
        help="Optional scratch directory to dump cropped breakout PNGs for visual QA before delivery.",
    )
    parser.add_argument(
        "--no-validate",
        action="store_true",
        help="Skip built-in validation (not recommended).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail if validation produces any warnings.",
    )
    args = parser.parse_args()

    spec_path = args.spec.resolve()
    if not spec_path.is_file():
        print(f"ERROR: Spec file not found: {spec_path}", file=sys.stderr)
        return 1

    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    project_data = build_project(spec, spec_path.parent, debug_crops_dir=args.debug_crops)

    if not args.no_validate:
        errors, warnings, _ = validate_project_data(project_data)
        if warnings:
            print(f"Validation warnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - WARN: {w}")
        if errors:
            print(f"Validation errors ({len(errors)}):", file=sys.stderr)
            for e in errors:
                print(f"  - ERROR: {e}", file=sys.stderr)
            return 1
        if args.strict and warnings:
            print("FAILED: --strict enabled and warnings were found.", file=sys.stderr)
            return 1

    out_path = args.out
    if out_path.suffix != ".screenshotproject":
        print(
            f"WARN: Output path {out_path} does not end with '.screenshotproject'.",
            file=sys.stderr,
        )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(project_data, indent=2), encoding="utf-8")
    size_mb = out_path.stat().st_size / (1024 * 1024)
    slide_count = len(project_data["state"]["screenshots"])
    print(f"Wrote {out_path} ({size_mb:.2f} MB, {slide_count} slides).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
