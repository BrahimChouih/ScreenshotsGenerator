# Native `.screenshotproject` File Format Reference

This specification is extracted directly from Screenshot Editor (`yuzu.shot`) — specifically `exportProjectAsFile()`, `exportProjectById()`, `importProjectFromFile()`, `saveState()`, `loadState()`, and `syncUIWithState()` in `app.js`.

## Overview

- **File extension**: `.screenshotproject` (accepted by `#import-project-input` with `accept=".json,.screenshotproject"`).
- **Encoding**: Plain UTF-8 JSON.
- **Portability / Asset storage**: **100% self-contained single file.** All raw screenshot images (and any optional overlay images) are embedded inline as base64 Data URLs (`data:image/png;base64,...`, `data:image/jpeg;base64,...`, `data:image/webp;base64,...`, or `data:image/gif;base64,...`). No external file paths or sidecar directories are used.
- **Versioning**:
  - Top-level `version`: `1` (required truthy by `importProjectFromFile()`).
  - `project.formatVersion`: `2` (identifies the current 3D positioning formula; `saveState()` always persists `formatVersion: 2` into IndexedDB).

---

## Top-Level Schema

```json
{
  "version": 1,
  "exportedAt": "2026-12-27T20:00:00.000Z",
  "appVersion": "yuzu.shot 1.0",
  "project": {
    "name": "My App Campaign",
    "formatVersion": 2
  },
  "state": {
    "screenshots": [ /* ScreenshotEntry[] */ ],
    "outputDevice": "iphone-6.9",
    "customWidth": 1320,
    "customHeight": 2868,
    "currentLanguage": "en",
    "projectLanguages": ["en"],
    "defaults": {
      "background": { /* BackgroundConfig */ },
      "screenshot": { /* ScreenshotConfig */ },
      "text": { /* TextConfig */ },
      "popouts": []
    }
  }
}
```

### Mandatory Top-Level Checks in `importProjectFromFile()`

1. `importData.version` must be truthy (`1`).
2. `importData.project` must be a non-null object (`name` defaults to `'Imported Project'` if omitted).
3. `importData.state` must be a non-null object.
4. Every image Data URL in `screenshotData.localizedImages[lang].src` is asynchronously loaded into an `HTMLImageElement` via `new Image()`. **If any single image fails to decode (`onerror`), the entire import aborts with an error.**

---

## `state.screenshots[]` Entry Schema

Order in the `screenshots` array directly determines slide order in the left sidebar, side-preview carousel, and batch export (`screenshot-1.png`, `screenshot-2.png`, ...).

```json
{
  "name": "01_home.png",
  "deviceType": "iPhone",
  "localizedImages": {
    "en": {
      "src": "data:image/png;base64,iVBORw0KGgo...",
      "name": "01_home.png"
    }
  },
  "background": { /* BackgroundConfig */ },
  "screenshot": { /* ScreenshotConfig */ },
  "text": { /* TextConfig */ },
  "popouts": [ /* PopoutConfig[] */ ],
  "overrides": {}
}
```

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `name` | string | Yes | Display filename in the left screenshot list (e.g., `"01_home.png"`). |
| `deviceType` | `"iPhone" \| "iPad"` | Yes | Editor sets `"iPad"` when `img.width / img.height > 0.6`, otherwise `"iPhone"`. |
| `localizedImages` | `Record<langCode, { src, name }>` | Yes | Keyed by language code (`"en"`, `"de"`, etc.). `src` MUST be a valid base64 image Data URL. Must contain at least one language entry; for single-language projects use `state.currentLanguage`. |
| `background` | `BackgroundConfig` | Yes | Per-screenshot background settings. |
| `screenshot` | `ScreenshotConfig` | Yes | Per-screenshot 2D/3D device layout, shadow, border, and overlays. |
| `text` | `TextConfig` | Yes | Per-screenshot headline/subheadline text, fonts, colors, and placement. |
| `popouts` | `PopoutConfig[]` | Yes | Per-screenshot live-cropped floating magnified UI regions rendered above overlays and below text (default `[]`). Excluded from style transfer. |
| `overrides` | `{}` | Yes | Legacy compatibility object; always set to `{}`. |

---

## Nested Object Schemas

Always include **all** keys below on every slide and in `state.defaults` so `syncUIWithState()`, `drawBackground()`, `drawScreenshot()`, `drawText()`, and `saveState()` never hit undefined nested properties.

### `BackgroundConfig`

```json
{
  "type": "gradient",
  "gradient": {
    "angle": 135,
    "stops": [
      { "color": "#1E3A8A", "position": 0 },
      { "color": "#2563EB", "position": 100 }
    ]
  },
  "solid": "#1E3A8A",
  "image": null,
  "imageFit": "cover",
  "imageBlur": 0,
  "overlayColor": "#000000",
  "overlayOpacity": 0,
  "noise": false,
  "noiseIntensity": 10
}
```

- `type`: **MUST be `"gradient"` or `"solid"`.** Do NOT use `"image"` — Screenshot Editor stores background images in memory as `HTMLImageElement` objects without an `imageSrc` field, so `"image"` backgrounds are lost upon `.screenshotproject` serialization and import.
- `gradient.angle`: integer `0`–`360` (degrees).
- `gradient.stops`: array of >= 2 `{ "color": "#rrggbb", "position": 0..100 }` objects, ordered by ascending `position`.
- `solid`, `overlayColor`: 6-digit `#rrggbb` hex strings.
- `image`: always `null`.
- `noise`: boolean; `noiseIntensity`: integer `0`–`100` (keep `<= 12` if enabled).

### `ScreenshotConfig`

```json
{
  "scale": 82,
  "y": 115,
  "x": 50,
  "rotation": 0,
  "perspective": 0,
  "cornerRadius": 38,
  "use3D": false,
  "device3D": "iphone",
  "rotation3D": { "x": 0, "y": 0, "z": 0 },
  "shadow": {
    "enabled": true,
    "color": "#000000",
    "blur": 55,
    "opacity": 32,
    "x": 0,
    "y": 24
  },
  "frame": {
    "enabled": true,
    "color": "#1d1d1f",
    "width": 8,
    "opacity": 100
  },
  "overlays": []
}
```

- `scale`: number `30`–`100` (%).
- `x`, `y`: number `-30`–`130` (%).
- `rotation`: number `-45`–`45` (degrees, 2D only).
- `perspective`: number (2D vertical skew; `0` normally, `15` for the built-in Perspective preset).
- `cornerRadius`: number `0`–`100` (scaled by `imgWidth / 400` at render time, 2D only).
- `use3D`: boolean (`false` for 2D canvas rendering, `true` for Three.js GLB mockup).
- `device3D`: `"iphone"` (`models/iphone-15-pro-max.glb`) or `"samsung"` (`models/samsung-galaxy-s25-ultra.glb`).
- `rotation3D`: `{ x, y, z }`, each `-45`–`45` (degrees).
- `shadow.color`: **MUST be 6-digit `#rrggbb`** (side-preview rendering concatenates 2-digit hex alpha directly onto `shadow.color`).
- `frame`: 2D device bezel stroke around the rounded screenshot (`width`: `1`–`50`, scaled by `imgWidth / 400`; `opacity`: `0`–`100`; `color`: `#rrggbb`).
- `overlays`: array of `OverlayConfig` objects (default `[]`).

### `OverlayConfig` (Optional items inside `screenshot.overlays[]`)

Screenshot Editor supports **three** native overlay types inside `screenshot.overlays[]`:

1. **Photo / Raster Overlay (`type: "image"`, or omitted `type` with `imageSrc`)**:
```json
{
  "type": "image",
  "enabled": true,
  "name": "callout-badge.png",
  "imageSrc": "data:image/png;base64,...",
  "opacity": 100,
  "flipX": false,
  "flipY": false,
  "scale": 32,
  "x": 85,
  "y": 72,
  "rotation": 0,
  "cornerRadius": 16,
  "shadow": {
    "enabled": true,
    "color": "#000000",
    "blur": 30,
    "opacity": 35,
    "x": 0,
    "y": 14
  }
}
```
- **Important**: Always store the base64 Data URL under `imageSrc` and **omit** any `image` property.

2. **Built-in Vector Shape Overlay (`type: "shape"`)**:
```json
{
  "type": "shape",
  "shapeId": "lightning-flash",
  "name": "Lightning Flash",
  "enabled": true,
  "fillColor": "#FFD60A",
  "strokeColor": "#FFFFFF",
  "strokeWidth": 0,
  "opacity": 100,
  "flipX": false,
  "flipY": false,
  "scale": 22,
  "x": 82,
  "y": 24,
  "rotation": -12,
  "cornerRadius": 0,
  "shadow": {
    "enabled": false,
    "color": "#000000",
    "blur": 20,
    "opacity": 35,
    "x": 0,
    "y": 10
  }
}
```
- Built-in `shapeId` values come from `elements-library.js` (e.g., `lightning-flash`, `double-flash`, `sparkle-4pt`, `sparkle-cluster`, `starburst-badge`, `sunburst-rays`, `highlight-pop`, `glow-orb`, `arrow-straight`, `arrow-curved-up`, `arrow-loop`, `arrow-dashed-curve`, `cursor-pointer`, `speech-bubble`, `ribbon-banner`, `circle-solid`, `circle-ring`, `rounded-rect`, `pill-shape`, `triangle-shape`, `star-5pt`, `hexagon-shape`, `diamond-shape`, `heart-shape`, `five-stars`, `verified-check`, `award-seal`, `crown-pro`, `fire-hot`, `shield-secure`, `rocket-launch`, `play-button`, `bell-notify`, `organic-blob-1`, `dots-grid`, `squiggle-wave`, `brush-underline`, `confetti-burst`).
- `strokeWidth` (`0`–`24`, step `0.5`): On stroke-based shapes (`arrow-curved-up`, `arrow-loop`, `arrow-dashed-curve`, `circle-ring`, `sunburst-rays`, `highlight-pop`, `squiggle-wave`, `brush-underline`), controls line thickness directly (`0.5`–`24`; `0` falls back to the shape's default width). On filled shapes, controls outline width (`0` = no outline) in `strokeColor`.

3. **Self-Contained Custom / Online SVG Overlay (`type: "svg"`)**:
```json
{
  "type": "svg",
  "name": "flash-icon",
  "svgContent": "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 24 24\"><path fill=\"currentColor\" d=\"M7 2v11h3v9l7-12h-4l4-8z\"/></svg>",
  "enabled": true,
  "useCustomColor": true,
  "fillColor": "#FFD60A",
  "strokeColor": "#FFD60A",
  "strokeWidth": 0,
  "opacity": 100,
  "flipX": false,
  "flipY": false,
  "scale": 22,
  "x": 80,
  "y": 22,
  "rotation": 0,
  "cornerRadius": 0,
  "shadow": {
    "enabled": true,
    "color": "#000000",
    "blur": 18,
    "opacity": 30,
    "x": 0,
    "y": 8
  }
}
```
- `svgContent` is stored inline in the `.screenshotproject` JSON so the project remains **100% self-contained** with zero external network dependencies.
- `strokeWidth` (`0`–`24`, normalized to 100-unit viewBox space) & `strokeColor`: On stroke-based SVGs (e.g., Lucide, Tabler, Feather, Heroicons outline), scales stroke thickness proportionally (`0.5`–`24`, omit to preserve original thickness). On filled SVGs (e.g., MDI, FontAwesome solid), adds an outward `paint-order="stroke fill"` outline/thickening in `strokeColor` when `> 0`.
- Vector overlays (`shape` and `svg`) support alpha-aware drop shadows directly on the canvas (unlike transparent PNGs) and can be dragged directly on the canvas with the mouse.
- In `campaign-spec.json` for `scripts/build_project.py`, you can also pass `"svgFile": "./icon.svg"` or `"iconify": "mdi:flash"` and `build_project.py` will read/fetch and embed `svgContent` inline automatically.

### `PopoutConfig` (Items inside `slide.popouts[]`)

Native Popouts crop directly from the slide's own source screenshot image (`localizedImages[lang]`) at render time — zero duplicated base64 image data, and 100% live-editable in Screenshot Editor's **Popouts** tab (interactive 8-handle crop preview, sliders, and direct canvas drag).

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "cropX": 10,
  "cropY": 22,
  "cropWidth": 80,
  "cropHeight": 20,
  "x": 50,
  "y": 46,
  "width": 78,
  "rotation": 0,
  "opacity": 100,
  "cornerRadius": 16,
  "shadow": {
    "enabled": true,
    "color": "#000000",
    "blur": 35,
    "opacity": 42,
    "x": 0,
    "y": 16
  },
  "border": {
    "enabled": true,
    "color": "#ffffff",
    "width": 3,
    "opacity": 100
  }
}
```

- `id`: unique UUID string.
- `cropX`, `cropY`: `0`–`90` (% of source screenshot width/height, top-left of crop).
- `cropWidth`, `cropHeight`: `5`–`100` (% of source screenshot width/height; `cropX + cropWidth <= 100`, `cropY + cropHeight <= 100`).
- `x`, `y`: `0`–`100` (% of canvas width/height — **center** of the rendered popout!).
- `width`: `5`–`130` (% of canvas width; height preserves the exact aspect ratio of the cropped pixel region).
- `rotation`: `-180`–`180` (degrees).
- `opacity`: `0`–`100` (%).
- `cornerRadius`: `0`–`50` (px, scaled by `displayW / 300` at render time).
- `shadow`: `{ enabled, color (#rrggbb), blur (0..100), opacity (0..100), x (-50..50), y (-50..50) }`.
- `border`: `{ enabled, color (#rrggbb), width (0..20), opacity (0..100) }`.
- **Render layer**: Drawn above `screenshot` and `overlays[]`, and below `text`. Excluded from style transfer (`transferStyle` / `applyStyleToAll`).

### `TextConfig`

```json
{
  "headlineEnabled": true,
  "headlines": { "en": "NEVER\nMISS A DOSE" },
  "headlineLanguages": ["en"],
  "currentHeadlineLang": "en",
  "headlineFont": "'Plus Jakarta Sans', sans-serif",
  "headlineSize": 116,
  "headlineWeight": "800",
  "headlineItalic": false,
  "headlineUnderline": false,
  "headlineStrikethrough": false,
  "headlineColor": "#ffffff",
  "position": "top",
  "offsetY": 6,
  "lineHeight": 108,
  "subheadlineEnabled": false,
  "subheadlines": { "en": "" },
  "subheadlineLanguages": ["en"],
  "currentSubheadlineLang": "en",
  "subheadlineFont": "'Plus Jakarta Sans', sans-serif",
  "subheadlineSize": 48,
  "subheadlineWeight": "500",
  "subheadlineItalic": false,
  "subheadlineUnderline": false,
  "subheadlineStrikethrough": false,
  "subheadlineColor": "#ffffff",
  "subheadlineOpacity": 80
}
```

- `headlines` / `subheadlines`: maps of `langCode -> string`. Use `\n` for explicit visual line breaks.
- `headlineLanguages` / `subheadlineLanguages`: arrays matching `state.projectLanguages`.
- `currentHeadlineLang` / `currentSubheadlineLang`: must equal `state.currentLanguage` (and exist as a key in `headlines` / `subheadlines`).
- `headlineWeight` / `subheadlineWeight`: **string** values from `"300"`, `"400"`, `"500"`, `"600"`, `"700"`, `"800"`, `"900"`.
- `position`: **MUST be `"top"` or `"bottom"`** (`"center"` is not supported).
- `offsetY`: `0`–`100` (% from top edge when `"top"`, or % from bottom edge when `"bottom"`).
- `lineHeight`: `80`–`250` (% of `headlineSize`).
- `headlineColor` / `subheadlineColor`: 6-digit `#rrggbb` hex strings.

---

## Supported Language Codes

Screenshot Editor supports these 26 language codes in `languageFlags`:

`en`, `en-gb`, `de`, `fr`, `es`, `it`, `pt`, `pt-br`, `nl`, `ru`, `ja`, `ko`, `zh`, `zh-tw`, `ar`, `hi`, `tr`, `pl`, `sv`, `da`, `no`, `fi`, `th`, `vi`, `id`, `uk`.

---

## Lifecycle Inside Screenshot Editor

1. **Import** (`importProjectFromFile`):
   - Parses JSON and checks `version`, `project`, `state`.
   - Creates a new project entry in `projects` metadata (appending `" (imported)"` if a project with the same name already exists in IndexedDB).
   - Decodes every `localizedImages[lang].src` into an `HTMLImageElement` and assigns `image = localizedImages[firstLang].image`.
   - Saves to IndexedDB via `saveState()` (with `formatVersion: 2`).
   - Selects slide `0` and updates project selector, screenshot list, right-panel controls, main canvas, and side previews.
2. **Edit & Persistence**:
   - Every UI change calls `updateCanvas()`, which automatically invokes `saveState()` to persist to IndexedDB (`AppStoreScreenshotGenerator` v2).
3. **Re-Export** (`exportProjectAsFile`):
   - Serializes the current project back to `<sanitized_name>.screenshotproject` with `version: 1`, `formatVersion: 2`, and inline base64 Data URLs.

---

## Campaign Spec Input Format for `scripts/build_project.py`

Instead of manually base64-encoding images into JSON, author a concise campaign spec JSON and pass it to `scripts/build_project.py --spec <spec.json> --out <app>.screenshotproject`:

```json
{
  "projectName": "App Name — App Store",
  "outputDevice": "iphone-6.9",
  "currentLanguage": "en",
  "projectLanguages": ["en"],
  "defaults": {
    "background": {
      "type": "gradient",
      "gradient": {
        "angle": 135,
        "stops": [
          { "color": "#008a78", "position": 0 },
          { "color": "#00c8ad", "position": 100 }
        ]
      }
    },
    "screenshot": {
      "scale": 72,
      "x": 50,
      "y": 95,
      "cornerRadius": 48,
      "frame": { "enabled": true, "color": "#1d1d1f", "width": 9, "opacity": 92 },
      "shadow": { "enabled": true, "color": "#000000", "blur": 45, "opacity": 30, "x": 0, "y": 18 }
    },
    "text": {
      "headlineFont": "'Rubik', sans-serif",
      "headlineSize": 176,
      "headlineWeight": "800",
      "headlineColor": "#ffffff",
      "position": "top",
      "offsetY": 5,
      "lineHeight": 145,
      "subheadlineEnabled": true,
      "subheadlineFont": "'Rubik', sans-serif",
      "subheadlineSize": 96,
      "subheadlineWeight": "700",
      "subheadlineColor": "#ffffff",
      "subheadlineOpacity": 100
    }
  },
  "slides": [
    {
      "name": "01_hero.png",
      "image": "raw-screenshots/01_hero.png",
      "headline": "TRACK",
      "subheadline": "YOUR DAILY HABITS\nEFFORTLESSLY"
    },
    {
      "name": "02_detail.png",
      "image": "raw-screenshots/02_detail.png",
      "headline": "UNLOCK",
      "subheadline": "INSIGHTS & TRENDS\nIN ONE TAP",
      "popouts": [
        {
          "cropBox": [0.05, 0.18, 0.95, 0.44],
          "trimMargin": true,
          "anchorToCrop": true,
          "magnify": 1.24,
          "cornerRadius": 18,
          "shadow": { "enabled": true, "color": "#000000", "blur": 40, "opacity": 45, "x": 0, "y": 18 },
          "border": { "enabled": true, "color": "#ffffff", "width": 3, "opacity": 100 }
        }
      ],
      "overlays": [
        {
          "type": "svg",
          "iconify": "ph:arrow-bend-right-down-bold",
          "name": "cta-arrow",
          "fillColor": "#FFD60A",
          "scale": 18,
          "pointTo": {
            "screenshot": [0.80, 0.78],
            "from": "top-left",
            "gapPx": 20
          },
          "shadow": { "enabled": true, "color": "#000000", "blur": 18, "opacity": 45, "x": 0, "y": 6 }
        }
      ]
    }
  ]
}
```

### Spec Helper Capabilities

- **Two-tier headlines**: Setting both `headline` (giant verb) and `subheadline` (connected continuation) automatically sets `subheadlineEnabled: true` unless explicitly overridden.
- **Presets**: Optional `"preset"` per slide (`"studio-full"`, `"centered"`, `"bleed-bottom"`, `"bleed-top"`, `"float-center"`, `"tilt-left"`, `"tilt-right"`, `"perspective"`, `"float-bottom"`).
- **Native UI Breakout Popouts (`slide.popouts[]` — Preferred)**: Pass `"cropBox": [x0, y0, x1, y1]` (normalized `0.0..1.0` fractions of the slide's raw image) OR explicit `cropX`/`cropY`/`cropWidth`/`cropHeight` (`0..100`%), plus optional `"trimMargin": true`, `"anchorToCrop": true` *(default when `x`/`y`/`width` omitted)*, `"magnify": 1.24`, and `"offsetX"`/`"offsetY"` (% of canvas). `build_project.py` emits native live-cropped `popouts[]` entries (zero extra base64 PNG bytes, fully editable in the Popouts tab with interactive crop handles, border, and shadow). Detect cards/buttons and verify crops first with `scripts/inspect_screenshot.py <image> --detect-cards --grid-out /tmp/grid.png` and `--preview-crop x0,y0,x1,y1 --trim-margin --crop-out /tmp/crop.png`.
- **Cross-Image Raster Crop Overlays (`slide.overlays[]`)**: Use `"cropFrom": "other.png"` + `"cropBox"` inside `overlays[]` only when cropping from a different image than the slide's own screenshot.
- **Native Vector Arrow & Icon Overlays (Built-In Library or Iconify API ONLY)**: Pass `"type": "shape"` + `"shapeId"` (e.g. `arrow-curved-up`, `arrow-loop`, `arrow-dashed-curve`, `arrow-straight`) OR `"type": "svg"` + `"iconify": "prefix:name"` (e.g. `ph:arrow-bend-right-down-bold`, `lucide:corner-down-right`, `tabler:arrow-curve-right`). Use `"pointTo": { "screenshot": [u, v], "from": "top-left" | "top-right" | "bottom-left" | "bottom-right" | "left" | "right", "gapPx": 20 }` to auto-compute exact `x`, `y`, `flipX`, `flipY`, and `rotation` so the arrow tip lands cleanly beside the target UI element! (Baked raster PNG `"arrow"` specs are rejected.)
- **Multi-language campaigns**: Pass `"localizedImages": { "en": "raw/home_en.png", "de": "raw/home_de.png" }`, `"headlines": { "en": "...", "de": "..." }`, and `"subheadlines": { "en": "...", "de": "..." }` per slide.
- Relative image paths resolve against `--spec`'s parent directory.

