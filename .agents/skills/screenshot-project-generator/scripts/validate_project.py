#!/usr/bin/env python3
"""
Validate a native Screenshot Editor (yuzu.shot) `.screenshotproject` file.

Checks JSON structure, top-level versioning, supported output dimensions,
embedded base64 image integrity (PNG/JPEG/WebP/GIF headers), strict hex color
formats, typography syntax, language alignment, overlay hydration safety,
slider bounds, and 2D text-vs-screenshot overlap heuristics.

Pure Python 3 standard library (no external dependencies).
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import struct
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEVICE_DIMENSIONS: Dict[str, Tuple[int, int]] = {
    "iphone-6.9": (1320, 2868),
    "iphone-6.7": (1290, 2796),
    "iphone-6.5": (1284, 2778),
    "iphone-5.5": (1242, 2208),
    "ipad-12.9": (2048, 2732),
    "ipad-11": (1668, 2388),
    "android-phone": (1080, 1920),
    "android-phone-hd": (1440, 2560),
    "android-tablet-7": (1200, 1920),
    "android-tablet-10": (1600, 2560),
    "web-og": (1200, 630),
    "web-twitter": (1200, 675),
    "web-hero": (1920, 1080),
    "web-feature": (1024, 500),
}

SUPPORTED_LANGUAGES = {
    "en", "en-gb", "de", "fr", "es", "it", "pt", "pt-br", "nl", "ru",
    "ja", "ko", "zh", "zh-tw", "ar", "hi", "tr", "pl", "sv", "da",
    "no", "fi", "th", "vi", "id", "uk",
}

SYSTEM_FONT_VALUES = {
    "-apple-system, BlinkMacSystemFont, 'SF Pro Display'",
    "'SF Pro Rounded', -apple-system",
    "'Helvetica Neue', Helvetica",
    "'Avenir Next', Avenir",
    "Georgia, serif",
    "Arial, sans-serif",
    "'Times New Roman', serif",
    "'Courier New', monospace",
    "Verdana, sans-serif",
    "'Trebuchet MS', sans-serif",
}

VALID_WEIGHTS = {"300", "400", "500", "600", "700", "800", "900"}
HEX6_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
DATA_URL_RE = re.compile(
    r"^data:(image/(?:png|jpeg|jpg|webp|gif));base64,([A-Za-z0-9+/=\r\n]+)$"
)


def inspect_image_bytes(raw: bytes) -> Tuple[str, int, int]:
    """Return (mime_type, width, height) by parsing PNG/JPEG/WebP/GIF headers."""
    if len(raw) < 12:
        raise ValueError("image payload too short")

    # PNG
    if raw[:8] == b"\x89PNG\r\n\x1a\n" and len(raw) >= 24:
        w, h = struct.unpack(">II", raw[16:24])
        if w > 0 and h > 0:
            return "image/png", w, h
        raise ValueError("invalid PNG dimensions")

    # GIF
    if raw[:6] in (b"GIF87a", b"GIF89a") and len(raw) >= 10:
        w, h = struct.unpack("<HH", raw[6:10])
        if w > 0 and h > 0:
            return "image/gif", w, h
        raise ValueError("invalid GIF dimensions")

    # WebP
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP" and len(raw) >= 30:
        chunk = raw[12:16]
        if chunk == b"VP8X" and len(raw) >= 30:
            w = 1 + int.from_bytes(raw[24:27], "little")
            h = 1 + int.from_bytes(raw[27:30], "little")
            return "image/webp", w, h
        if chunk == b"VP8L" and len(raw) >= 25:
            bits = struct.unpack("<I", raw[21:25])[0]
            w = (bits & 0x3FFF) + 1
            h = ((bits >> 14) & 0x3FFF) + 1
            return "image/webp", w, h
        if chunk == b"VP8 " and len(raw) >= 30:
            w, h = struct.unpack("<HH", raw[26:30])
            return "image/webp", w & 0x3FFF, h & 0x3FFF
        raise ValueError("unrecognized WebP chunk")

    # JPEG
    if raw[:2] == b"\xff\xd8":
        i = 2
        n = len(raw)
        sof_markers = {
            0xC0, 0xC1, 0xC2, 0xC3,
            0xC5, 0xC6, 0xC7,
            0xC9, 0xCA, 0xCB,
            0xCD, 0xCE, 0xCF,
        }
        while i + 4 < n:
            while i < n and raw[i] != 0xFF:
                i += 1
            while i < n and raw[i] == 0xFF:
                i += 1
            if i >= n:
                break
            marker = raw[i]
            i += 1
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                continue
            if i + 2 > n:
                break
            seg_len = struct.unpack(">H", raw[i : i + 2])[0]
            if marker in sof_markers and i + 7 < n:
                h, w = struct.unpack(">HH", raw[i + 3 : i + 7])
                if w > 0 and h > 0:
                    return "image/jpeg", w, h
                raise ValueError("invalid JPEG dimensions")
            if seg_len < 2:
                break
            i += seg_len
        raise ValueError("JPEG SOF marker not found")

    raise ValueError("unsupported or corrupted image header")


def decode_data_url(src: Any) -> Tuple[str, int, int, int]:
    """Validate and decode a base64 image data URL -> (mime, w, h, byte_len)."""
    if not isinstance(src, str):
        raise ValueError("image src must be a string")
    m = DATA_URL_RE.match(src.strip())
    if not m:
        raise ValueError("must be a base64 image data URL (data:image/png|jpeg|webp|gif;base64,...)")
    declared_mime, b64_payload = m.group(1), m.group(2)
    try:
        raw = base64.b64decode(b64_payload, validate=True)
    except Exception as exc:
        raise ValueError(f"invalid base64 data: {exc}") from exc
    actual_mime, w, h = inspect_image_bytes(raw)
    norm_declared = "image/jpeg" if declared_mime == "image/jpg" else declared_mime
    if norm_declared != actual_mime:
        raise ValueError(f"MIME mismatch: declared {declared_mime}, actual bytes are {actual_mime}")
    return actual_mime, w, h, len(raw)


def _is_num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _check_hex(val: Any, path: str, errors: List[str]) -> None:
    if not isinstance(val, str) or not HEX6_RE.match(val):
        errors.append(f"{path}: expected 6-digit hex color (#rrggbb), got {val!r}")


def _check_range(
    val: Any, lo: float, hi: float, path: str, errors: List[str], warnings: List[str]
) -> None:
    if not _is_num(val):
        errors.append(f"{path}: expected number, got {type(val).__name__}")
    elif val < lo or val > hi:
        warnings.append(f"{path}: value {val} is outside editor slider bounds [{lo}, {hi}]")


def _check_font(val: Any, path: str, errors: List[str], warnings: List[str]) -> None:
    if not isinstance(val, str) or not val.strip():
        errors.append(f"{path}: font value must be a non-empty string")
        return
    if val in SYSTEM_FONT_VALUES:
        return
    if not re.search(r"'([^']+)'", val):
        warnings.append(
            f"{path}: Google Font {val!r} should wrap its family name in single quotes "
            "(e.g., \"'Inter', sans-serif\") so Screenshot Editor auto-loads it."
        )


def _validate_background(
    bg: Any, prefix: str, errors: List[str], warnings: List[str]
) -> None:
    if not isinstance(bg, dict):
        errors.append(f"{prefix}: must be an object")
        return

    bg_type = bg.get("type")
    if bg_type == "image":
        errors.append(
            f"{prefix}.type: 'image' backgrounds do not persist across Screenshot Editor "
            "export/import; use 'gradient' or 'solid'."
        )
    elif bg_type not in ("gradient", "solid"):
        errors.append(f"{prefix}.type: expected 'gradient' or 'solid', got {bg_type!r}")

    grad = bg.get("gradient")
    if not isinstance(grad, dict):
        errors.append(f"{prefix}.gradient: missing gradient object")
    else:
        _check_range(grad.get("angle"), 0, 360, f"{prefix}.gradient.angle", errors, warnings)
        stops = grad.get("stops")
        if not isinstance(stops, list) or len(stops) < 2:
            errors.append(f"{prefix}.gradient.stops: expected list of at least 2 color stops")
        else:
            for j, stop in enumerate(stops):
                if not isinstance(stop, dict):
                    errors.append(f"{prefix}.gradient.stops[{j}]: must be an object")
                    continue
                _check_hex(stop.get("color"), f"{prefix}.gradient.stops[{j}].color", errors)
                _check_range(
                    stop.get("position"), 0, 100, f"{prefix}.gradient.stops[{j}].position", errors, warnings
                )

    _check_hex(bg.get("solid"), f"{prefix}.solid", errors)
    _check_hex(bg.get("overlayColor"), f"{prefix}.overlayColor", errors)
    if bg.get("image") is not None:
        errors.append(f"{prefix}.image: must be null (HTMLImageElement cannot be serialized)")
    if not isinstance(bg.get("noise"), bool):
        errors.append(f"{prefix}.noise: expected boolean")
    _check_range(bg.get("noiseIntensity"), 0, 100, f"{prefix}.noiseIntensity", errors, warnings)
    if bg.get("noise") is True and _is_num(bg.get("noiseIntensity")) and bg["noiseIntensity"] > 15:
        warnings.append(
            f"{prefix}.noiseIntensity: {bg['noiseIntensity']} may look overly grainy in "
            "side previews (side-preview noise scales 5x stronger than main canvas)."
        )


def _validate_screenshot_settings(
    ss: Any, prefix: str, errors: List[str], warnings: List[str]
) -> None:
    if not isinstance(ss, dict):
        errors.append(f"{prefix}: must be an object")
        return

    _check_range(ss.get("scale"), 30, 100, f"{prefix}.scale", errors, warnings)
    _check_range(ss.get("x"), -30, 130, f"{prefix}.x", errors, warnings)
    _check_range(ss.get("y"), -30, 130, f"{prefix}.y", errors, warnings)
    _check_range(ss.get("rotation"), -45, 45, f"{prefix}.rotation", errors, warnings)
    if not _is_num(ss.get("perspective", 0)):
        errors.append(f"{prefix}.perspective: expected number")
    _check_range(ss.get("cornerRadius"), 0, 100, f"{prefix}.cornerRadius", errors, warnings)

    use3d = ss.get("use3D", False)
    if not isinstance(use3d, bool):
        errors.append(f"{prefix}.use3D: expected boolean")
    device3d = ss.get("device3D", "iphone")
    if device3d not in ("iphone", "samsung"):
        errors.append(f"{prefix}.device3D: expected 'iphone' or 'samsung', got {device3d!r}")

    rot3d = ss.get("rotation3D")
    if not isinstance(rot3d, dict):
        errors.append(f"{prefix}.rotation3D: missing object with x, y, z")
    else:
        for axis in ("x", "y", "z"):
            _check_range(rot3d.get(axis), -45, 45, f"{prefix}.rotation3D.{axis}", errors, warnings)

    if use3d and _is_num(ss.get("scale")) and ss["scale"] >= 95:
        warnings.append(
            f"{prefix}.scale: {ss['scale']}% in 3D mode leaves almost zero vertical/horizontal "
            "position range because 3D offset scales by (1 - scale/100)."
        )

    shadow = ss.get("shadow")
    if not isinstance(shadow, dict):
        errors.append(f"{prefix}.shadow: missing shadow object")
    else:
        if not isinstance(shadow.get("enabled"), bool):
            errors.append(f"{prefix}.shadow.enabled: expected boolean")
        _check_hex(shadow.get("color"), f"{prefix}.shadow.color", errors)
        _check_range(shadow.get("blur"), 0, 100, f"{prefix}.shadow.blur", errors, warnings)
        _check_range(shadow.get("opacity"), 0, 100, f"{prefix}.shadow.opacity", errors, warnings)
        _check_range(shadow.get("x"), -50, 50, f"{prefix}.shadow.x", errors, warnings)
        _check_range(shadow.get("y"), -50, 100, f"{prefix}.shadow.y", errors, warnings)

    frame = ss.get("frame")
    if not isinstance(frame, dict):
        errors.append(f"{prefix}.frame: missing frame object")
    else:
        if not isinstance(frame.get("enabled"), bool):
            errors.append(f"{prefix}.frame.enabled: expected boolean")
        _check_hex(frame.get("color"), f"{prefix}.frame.color", errors)
        _check_range(frame.get("width"), 1, 50, f"{prefix}.frame.width", errors, warnings)
        _check_range(frame.get("opacity"), 0, 100, f"{prefix}.frame.opacity", errors, warnings)

    overlays = ss.get("overlays")
    if not isinstance(overlays, list):
        errors.append(f"{prefix}.overlays: expected array")
    else:
        for k, ol in enumerate(overlays):
            op = f"{prefix}.overlays[{k}]"
            if not isinstance(ol, dict):
                errors.append(f"{op}: must be an object")
                continue

            ol_type = ol.get("type")
            is_shape = ol_type == "shape" or bool(ol.get("shapeId"))
            is_svg = (not is_shape) and (ol_type == "svg" or bool(ol.get("svgContent")))

            if is_shape:
                if not isinstance(ol.get("shapeId"), str) or not ol["shapeId"].strip():
                    errors.append(f"{op}.shapeId: shape overlay requires a non-empty shapeId")
                if "fillColor" in ol:
                    _check_hex(ol.get("fillColor"), f"{op}.fillColor", errors)
                if "strokeColor" in ol:
                    _check_hex(ol.get("strokeColor"), f"{op}.strokeColor", errors)
                if "strokeWidth" in ol and ol.get("strokeWidth") is not None:
                    _check_range(ol.get("strokeWidth"), 0, 24, f"{op}.strokeWidth", errors, warnings)
            elif is_svg:
                svg_content = ol.get("svgContent")
                if not isinstance(svg_content, str) or "<svg" not in svg_content:
                    errors.append(f"{op}.svgContent: svg overlay requires inline <svg> markup")
                elif "<script" in svg_content.lower():
                    errors.append(f"{op}.svgContent: inline SVG must not contain <script> tags")
                if "fillColor" in ol and ol.get("fillColor"):
                    _check_hex(ol.get("fillColor"), f"{op}.fillColor", errors)
                if "strokeColor" in ol and ol.get("strokeColor"):
                    _check_hex(ol.get("strokeColor"), f"{op}.strokeColor", errors)
                if "strokeWidth" in ol and ol.get("strokeWidth") is not None:
                    _check_range(ol.get("strokeWidth"), 0, 24, f"{op}.strokeWidth", errors, warnings)
                if "useCustomColor" in ol and not isinstance(ol.get("useCustomColor"), bool):
                    errors.append(f"{op}.useCustomColor: expected boolean")
            else:
                if "image" in ol and ol["image"] is not None:
                    if ol["image"] == {} and ol.get("imageSrc"):
                        warnings.append(
                            f"{op}.image: empty object {{}} (typical of editor re-export); "
                            "harmless because imageSrc is present, though omitting 'image' is cleaner"
                        )
                    else:
                        errors.append(f"{op}.image: omit 'image' and embed base64 Data URL in 'imageSrc'")
                if not ol.get("imageSrc"):
                    errors.append(f"{op}.imageSrc: missing base64 image Data URL")
                else:
                    try:
                        omime, _, _, _ = decode_data_url(ol["imageSrc"])
                        if omime == "image/png":
                            try:
                                from PIL import Image
                                import io as _io
                                raw_ol = base64.b64decode(ol["imageSrc"].split(",", 1)[1])
                                oim = Image.open(_io.BytesIO(raw_ol))
                                if oim.mode in ("RGBA", "LA") or ("transparency" in oim.info):
                                    alpha = oim.convert("RGBA").getchannel("A")
                                    mn, _ = alpha.getextrema()
                                    hist = alpha.histogram()
                                    transp_ratio = sum(hist[:16]) / max(1, sum(hist))
                                    if mn < 16 and transp_ratio >= 0.45:
                                        ol_name = str(ol.get("name", "")).lower()
                                        if "arrow" in ol_name or "icon" in ol_name or "sparkle" in ol_name:
                                            warnings.append(
                                                f"{op} ({ol.get('name')}): appears to be a baked transparent PNG arrow/icon "
                                                f"({transp_ratio * 100:.0f}% transparent). Use native vector library shapes "
                                                "(type='shape') or Iconify SVGs (type='svg') so color and stroke width remain editable."
                                            )
                                    if mn < 16 and transp_ratio >= 0.25 and isinstance(ol.get("shadow"), dict) and ol["shadow"].get("enabled"):
                                        warnings.append(
                                            f"{op}: transparent PNG overlay ({transp_ratio * 100:.0f}% transparent) "
                                            "has shadow.enabled=True — Screenshot Editor draws a solid black rectangle "
                                            "for overlay shadows, which will appear as a dark box behind cutouts. "
                                            "Use type='shape'/'svg' for alpha-aware shadows, or set shadow.enabled=False."
                                        )
                            except ImportError:
                                pass
                    except ValueError as exc:
                        errors.append(f"{op}.imageSrc: {exc}")

            if not isinstance(ol.get("enabled"), bool):
                errors.append(f"{op}.enabled: expected boolean")
            if "opacity" in ol:
                _check_range(ol.get("opacity"), 0, 100, f"{op}.opacity", errors, warnings)
            _check_range(ol.get("scale"), 5, 120, f"{op}.scale", errors, warnings)
            _check_range(ol.get("x"), -50, 150, f"{op}.x", errors, warnings)
            _check_range(ol.get("y"), -50, 150, f"{op}.y", errors, warnings)
            _check_range(ol.get("rotation"), -180, 180, f"{op}.rotation", errors, warnings)
            _check_range(ol.get("cornerRadius", 0), 0, 100, f"{op}.cornerRadius", errors, warnings)
            oshadow = ol.get("shadow")
            if not isinstance(oshadow, dict):
                errors.append(f"{op}.shadow: missing shadow object")
            else:
                _check_hex(oshadow.get("color"), f"{op}.shadow.color", errors)


def _validate_popouts(
    popouts: Any,
    prefix: str,
    errors: List[str],
    warnings: List[str],
) -> None:
    if popouts is None:
        return
    if not isinstance(popouts, list):
        errors.append(f"{prefix}: expected array")
        return

    for k, p in enumerate(popouts):
        pp = f"{prefix}[{k}]"
        if not isinstance(p, dict):
            errors.append(f"{pp}: must be an object")
            continue
        if not isinstance(p.get("id"), str) or not p["id"].strip():
            errors.append(f"{pp}.id: expected non-empty string UUID")

        _check_range(p.get("cropX"), 0, 95, f"{pp}.cropX", errors, warnings)
        _check_range(p.get("cropY"), 0, 95, f"{pp}.cropY", errors, warnings)
        _check_range(p.get("cropWidth"), 5, 100, f"{pp}.cropWidth", errors, warnings)
        _check_range(p.get("cropHeight"), 5, 100, f"{pp}.cropHeight", errors, warnings)
        if _is_num(p.get("cropX")) and _is_num(p.get("cropWidth")) and p["cropX"] + p["cropWidth"] > 100.5:
            warnings.append(f"{pp}: cropX ({p['cropX']}) + cropWidth ({p['cropWidth']}) exceeds 100%")
        if _is_num(p.get("cropY")) and _is_num(p.get("cropHeight")) and p["cropY"] + p["cropHeight"] > 100.5:
            warnings.append(f"{pp}: cropY ({p['cropY']}) + cropHeight ({p['cropHeight']}) exceeds 100%")

        _check_range(p.get("x"), 0, 100, f"{pp}.x", errors, warnings)
        _check_range(p.get("y"), 0, 100, f"{pp}.y", errors, warnings)
        _check_range(p.get("width"), 5, 130, f"{pp}.width", errors, warnings)
        _check_range(p.get("rotation", 0), -180, 180, f"{pp}.rotation", errors, warnings)
        _check_range(p.get("opacity", 100), 0, 100, f"{pp}.opacity", errors, warnings)
        _check_range(p.get("cornerRadius", 12), 0, 50, f"{pp}.cornerRadius", errors, warnings)

        shadow = p.get("shadow")
        if not isinstance(shadow, dict):
            errors.append(f"{pp}.shadow: missing shadow object")
        else:
            if not isinstance(shadow.get("enabled"), bool):
                errors.append(f"{pp}.shadow.enabled: expected boolean")
            _check_hex(shadow.get("color"), f"{pp}.shadow.color", errors)
            _check_range(shadow.get("blur"), 0, 100, f"{pp}.shadow.blur", errors, warnings)
            _check_range(shadow.get("opacity"), 0, 100, f"{pp}.shadow.opacity", errors, warnings)
            _check_range(shadow.get("x"), -50, 50, f"{pp}.shadow.x", errors, warnings)
            _check_range(shadow.get("y"), -50, 50, f"{pp}.shadow.y", errors, warnings)

        border = p.get("border")
        if not isinstance(border, dict):
            errors.append(f"{pp}.border: missing border object")
        else:
            if not isinstance(border.get("enabled"), bool):
                errors.append(f"{pp}.border.enabled: expected boolean")
            _check_hex(border.get("color"), f"{pp}.border.color", errors)
            _check_range(border.get("width"), 0, 20, f"{pp}.border.width", errors, warnings)
            _check_range(border.get("opacity"), 0, 100, f"{pp}.border.opacity", errors, warnings)


def _check_popouts_geometry(
    slide_idx: int,
    dims: Tuple[int, int],
    img_dims: Optional[Tuple[int, int]],
    popouts: Any,
    text_zone: Optional[Tuple[float, float]],
    warnings: List[str],
) -> None:
    if not isinstance(popouts, list) or not popouts or img_dims is None:
        return
    cw, ch = dims
    iw, ih = img_dims

    for k, p in enumerate(popouts):
        if not isinstance(p, dict):
            continue
        if not all(_is_num(p.get(f)) for f in ("cropWidth", "cropHeight", "x", "y", "width")):
            continue
        sw = (float(p["cropWidth"]) / 100.0) * iw
        sh = (float(p["cropHeight"]) / 100.0) * ih
        if sw <= 0 or sh <= 0:
            continue

        disp_w = cw * (float(p["width"]) / 100.0)
        disp_h = disp_w * (sh / sw)
        cx = cw * (float(p["x"]) / 100.0)
        cy = ch * (float(p["y"]) / 100.0)
        left = cx - disp_w / 2.0
        right = cx + disp_w / 2.0
        top = cy - disp_h / 2.0
        bottom = cy + disp_h / 2.0
        label = f"Slide {slide_idx + 1} popout[{k}]"

        if left < -20 or right > cw + 20 or top < -20 or bottom > ch + 20:
            warnings.append(
                f"{label}: bounding box ({left:.0f},{top:.0f}..{right:.0f},{bottom:.0f}) "
                f"extends outside {cw}x{ch} canvas; check x/y/width."
            )

        if text_zone is not None:
            t_top, t_bot = text_zone
            if top < t_bot and bottom > t_top:
                warnings.append(
                    f"{label}: vertical span ({top / ch * 100:.1f}%..{bottom / ch * 100:.1f}%) "
                    f"overlaps headline text zone ({t_top / ch * 100:.1f}%..{t_bot / ch * 100:.1f}%)."
                )


def _validate_text(
    txt: Any,
    prefix: str,
    current_lang: str,
    project_langs: List[str],
    errors: List[str],
    warnings: List[str],
) -> None:
    if not isinstance(txt, dict):
        errors.append(f"{prefix}: must be an object")
        return

    for bfield in (
        "headlineEnabled", "headlineItalic", "headlineUnderline", "headlineStrikethrough",
        "subheadlineEnabled", "subheadlineItalic", "subheadlineUnderline", "subheadlineStrikethrough",
    ):
        if not isinstance(txt.get(bfield), bool):
            errors.append(f"{prefix}.{bfield}: expected boolean")

    for map_name, lang_field, langs_field in (
        ("headlines", "currentHeadlineLang", "headlineLanguages"),
        ("subheadlines", "currentSubheadlineLang", "subheadlineLanguages"),
    ):
        tmap = txt.get(map_name)
        clang = txt.get(lang_field)
        langs = txt.get(langs_field)
        if not isinstance(tmap, dict):
            errors.append(f"{prefix}.{map_name}: expected object keyed by language code")
        if not isinstance(clang, str) or clang not in SUPPORTED_LANGUAGES:
            errors.append(f"{prefix}.{lang_field}: invalid language code {clang!r}")
        elif clang != current_lang:
            warnings.append(
                f"{prefix}.{lang_field}: {clang!r} differs from state.currentLanguage {current_lang!r}"
            )
        if isinstance(tmap, dict) and isinstance(clang, str) and clang not in tmap:
            errors.append(f"{prefix}.{map_name}: missing key for {lang_field} ({clang!r})")
        if not isinstance(langs, list) or not langs:
            errors.append(f"{prefix}.{langs_field}: expected non-empty language array")
        elif set(project_langs) - set(langs):
            warnings.append(
                f"{prefix}.{langs_field}: missing project languages {sorted(set(project_langs) - set(langs))}"
            )

    _check_font(txt.get("headlineFont"), f"{prefix}.headlineFont", errors, warnings)
    _check_font(txt.get("subheadlineFont"), f"{prefix}.subheadlineFont", errors, warnings)
    _check_range(txt.get("headlineSize"), 12, 300, f"{prefix}.headlineSize", errors, warnings)
    _check_range(txt.get("subheadlineSize"), 12, 200, f"{prefix}.subheadlineSize", errors, warnings)
    _check_range(txt.get("offsetY"), 0, 100, f"{prefix}.offsetY", errors, warnings)
    _check_range(txt.get("lineHeight"), 80, 250, f"{prefix}.lineHeight", errors, warnings)
    _check_range(
        txt.get("subheadlineOpacity"), 0, 100, f"{prefix}.subheadlineOpacity", errors, warnings
    )
    _check_hex(txt.get("headlineColor"), f"{prefix}.headlineColor", errors)
    _check_hex(txt.get("subheadlineColor"), f"{prefix}.subheadlineColor", errors)

    for wfield in ("headlineWeight", "subheadlineWeight"):
        wval = txt.get(wfield)
        if not isinstance(wval, str) or wval not in VALID_WEIGHTS:
            errors.append(f"{prefix}.{wfield}: expected string in {sorted(VALID_WEIGHTS)}, got {wval!r}")

    pos = txt.get("position")
    if pos not in ("top", "bottom"):
        errors.append(f"{prefix}.position: expected 'top' or 'bottom', got {pos!r}")


def _hex_to_rgb(hx: str) -> Optional[Tuple[int, int, int]]:
    if not isinstance(hx, str) or not HEX6_RE.match(hx):
        return None
    return (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16))


def _rel_luminance(rgb: Tuple[int, int, int]) -> float:
    def ch(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def _contrast_ratio(rgb1: Tuple[int, int, int], rgb2: Tuple[int, int, int]) -> float:
    l1, l2 = _rel_luminance(rgb1), _rel_luminance(rgb2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def _bg_average_rgb(bg: Dict[str, Any]) -> Optional[Tuple[int, int, int]]:
    if not isinstance(bg, dict):
        return None
    if bg.get("type") == "solid":
        return _hex_to_rgb(bg.get("solid", ""))
    grad = bg.get("gradient")
    if isinstance(grad, dict) and isinstance(grad.get("stops"), list):
        rgbs = [_hex_to_rgb(s.get("color", "")) for s in grad["stops"] if isinstance(s, dict)]
        rgbs = [r for r in rgbs if r is not None]
        if rgbs:
            return (
                sum(r[0] for r in rgbs) // len(rgbs),
                sum(r[1] for r in rgbs) // len(rgbs),
                sum(r[2] for r in rgbs) // len(rgbs),
            )
    return None


def _overlay_aspect(ol: Dict[str, Any]) -> float:
    shape_aspects = {
        "ribbon-banner": 50.0 / 120.0,
        "pill-shape": 56.0 / 120.0,
        "five-stars": 44.0 / 200.0,
        "squiggle-wave": 48.0 / 120.0,
        "brush-underline": 44.0 / 160.0,
    }
    ol_type = ol.get("type")
    if ol_type == "shape" or ol.get("shapeId"):
        return shape_aspects.get(str(ol.get("shapeId") or ""), 1.0)
    if ol_type == "svg" or ol.get("svgContent"):
        svg = str(ol.get("svgContent") or "")
        m = re.search(r'viewBox\s*=\s*["\']([^"\']+)["\']', svg, re.IGNORECASE)
        if m:
            parts = [float(p) for p in re.split(r"[\s,]+", m.group(1).strip()) if p]
            if len(parts) == 4 and parts[2] > 0 and parts[3] > 0:
                return parts[3] / parts[2]
        return 1.0
    src = ol.get("imageSrc")
    if isinstance(src, str) and src.startswith("data:"):
        try:
            _, ow, oh, _ = decode_data_url(src)
            if ow > 0 and oh > 0:
                return oh / ow
        except ValueError:
            pass
    return 1.0


def _check_overlays_geometry_and_contrast(
    slide_idx: int,
    dims: Tuple[int, int],
    bg: Dict[str, Any],
    ss: Dict[str, Any],
    text_zone: Optional[Tuple[float, float]],
    warnings: List[str],
) -> None:
    overlays = ss.get("overlays") if isinstance(ss, dict) else None
    if not isinstance(overlays, list) or not overlays:
        return
    cw, ch = dims
    bg_rgb = _bg_average_rgb(bg)

    for k, ol in enumerate(overlays):
        if not isinstance(ol, dict) or not ol.get("enabled", True):
            continue
        if not (_is_num(ol.get("scale")) and _is_num(ol.get("x")) and _is_num(ol.get("y"))):
            continue

        ol_w = cw * (float(ol["scale"]) / 100.0)
        ol_h = _overlay_aspect(ol) * ol_w
        ol_left = (cw - ol_w) * (float(ol["x"]) / 100.0)
        ol_top = (ch - ol_h) * (float(ol["y"]) / 100.0)
        ol_right = ol_left + ol_w
        ol_bottom = ol_top + ol_h
        label = f"Slide {slide_idx + 1} overlay[{k}] ({ol.get('name') or ol.get('shapeId') or 'overlay'})"

        # Off-canvas clipping warning (> 20px outside canvas)
        if ol_left < -20 or ol_right > cw + 20 or ol_top < -20 or ol_bottom > ch + 20:
            warnings.append(
                f"{label}: bounding box ({ol_left:.0f},{ol_top:.0f}..{ol_right:.0f},{ol_bottom:.0f}) "
                f"extends outside {cw}x{ch} canvas; check x/y/scale or pointTo/anchorToCrop."
            )

        # Headline collision check
        if text_zone is not None:
            t_top, t_bot = text_zone
            if ol_top < t_bot and ol_bottom > t_top:
                warnings.append(
                    f"{label}: vertical span ({ol_top / ch * 100:.1f}%..{ol_bottom / ch * 100:.1f}%) "
                    f"overlaps headline text zone ({t_top / ch * 100:.1f}%..{t_bot / ch * 100:.1f}%)."
                )

        # Eye-catching contrast check for vector shapes & recolored SVGs
        is_shape = ol.get("type") == "shape" or bool(ol.get("shapeId"))
        is_svg = (not is_shape) and (ol.get("type") == "svg" or bool(ol.get("svgContent")))
        if (is_shape or (is_svg and ol.get("useCustomColor", True))) and bg_rgb is not None:
            fg_rgb = _hex_to_rgb(str(ol.get("fillColor") or ""))
            if fg_rgb is not None:
                cr = _contrast_ratio(fg_rgb, bg_rgb)
                has_shadow = isinstance(ol.get("shadow"), dict) and bool(ol["shadow"].get("enabled"))
                if cr < 2.2 or (cr < 3.0 and not has_shadow):
                    warnings.append(
                        f"{label}: fillColor {ol.get('fillColor')} has low contrast ({cr:.2f}:1) "
                        "against slide background — pick a vivid eye-catching accent (#FFD60A, #FFFFFF, "
                        "#00F0FF, #FF2D55, #FF6B00) and enable a subtle dark drop shadow."
                    )


def _check_2d_layout_overlap(
    slide_idx: int,
    dims: Tuple[int, int],
    img_dims: Tuple[int, int],
    ss: Dict[str, Any],
    txt: Dict[str, Any],
    warnings: List[str],
) -> Optional[Tuple[float, float]]:
    if ss.get("use3D"):
        return None
    if not txt.get("headlineEnabled", True):
        return None
    clang = txt.get("currentHeadlineLang", "en")
    headline = (txt.get("headlines") or {}).get(clang, "")
    if not headline.strip():
        return None

    cw, ch = dims
    iw, ih = img_dims
    scale = ss["scale"] / 100.0
    draw_w = cw * scale
    draw_h = (ih / iw) * draw_w
    if draw_h > ch * scale:
        draw_h = ch * scale
        draw_w = (iw / ih) * draw_h

    ss_top = (ch - draw_h) * (ss["y"] / 100.0)
    ss_bottom = ss_top + draw_h

    # Estimate wrapped line count conservatively (~0.56em average glyph width)
    max_text_w = cw * 0.84
    h_size = float(txt["headlineSize"])
    avg_char_w = h_size * 0.56
    lines = 0
    for raw_line in headline.splitlines():
        if not raw_line:
            lines += 1
            continue
        est_w = len(raw_line) * avg_char_w
        lines += max(1, int(est_w // max_text_w) + 1)

    line_h = h_size * (float(txt["lineHeight"]) / 100.0)
    headline_h = (lines - 1) * line_h + h_size

    sub_h = 0.0
    sub_block_end_offset = headline_h
    if txt.get("subheadlineEnabled"):
        sub_text = (txt.get("subheadlines") or {}).get(txt.get("currentSubheadlineLang", "en"), "")
        if sub_text.strip():
            sub_size = float(txt["subheadlineSize"])
            sub_char_w = sub_size * 0.56
            sub_lines = 0
            for raw_line in sub_text.splitlines():
                if not raw_line:
                    sub_lines += 1
                    continue
                sub_lines += max(1, int((len(raw_line) * sub_char_w) // max_text_w) + 1)
            sub_line_h = sub_size * 1.4
            sub_h = (sub_lines - 1) * sub_line_h + sub_size
            sub_block_end_offset = lines * line_h + sub_h

    pos = txt.get("position", "top")
    offset_y = float(txt["offsetY"]) / 100.0

    if pos == "top":
        text_top = ch * offset_y
        text_bottom = text_top + sub_block_end_offset
        gap_pct = ((ss_top - text_bottom) / ch) * 100.0
        if gap_pct < 1.5:
            warnings.append(
                f"Slide {slide_idx + 1}: top text block (ends ~{text_bottom / ch * 100:.1f}% down) "
                f"may crowd/overlap 2D screenshot (starts at {ss_top / ch * 100:.1f}%, gap {gap_pct:.1f}%). "
                "Consider increasing screenshot.y, decreasing screenshot.scale, or adjusting text.offsetY/lineHeight."
            )
        return (text_top, text_bottom)
    elif pos == "bottom":
        text_bottom = ch * (1.0 - offset_y)
        text_top = text_bottom - headline_h
        gap_pct = ((text_top - ss_bottom) / ch) * 100.0
        if gap_pct < 1.5:
            warnings.append(
                f"Slide {slide_idx + 1}: bottom headline (starts ~{text_top / ch * 100:.1f}% down) "
                f"may crowd/overlap 2D screenshot (ends at {ss_bottom / ch * 100:.1f}%, gap {gap_pct:.1f}%). "
                "Consider decreasing screenshot.y or screenshot.scale."
            )
        return (text_top, text_bottom)
    return None


def validate_project_data(data: Any) -> Tuple[List[str], List[str], List[Dict[str, Any]]]:
    """Validate parsed .screenshotproject dict. Returns (errors, warnings, slide_summaries)."""
    errors: List[str] = []
    warnings: List[str] = []
    summaries: List[Dict[str, Any]] = []

    if not isinstance(data, dict):
        return ["Root JSON value must be an object"], warnings, summaries

    # Top-level contract required by importProjectFromFile()
    if not data.get("version"):
        errors.append("version: missing or falsy top-level version (expected 1)")
    elif data["version"] != 1:
        warnings.append(f"version: expected 1, got {data['version']!r}")

    project = data.get("project")
    if not isinstance(project, dict):
        errors.append("project: missing top-level project object")
    else:
        if not isinstance(project.get("name"), str) or not project["name"].strip():
            errors.append("project.name: must be a non-empty string")
        if project.get("formatVersion") != 2:
            warnings.append(
                f"project.formatVersion: expected 2 (current 3D positioning format), got {project.get('formatVersion')!r}"
            )

    st = data.get("state")
    if not isinstance(st, dict):
        errors.append("state: missing top-level state object")
        return errors, warnings, summaries

    output_device = st.get("outputDevice")
    if output_device == "custom":
        cw = st.get("customWidth")
        ch = st.get("customHeight")
        _check_range(cw, 100, 4000, "state.customWidth", errors, warnings)
        _check_range(ch, 100, 4000, "state.customHeight", errors, warnings)
        dims = (int(cw), int(ch)) if (_is_num(cw) and _is_num(ch)) else (1320, 2868)
    elif output_device in DEVICE_DIMENSIONS:
        dims = DEVICE_DIMENSIONS[output_device]
    else:
        errors.append(
            f"state.outputDevice: unsupported value {output_device!r} "
            f"(valid: {sorted(DEVICE_DIMENSIONS)} + ['custom'])"
        )
        dims = (1320, 2868)

    current_lang = st.get("currentLanguage")
    project_langs = st.get("projectLanguages")
    if not isinstance(current_lang, str) or current_lang not in SUPPORTED_LANGUAGES:
        errors.append(f"state.currentLanguage: unsupported language {current_lang!r}")
        current_lang = "en"
    if not isinstance(project_langs, list) or not project_langs:
        errors.append("state.projectLanguages: expected non-empty array of language codes")
        project_langs = [current_lang]
    else:
        for lang in project_langs:
            if lang not in SUPPORTED_LANGUAGES:
                errors.append(f"state.projectLanguages: unsupported language {lang!r}")
        if current_lang not in project_langs:
            errors.append(
                f"state.currentLanguage ({current_lang!r}) is not listed in state.projectLanguages"
            )

    # Defaults object
    defaults = st.get("defaults")
    if not isinstance(defaults, dict):
        errors.append("state.defaults: missing defaults object")
    else:
        _validate_background(defaults.get("background"), "state.defaults.background", errors, warnings)
        _validate_screenshot_settings(
            defaults.get("screenshot"), "state.defaults.screenshot", errors, warnings
        )
        _validate_text(
            defaults.get("text"),
            "state.defaults.text",
            current_lang,
            project_langs,
            errors,
            warnings,
        )

    # Screenshots list
    screenshots = st.get("screenshots")
    if not isinstance(screenshots, list) or len(screenshots) == 0:
        errors.append("state.screenshots: must be a non-empty array of screenshot slides")
        return errors, warnings, summaries

    for idx, slide in enumerate(screenshots):
        prefix = f"state.screenshots[{idx}]"
        if not isinstance(slide, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        name = slide.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{prefix}.name: must be a non-empty string")
        if slide.get("deviceType") not in ("iPhone", "iPad"):
            warnings.append(f"{prefix}.deviceType: expected 'iPhone' or 'iPad', got {slide.get('deviceType')!r}")
        if not isinstance(slide.get("overrides"), dict):
            errors.append(f"{prefix}.overrides: expected object (typically {{}})")

        loc_images = slide.get("localizedImages")
        primary_img_dims: Optional[Tuple[int, int]] = None
        img_bytes_total = 0
        if not isinstance(loc_images, dict) or len(loc_images) == 0:
            errors.append(f"{prefix}.localizedImages: must contain at least one embedded language image")
        else:
            if current_lang not in loc_images:
                warnings.append(
                    f"{prefix}.localizedImages: missing entry for currentLanguage {current_lang!r} "
                    "(editor will fall back to first available language)"
                )
            for lang, entry in loc_images.items():
                if lang not in SUPPORTED_LANGUAGES:
                    errors.append(f"{prefix}.localizedImages.{lang}: unsupported language code")
                if not isinstance(entry, dict):
                    errors.append(f"{prefix}.localizedImages.{lang}: must be an object with src and name")
                    continue
                if not isinstance(entry.get("name"), str) or not entry["name"].strip():
                    errors.append(f"{prefix}.localizedImages.{lang}.name: must be a non-empty string")
                try:
                    mime, iw, ih, nbytes = decode_data_url(entry.get("src"))
                    img_bytes_total += nbytes
                    if primary_img_dims is None or lang == current_lang:
                        primary_img_dims = (iw, ih)
                except ValueError as exc:
                    errors.append(f"{prefix}.localizedImages.{lang}.src: {exc}")

        _validate_background(slide.get("background"), f"{prefix}.background", errors, warnings)
        _validate_screenshot_settings(slide.get("screenshot"), f"{prefix}.screenshot", errors, warnings)
        _validate_text(
            slide.get("text"),
            f"{prefix}.text",
            current_lang,
            project_langs,
            errors,
            warnings,
        )
        _validate_popouts(slide.get("popouts"), f"{prefix}.popouts", errors, warnings)

        text_zone: Optional[Tuple[float, float]] = None
        if (
            primary_img_dims is not None
            and isinstance(slide.get("screenshot"), dict)
            and isinstance(slide.get("text"), dict)
            and _is_num(slide["screenshot"].get("scale"))
            and _is_num(slide["screenshot"].get("y"))
            and _is_num(slide["text"].get("headlineSize"))
            and _is_num(slide["text"].get("lineHeight"))
            and _is_num(slide["text"].get("offsetY"))
        ):
            text_zone = _check_2d_layout_overlap(idx, dims, primary_img_dims, slide["screenshot"], slide["text"], warnings)

        if isinstance(slide.get("screenshot"), dict):
            _check_overlays_geometry_and_contrast(
                idx, dims, slide.get("background") or {}, slide["screenshot"], text_zone, warnings
            )
        _check_popouts_geometry(idx, dims, primary_img_dims, slide.get("popouts"), text_zone, warnings)

        headline_preview = ""
        if isinstance(slide.get("text"), dict) and isinstance(slide["text"].get("headlines"), dict):
            hl = slide["text"]["headlines"].get(
                slide["text"].get("currentHeadlineLang", current_lang), ""
            )
            headline_preview = hl.replace("\n", " / ")
            if slide["text"].get("subheadlineEnabled") and isinstance(slide["text"].get("subheadlines"), dict):
                sub = slide["text"]["subheadlines"].get(
                    slide["text"].get("currentSubheadlineLang", current_lang), ""
                )
                if sub.strip():
                    headline_preview = f"{headline_preview}  ||  {sub.replace(chr(10), ' / ')}"

        summaries.append(
            {
                "index": idx + 1,
                "name": name or "<unnamed>",
                "image_dims": primary_img_dims,
                "mode": "3D" if (isinstance(slide.get("screenshot"), dict) and slide["screenshot"].get("use3D")) else "2D",
                "headline": headline_preview,
                "languages": sorted(loc_images.keys()) if isinstance(loc_images, dict) else [],
                "image_kb": round(img_bytes_total / 1024, 1),
            }
        )

    return errors, warnings, summaries


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a native Screenshot Editor (.screenshotproject) file."
    )
    parser.add_argument("project_file", type=Path, help="Path to the .screenshotproject file")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as errors (non-zero exit code if any warning is found).",
    )
    args = parser.parse_args()

    if not args.project_file.is_file():
        print(f"ERROR: File not found: {args.project_file}", file=sys.stderr)
        return 1

    size_mb = args.project_file.stat().st_size / (1024 * 1024)
    try:
        data = json.loads(args.project_file.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"ERROR: Failed to parse JSON: {exc}", file=sys.stderr)
        return 1

    errors, warnings, summaries = validate_project_data(data)

    proj_name = (data.get("project") or {}).get("name", "<unknown>") if isinstance(data, dict) else "<unknown>"
    out_dev = (data.get("state") or {}).get("outputDevice", "<unknown>") if isinstance(data, dict) else "<unknown>"
    print(f"Project: {proj_name} | Device: {out_dev} | Size: {size_mb:.2f} MB | Slides: {len(summaries)}")
    for s in summaries:
        dim_str = f"{s['image_dims'][0]}x{s['image_dims'][1]}" if s["image_dims"] else "invalid"
        print(
            f"  [{s['index']}] {s['name']} ({dim_str}, {s['image_kb']} KB, {s['mode']}, langs={s['languages']}) "
            f"-> {s['headline']!r}"
        )

    if warnings:
        print(f"\nWarnings ({len(warnings)}):")
        for w in warnings:
            print(f"  - WARN: {w}")

    if errors:
        print(f"\nErrors ({len(errors)}):", file=sys.stderr)
        for e in errors:
            print(f"  - ERROR: {e}", file=sys.stderr)
        return 1

    if args.strict and warnings:
        print("\nFAILED (--strict mode enabled and warnings were found).", file=sys.stderr)
        return 1

    print("\nVALID: .screenshotproject conforms to Screenshot Editor's native format.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
