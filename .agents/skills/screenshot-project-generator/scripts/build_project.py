#!/usr/bin/env python3
"""
Build a native, self-contained Screenshot Editor (yuzu.shot) `.screenshotproject` file
from a campaign specification JSON and raw screenshot image files.

Supports:
- Two-tier heroic typography (giant ALL-CAPS opening action verb in `headline` +
  bold ALL-CAPS connected continuation in `subheadline`, or single-block headline)
- Native base64 embedding of raw screenshots & multi-language `localizedImages`
- Native editable UI breakout overlays cropped directly from raw screenshots
  (`cropFrom` + normalized `cropBox: [x0, y0, x1, y1]`)
- Native editable curved callout arrow overlays rendered as anti-aliased transparent
  PNGs (`arrow: { from, to, curve, color, strokeWidth, ... }`) with `shadow.enabled: false`
  so Screenshot Editor does not paint a solid black box behind transparent PNGs

Pure Python 3 standard library for core project building; uses Pillow (PIL) when
generating cropped UI breakout cards or curved callout arrow PNG overlays.
"""

from __future__ import annotations

import argparse
import base64
import copy
import datetime as dt
import io
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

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
    # Calibrated studio full-device framing matching top-converting App Store grids
    "studio-full": {"scale": 72, "x": 50, "y": 95, "rotation": 0, "perspective": 0},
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

# Heroic two-tier typography defaults calibrated for 1320x2868 (iPhone 6.9")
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


def _hex_to_rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected 6-digit hex color, got {hex_color!r}")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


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
    """Read an image file, validate its bytes, and return data URL + dimensions."""
    if not img_path.is_file():
        raise FileNotFoundError(f"Image file not found: {img_path}")
    return encode_image_bytes(img_path.read_bytes(), img_path.name)


def crop_ui_breakout(
    img_path: Path,
    crop_box: List[float],
    name: str,
) -> Dict[str, Any]:
    """
    Crop a UI widget/card directly from a raw app screenshot using normalized
    coordinates [x0, y0, x1, y1] in 0.0..1.0 (or pixel coordinates if any > 1.0).
    Returns encoded PNG data URL + cropped dimensions.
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

    # Interpret values <= 1.0 as normalized fractions; > 1.0 as absolute pixels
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
    buf = io.BytesIO()
    cropped.save(buf, format="PNG", optimize=True)
    return encode_image_bytes(buf.getvalue(), name)


def render_curved_arrow_png(arrow_spec: Dict[str, Any], name: str) -> Dict[str, Any]:
    """
    Render a smooth, 4x-supersampled anti-aliased curved callout arrow onto a
    transparent RGBA PNG.

    arrow_spec fields (all coordinates normalized 0..1 inside the arrow box):
      - from: [x0, y0] (default [0.08, 0.22])
      - to: [x1, y1] (default [0.85, 0.85])
      - control: optional [cx, cy] quadratic Bezier control point; if omitted,
        computed from `curve` (float, default -0.35; negative bows upward/rightward)
      - curve: float curvature factor (default -0.38)
      - color: 6-digit hex color (default "#ff1e1e")
      - strokeWidth: stroke width in px at 600px reference width (default 22)
      - headLength: arrowhead wing length in px (default 74)
      - headAngleDeg: half-angle of V arrowhead in degrees (default 34)
      - width: output PNG width in px (default 600)
      - height: output PNG height in px (default 420)
      - softShadow: bool, bake subtle drop shadow into alpha PNG (default True)
    """
    try:
        from PIL import Image, ImageDraw, ImageFilter
    except ImportError as exc:
        raise RuntimeError(
            "Pillow (PIL) is required for 'arrow' curved callout overlays."
        ) from exc

    out_w = int(arrow_spec.get("width", 600))
    out_h = int(arrow_spec.get("height", 420))
    ss = 4  # 4x supersampling for crisp anti-aliased curves
    w, h = out_w * ss, out_h * ss

    p0_in = arrow_spec.get("from", [0.08, 0.25])
    p2_in = arrow_spec.get("to", [0.84, 0.84])
    x0, y0 = float(p0_in[0]) * w, float(p0_in[1]) * h
    x2, y2 = float(p2_in[0]) * w, float(p2_in[1]) * h

    if "control" in arrow_spec and arrow_spec["control"] is not None:
        cx = float(arrow_spec["control"][0]) * w
        cy = float(arrow_spec["control"][1]) * h
    else:
        curve = float(arrow_spec.get("curve", -0.38))
        mx, my = (x0 + x2) / 2.0, (y0 + y2) / 2.0
        dx, dy = x2 - x0, y2 - y0
        # Perpendicular vector
        px, py = -dy, dx
        cx = mx + px * curve
        cy = my + py * curve

    stroke_w = max(4, int(round(float(arrow_spec.get("strokeWidth", 22)) * ss)))
    head_len = float(arrow_spec.get("headLength", 78)) * ss
    head_ang = math.radians(float(arrow_spec.get("headAngleDeg", 34)))
    color_rgba = _hex_to_rgba(str(arrow_spec.get("color", "#ff1e1e")), 255)
    soft_shadow = bool(arrow_spec.get("softShadow", True))

    # Sample quadratic Bezier curve densely
    steps = 120
    pts: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * x0 + 2 * mt * t * cx + t * t * x2
        by = mt * mt * y0 + 2 * mt * t * cy + t * t * y2
        pts.append((bx, by))

    # Tangent at tip t=1 is direction from control point to p2
    tx, ty = x2 - cx, y2 - cy
    tlen = math.hypot(tx, ty) or 1.0
    ux, uy = tx / tlen, ty / tlen
    base_angle = math.atan2(-uy, -ux)  # pointing backward along shaft

    wing1 = (
        x2 + math.cos(base_angle + head_ang) * head_len,
        y2 + math.sin(base_angle + head_ang) * head_len,
    )
    wing2 = (
        x2 + math.cos(base_angle - head_ang) * head_len,
        y2 + math.sin(base_angle - head_ang) * head_len,
    )

    def draw_stroke(layer: Image.Image, fill: Tuple[int, int, int, int], offset: Tuple[float, float] = (0.0, 0.0)) -> None:
        ox, oy = offset
        d = ImageDraw.Draw(layer)
        r = stroke_w / 2.0
        shifted_pts = [(px + ox, py + oy) for px, py in pts]
        d.line(shifted_pts, fill=fill, width=stroke_w, joint="curve")
        # Round caps on shaft start/end and arrowhead wings
        for px, py in (shifted_pts[0], shifted_pts[-1]):
            d.ellipse([px - r, py - r, px + r, py + r], fill=fill)
        for wing in (wing1, wing2):
            wx, wy = wing[0] + ox, wing[1] + oy
            ex, ey = x2 + ox, y2 + oy
            d.line([(ex, ey), (wx, wy)], fill=fill, width=stroke_w)
            d.ellipse([wx - r, wy - r, wx + r, wy + r], fill=fill)
            d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=fill)

    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if soft_shadow:
        shadow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw_stroke(shadow_layer, (0, 0, 0, 110), offset=(0.0, 10.0 * ss))
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=9 * ss))
        canvas = Image.alpha_composite(canvas, shadow_layer)

    fg_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_stroke(fg_layer, color_rgba)
    canvas = Image.alpha_composite(canvas, fg_layer)

    final_img = canvas.resize((out_w, out_h), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    final_img.save(buf, format="PNG", optimize=True)
    return encode_image_bytes(buf.getvalue(), name)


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

    # Normalize language arrays & active language
    txt["headlineLanguages"] = list(project_langs)
    txt["subheadlineLanguages"] = list(project_langs)
    txt["currentHeadlineLang"] = current_lang
    txt["currentSubheadlineLang"] = current_lang

    headlines = dict(txt.get("headlines") or {})
    subheadlines = dict(txt.get("subheadlines") or {})

    # Shorthand fields on slide: headline, headlines, subheadline, subheadlines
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

    # Weights must be strings
    txt["headlineWeight"] = str(txt.get("headlineWeight", "800"))
    txt["subheadlineWeight"] = str(txt.get("subheadlineWeight", "700"))

    return txt


def fetch_iconify_svg(icon_id: str) -> str:
    """Fetch an SVG from Iconify API (e.g. 'mdi:flash') for inline embedding."""
    import urllib.parse
    import urllib.request

    if ":" not in icon_id:
        raise ValueError(f"Invalid Iconify id {icon_id!r}; expected 'prefix:name' (e.g., 'mdi:flash').")
    prefix, name = icon_id.split(":", 1)
    url = (
        "https://api.iconify.design/"
        f"{urllib.parse.quote(prefix)}/{urllib.parse.quote(name)}.svg"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "yuzu.shot-build-project/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = resp.read().decode("utf-8", errors="replace").strip()
    if "<svg" not in raw:
        raise ValueError(f"Iconify returned non-SVG content for {icon_id!r}")
    return raw


def build_overlays(
    raw_overlays: List[Dict[str, Any]],
    base_dir: Path,
    default_source_image: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    built: List[Dict[str, Any]] = []
    for idx, item in enumerate(raw_overlays):
        ol = deep_merge(DEFAULT_OVERLAY, item)
        is_transparent_art = False
        is_vector = False

        if item.get("type") == "shape" or item.get("shapeId"):
            # Built-in vector shape from elements-library.js
            is_vector = True
            ol["type"] = "shape"
            ol["shapeId"] = str(item.get("shapeId") or "lightning-flash")
            ol.setdefault("name", ol["shapeId"])
            ol.setdefault("fillColor", "#FFFFFF")
            ol.setdefault("strokeColor", "#FFFFFF")
            ol.setdefault("strokeWidth", 0)
            ol.setdefault("opacity", 100)
            ol.setdefault("flipX", False)
            ol.setdefault("flipY", False)
            ol["cornerRadius"] = 0
            if "shadow" not in item or "enabled" not in (item.get("shadow") or {}):
                ol["shadow"]["enabled"] = False
            ol.pop("imageSrc", None)
        elif (
            item.get("type") == "svg"
            or item.get("svgContent")
            or item.get("svgFile")
            or item.get("iconify")
        ):
            # Self-contained inline SVG overlay (custom SVG, local .svg file, or fetched Iconify icon)
            is_vector = True
            ol["type"] = "svg"
            if item.get("svgFile"):
                svg_path = resolve_path(str(item["svgFile"]), base_dir)
                svg_text = svg_path.read_text(encoding="utf-8").strip()
                ol["svgContent"] = svg_text
                ol.setdefault("name", svg_path.stem)
            elif item.get("iconify"):
                icon_id = str(item["iconify"]).strip()
                ol["svgContent"] = fetch_iconify_svg(icon_id)
                short_name = icon_id.split(":", 1)[1] if ":" in icon_id else icon_id
                ol.setdefault("name", short_name)
                ol.setdefault("useCustomColor", True)
            else:
                ol["svgContent"] = str(item.get("svgContent") or "").strip()
                ol.setdefault("name", f"custom-svg-{idx + 1}")

            ol.setdefault("useCustomColor", True if "currentColor" in ol["svgContent"] else False)
            ol.setdefault("fillColor", "#FFFFFF")
            ol.setdefault("strokeColor", ol["fillColor"])
            if "strokeWidth" in item and item["strokeWidth"] is not None:
                ol["strokeWidth"] = float(item["strokeWidth"])
            ol.setdefault("opacity", 100)
            ol.setdefault("flipX", False)
            ol.setdefault("flipY", False)
            ol["cornerRadius"] = 0
            if "shadow" not in item or "enabled" not in (item.get("shadow") or {}):
                ol["shadow"]["enabled"] = False
            ol.pop("imageSrc", None)
        elif isinstance(item.get("arrow"), dict):
            # Programmatically rendered curved callout arrow overlay
            ol_name = str(item.get("name") or f"callout-arrow-{idx + 1}.png")
            encoded = render_curved_arrow_png(item["arrow"], ol_name)
            ol["imageSrc"] = encoded["data_url"]
            ol["name"] = ol_name
            is_transparent_art = True
            # Enforce shadow.enabled=False and cornerRadius=0 unless explicitly overridden
            if "cornerRadius" not in item:
                ol["cornerRadius"] = 0
            if "shadow" not in item or "enabled" not in (item.get("shadow") or {}):
                ol["shadow"]["enabled"] = False
        elif "cropBox" in item:
            # UI breakout crop directly from raw app screenshot
            crop_src = item.get("cropFrom")
            src_path = resolve_path(crop_src, base_dir) if isinstance(crop_src, str) else default_source_image
            if src_path is None:
                raise ValueError(
                    f"Overlay {idx + 1} specifies 'cropBox' without 'cropFrom' or slide source image."
                )
            ol_name = str(item.get("name") or f"breakout-{idx + 1}.png")
            encoded = crop_ui_breakout(src_path, item["cropBox"], ol_name)
            ol["imageSrc"] = encoded["data_url"]
            ol["name"] = ol_name
        elif "image" in item and isinstance(item["image"], str):
            encoded = encode_image_file(resolve_path(item["image"], base_dir))
            ol["imageSrc"] = encoded["data_url"]
            ol.setdefault("name", encoded["name"])
        elif "imageSrc" in item and isinstance(item["imageSrc"], str) and not item["imageSrc"].startswith("data:"):
            encoded = encode_image_file(resolve_path(item["imageSrc"], base_dir))
            ol["imageSrc"] = encoded["data_url"]
            ol.setdefault("name", encoded["name"])

        # Strip helper-only keys so emitted overlay matches Screenshot Editor's native schema cleanly
        for helper_key in ("image", "cropFrom", "cropBox", "arrow", "svgFile", "iconify"):
            ol.pop(helper_key, None)

        if is_transparent_art and ol.get("shadow", {}).get("enabled"):
            # Guard against Screenshot Editor's opaque-rect shadow bug on transparent overlays
            ol["shadow"]["enabled"] = False

        if not is_vector:
            ol.setdefault("name", f"overlay-{idx + 1}.png")
        built.append(ol)
    return built


def build_project(spec: Dict[str, Any], base_dir: Path) -> Dict[str, Any]:
    project_name = str(spec.get("projectName") or spec.get("name") or "App Screenshots").strip()
    output_device = str(spec.get("outputDevice") or "iphone-6.9")

    default_w, default_h = DEVICE_DIMENSIONS.get(output_device, (1320, 2868))
    custom_width = int(spec.get("customWidth", default_w))
    custom_height = int(spec.get("customHeight", default_h))

    current_lang = str(spec.get("currentLanguage") or "en")
    project_langs = list(spec.get("projectLanguages") or [current_lang])
    if current_lang not in project_langs:
        project_langs.insert(0, current_lang)

    spec_defaults = spec.get("defaults") or {}
    default_bg = deep_merge(DEFAULT_BACKGROUND, spec_defaults.get("background") or {})
    default_bg["image"] = None
    default_ss = deep_merge(DEFAULT_SCREENSHOT, spec_defaults.get("screenshot") or {})
    default_ss["overlays"] = build_overlays(default_ss.get("overlays") or [], base_dir)
    default_txt = normalize_text_block(
        DEFAULT_TEXT,
        {"text": spec_defaults.get("text") or {}},
        current_lang,
        project_langs,
    )

    slides_spec = spec.get("slides") or spec.get("screenshots") or []
    if not isinstance(slides_spec, list) or not slides_spec:
        raise ValueError("Campaign spec must include a non-empty 'slides' array.")

    screenshots_out: List[Dict[str, Any]] = []
    for idx, slide in enumerate(slides_spec):
        loc_map_in: Dict[str, str] = {}
        if isinstance(slide.get("localizedImages"), dict) and slide["localizedImages"]:
            for lang, path_or_obj in slide["localizedImages"].items():
                if isinstance(path_or_obj, str):
                    loc_map_in[lang] = path_or_obj
                elif isinstance(path_or_obj, dict) and path_or_obj.get("path"):
                    loc_map_in[lang] = path_or_obj["path"]
        elif isinstance(slide.get("image"), str):
            loc_map_in[current_lang] = slide["image"]
        else:
            raise ValueError(f"Slide {idx + 1} must specify 'image' or 'localizedImages'.")

        localized_images: Dict[str, Dict[str, str]] = {}
        primary_dims = (1320, 2868)
        primary_name = f"slide_{idx + 1:02d}.png"
        primary_source_path: Optional[Path] = None

        for lang, raw_img_path in loc_map_in.items():
            if lang not in project_langs:
                project_langs.append(lang)
            resolved = resolve_path(raw_img_path, base_dir)
            encoded = encode_image_file(resolved)
            localized_images[lang] = {
                "src": encoded["data_url"],
                "name": encoded["name"],
            }
            if lang == current_lang or len(localized_images) == 1:
                primary_dims = (encoded["width"], encoded["height"])
                primary_name = encoded["name"]
                primary_source_path = resolved

        ratio = primary_dims[0] / primary_dims[1]
        device_type = slide.get("deviceType") or ("iPad" if ratio > 0.6 else "iPhone")

        # Background
        bg = deep_merge(default_bg, slide.get("background") or {})
        bg["image"] = None

        # Screenshot settings (optional preset applied before explicit overrides)
        ss = copy.deepcopy(default_ss)
        preset_name = slide.get("preset")
        if preset_name:
            if preset_name not in POSITION_PRESETS:
                raise ValueError(
                    f"Slide {idx + 1}: unknown preset {preset_name!r} "
                    f"(valid: {sorted(POSITION_PRESETS)})"
                )
            ss = deep_merge(ss, POSITION_PRESETS[preset_name])
        if slide.get("screenshot"):
            ss = deep_merge(ss, slide["screenshot"])

        # Overlays (can be specified on slide['overlays'] or slide['screenshot']['overlays'])
        raw_overlays = slide.get("overlays")
        if raw_overlays is None:
            raw_overlays = (slide.get("screenshot") or {}).get("overlays")
        if raw_overlays is not None:
            ss["overlays"] = build_overlays(raw_overlays, base_dir, default_source_image=primary_source_path)
        else:
            ss["overlays"] = copy.deepcopy(default_ss["overlays"])

        # Text
        txt = normalize_text_block(default_txt, slide, current_lang, project_langs)

        screenshots_out.append(
            {
                "name": str(slide.get("name") or primary_name),
                "deviceType": device_type,
                "localizedImages": localized_images,
                "background": bg,
                "screenshot": ss,
                "text": txt,
                "overrides": {},
            }
        )

    # Sync language lists across defaults and all slides
    default_txt["headlineLanguages"] = list(project_langs)
    default_txt["subheadlineLanguages"] = list(project_langs)
    for lang in project_langs:
        default_txt["headlines"].setdefault(lang, "")
        default_txt["subheadlines"].setdefault(lang, "")
    for s in screenshots_out:
        s["text"]["headlineLanguages"] = list(project_langs)
        s["text"]["subheadlineLanguages"] = list(project_langs)
        for lang in project_langs:
            s["text"]["headlines"].setdefault(lang, "")
            s["text"]["subheadlines"].setdefault(lang, "")

    return {
        "version": 1,
        "exportedAt": dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
        "appVersion": "yuzu.shot 1.0",
        "project": {
            "name": project_name,
            "formatVersion": 2,
        },
        "state": {
            "screenshots": screenshots_out,
            "outputDevice": output_device,
            "customWidth": custom_width,
            "customHeight": custom_height,
            "currentLanguage": current_lang,
            "projectLanguages": project_langs,
            "defaults": {
                "background": default_bg,
                "screenshot": default_ss,
                "text": default_txt,
            },
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a native self-contained .screenshotproject file for Screenshot Editor."
    )
    parser.add_argument("--spec", required=True, type=Path, help="Path to campaign specification JSON")
    parser.add_argument("--out", required=True, type=Path, help="Output .screenshotproject file path")
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=None,
        help="Base directory for resolving relative image paths (defaults to spec file's directory).",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="Write minified JSON instead of 2-space indented JSON.",
    )
    args = parser.parse_args()

    if not args.spec.is_file():
        print(f"ERROR: Spec file not found: {args.spec}", file=sys.stderr)
        return 1

    base_dir = args.base_dir.resolve() if args.base_dir else args.spec.resolve().parent
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    project = build_project(spec, base_dir)

    errors, warnings, summaries = validate_project_data(project)
    if warnings:
        print(f"Warnings ({len(warnings)}):")
        for w in warnings:
            print(f"  - WARN: {w}")
    if errors:
        print(f"Validation failed with {len(errors)} error(s):", file=sys.stderr)
        for e in errors:
            print(f"  - ERROR: {e}", file=sys.stderr)
        return 1

    out_path = args.out
    if out_path.suffix != ".screenshotproject":
        print(
            f"WARN: Output path {out_path} does not end with .screenshotproject",
            file=sys.stderr,
        )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    indent = None if args.compact else 2
    out_path.write_text(json.dumps(project, indent=indent, ensure_ascii=False), encoding="utf-8")

    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(
        f"SUCCESS: Wrote {out_path} ({size_mb:.2f} MB, {len(summaries)} slide(s), "
        f"device={project['state']['outputDevice']})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
