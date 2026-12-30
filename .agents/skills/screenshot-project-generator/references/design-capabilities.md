# Screenshot Editor Design Capabilities, Math & Studio Craft Guide

Exact rendering formulas, calibrated studio-grade typography/layout recipes, UI breakout & callout overlay techniques, and editor quirks extracted from `app.js`, `index.html`, and `three-renderer.js`.

---

## 1. Supported Output Dimensions (`state.outputDevice`)

| `outputDevice` Key | Display Name | Width × Height (px) | Typical Use |
| --- | --- | --- | --- |
| `iphone-6.9` | iPhone 6.9" *(default)* | `1320 × 2868` | Primary Apple App Store iPhone submission |
| `iphone-6.7` | iPhone 6.7" | `1290 × 2796` | iPhone 15/14 Pro Max App Store size |
| `iphone-6.5` | iPhone 6.5" | `1284 × 2778` | iPhone 6.5" App Store size |
| `iphone-5.5` | iPhone 5.5" | `1242 × 2208` | Legacy 16:9 iPhone |
| `ipad-12.9` | iPad 12.9" | `2048 × 2732` | App Store iPad Pro 12.9"/13" |
| `ipad-11` | iPad 11" | `1668 × 2388` | App Store iPad 11" |
| `android-phone` | Android Phone | `1080 × 1920` | Google Play phone screenshots |
| `android-phone-hd` | Android Phone HD | `1440 × 2560` | High-res Google Play phone |
| `android-tablet-7` | Android Tablet 7" | `1200 × 1920` | Google Play 7" tablet |
| `android-tablet-10` | Android Tablet 10" | `1600 × 2560` | Google Play 10" tablet |
| `web-og` | Open Graph | `1200 × 630` | Link preview card |
| `web-twitter` | Twitter/X Card | `1200 × 675` | Social card |
| `web-hero` | Website Hero | `1920 × 1080` | Landing page hero |
| `web-feature` | Feature Graphic | `1024 × 500` | Google Play Feature Graphic |
| `custom` | Custom Size | `customWidth × customHeight` | `100`–`4000` px each |

---

## 2. Signature Two-Tier Heroic Typography Math

Screenshot Editor renders `headline` and `subheadline` sequentially (`app.js` `drawText()`):

```js
const textY = dims.height * (text.offsetY / 100);          // position === 'top'
const lineHeight = text.headlineSize * (text.lineHeight / 100);
// For a 1-line giant verb headline, subheadline starts at:
const subY = textY + lineHeight;                           // exact vertical anchor!
const subLineHeight = text.subheadlineSize * 1.4;
```

### Calibrated Two-Tier Typography Scale (Studio Gold Standard)

Pairing a **giant 1-word ALL-CAPS opening verb** in `headline` with a **bold ALL-CAPS 1–2 line connected continuation** in `subheadline` (`subheadlineOpacity: 100`, matching color & font) produces maximum App Store thumbnail punch:

| Canvas (`outputDevice`) | `headlineSize` | `headlineWeight` | `lineHeight` | `subheadlineSize` | `subheadlineWeight` | `subheadlineOpacity` | `offsetY` | Total Text Bottom |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `iphone-6.9` (`1320×2868`) | `176`–`184` | `"800"` | `145`–`150` | `96`–`102` | `"700"` | `100` | `4.5`–`5` | `~22.5%` |
| `iphone-6.7` (`1290×2796`) | `172`–`180` | `"800"` | `145`–`150` | `94`–`100` | `"700"` | `100` | `4.5`–`5` | `~22.5%` |
| `iphone-6.5` (`1284×2778`) | `170`–`178` | `"800"` | `145`–`150` | `94`–`100` | `"700"` | `100` | `4.5`–`5` | `~22.5%` |
| `android-phone` (`1080×1920`) | `134`–`144` | `"800"` | `135`–`142` | `72`–`78` | `"700"` | `100` | `4`–`4.5` | `~24.5%` |
| `android-phone-hd` (`1440×2560`) | `180`–`192` | `"800"` | `135`–`142` | `96`–`104` | `"700"` | `100` | `4`–`4.5` | `~24.5%` |
| `ipad-12.9` (`2048×2732`) | `190`–`210` | `"800"` | `140`–`148` | `104`–`114` | `"700"` | `100` | `4.5`–`5` | `~22%` |

- **Alignment**: Always horizontally centered (`ctx.textAlign = 'center'`) with `8%` horizontal margin on each side (`maxWidth = 0.84 × dims.width`).
- **Line breaks**: Always insert explicit `\n` inside `subheadline` to produce balanced 2-line stacks (e.g., `"ANY PRESCRIPTION\nINSTANTLY"`, `"NAME, DOSE & SAFETY\nIN ONE TAP"`, `"RESULTS IN 50+\nLANGUAGES"`). Keep each line `<= 18–20` characters so it never unexpectedly wraps to a 3rd line!
- **Display Font Pairing** (pick ONE consistent font family matching the app's personality):
  - **Approachable / Consumer / Health / Friendly**: `'Nunito', sans-serif`, `'Rubik', sans-serif`, `'Quicksand', sans-serif`, `'SF Pro Rounded', -apple-system`
  - **Modern SaaS / Fintech / Productivity / AI**: `'Plus Jakarta Sans', sans-serif`, `'Outfit', sans-serif`, `'Inter', sans-serif`, `'Manrope', sans-serif`, `'DM Sans', sans-serif`
  - **Bold Athletic / Media / High-Energy**: `'Montserrat', sans-serif`, `'Poppins', sans-serif`, `'Space Grotesk', sans-serif`, `'Barlow', sans-serif`
  - **Editorial / Luxury / Lifestyle**: `'Playfair Display', serif`, `'DM Serif Display', serif`, `'Fraunces', serif`
  - **System Fonts (100% offline, zero web-font load)**:
    - `"-apple-system, BlinkMacSystemFont, 'SF Pro Display'"`
    - `"'SF Pro Rounded', -apple-system"`
    - `"'Helvetica Neue', Helvetica"`
    - `"'Avenir Next', Avenir"`
    - `"Georgia, serif"`, `"Arial, sans-serif"`, `"'Times New Roman', serif"`, `"'Courier New', monospace"`, `"Verdana, sans-serif"`, `"'Trebuchet MS', sans-serif"`
  - **Google Font syntax**: Wrap the exact family name in single quotes (e.g., `"'Rubik', sans-serif"`) so `updateSingleFontPickerPreview()` extracts and loads weights `300..900` automatically.

---

## 3. Background Capabilities & Brand Gradient Craft

- **Gradient (`type: "gradient"`)**: Linear gradient with >= 2 stops (`{ color: "#rrggbb", position: 0..100 }`).
  - Canvas vector: `x1 = w/2 - cos(a)*w`, `y1 = h/2 - sin(a)*h`, `x2 = w/2 + cos(a)*w`, `y2 = h/2 + sin(a)*h`.
  - **Calibrated studio diagonal gradient**: Use `angle: 125–145` with a rich deeper brand shade at `0%` (top-right/top area — ensures razor-sharp contrast behind white headlines!) transitioning to a brighter, luminous brand shade at `100%` (bottom-left — frames the dark phone bezel with vivid energy!).
  - **Gallery lock**: Keep the **exact same gradient** across every slide in the campaign so the App Store horizontal carousel reads as one iconic, cohesive brand.
- **Solid (`type: "solid"`)**: Flat fill using `background.solid` (`#rrggbb`). Best for ultra-minimal or high-fashion monochrome brands.
- **Noise (`noise: true/false`, `noiseIntensity: 0..100`)**:
  - **Quirk**: Main canvas scales noise by `intensity / 100 * 50`, while side previews (`drawNoiseToContext`) scale by `intensity / 100 * 255` (5× stronger). Keep `noise: false` by default, or `<= 10` max.
- **Hard limitation — Background Images**: NEVER use `background.type: "image"`. Screenshot Editor stores `background.image` as an `HTMLImageElement` without a Data URL string, so image backgrounds are lost on export/import.

---

## 4. 2D Device Rendering Math & Locked Studio Grid Recipes

In 2D mode (`use3D: false`), Screenshot Editor computes:

```js
const scale = settings.scale / 100;
let imgWidth = dims.width * scale;
let imgHeight = (img.height / img.width) * imgWidth;
if (imgHeight > dims.height * scale) {
    imgHeight = dims.height * scale;
    imgWidth = (img.width / img.height) * imgHeight;
}
const x = (dims.width - imgWidth) * (settings.x / 100);
const y = (dims.height - imgHeight) * (settings.y / 100);
const radius = settings.cornerRadius * (imgWidth / 400);
const frameWidth = settings.frame.width * (imgWidth / 400);
```

### Recommended Primary Grid: `studio-full` (Locked Full-Phone Framing)

Matches top-performing App Store campaigns where the entire phone silhouette—including top status bar AND bottom rounded edge—sits crisply beneath the two-tier headline:

- `scale`: `71`–`74` (`imgHeight ≈ 72%` of canvas height, `imgWidth ≈ 67%–71%` of canvas width)
- `x`: `50`, `y`: `94`–`97` (device top sits cleanly at `~26.5%–27.5%`, leaving a generous `~4%–5%` breathing gap below the two-tier text ending at `~22.5%`, and device bottom floats `~15–25 px` above the bottom canvas edge!)
- `cornerRadius`: `44`–`54` (at `imgWidth ≈ 900`, `radius ≈ 100–120 px` matching modern edge-to-edge phone screens)
- `frame`: `{ enabled: true, color: "#1d1d1f", width: 8–10, opacity: 90–100 }` (crisp `~18–24 px` dark titanium bezel)
- `shadow`: `{ enabled: true, color: "#000000", blur: 42–50, opacity: 28–34, x: 0, y: 16–22 }`

### Alternative 2D Recipes (Use only when appropriate for the app)

- **Hero Bleed-Bottom**: `scale: 82`, `x: 50`, `y: 122`, `rotation: 0` (phone bleeds off bottom; top starts at `~22%` — pair with slightly higher `offsetY: 4` or compact 1-line `subheadline`).
- **Bottom Headline + Bleed-Top**: `position: "bottom"`, `offsetY: 5`, `scale: 78`, `x: 50`, `y: -18` (great when top of UI is the main focus).
- **Subtle Editorial Tilt**: `scale: 70`, `x: 50`, `y: 92`, `rotation: -5` or `+5`.

### Built-In Position Presets (`applyPositionPreset`)

| Preset Name | `scale` | `x` | `y` | `rotation` | `perspective` |
| --- | --- | --- | --- | --- | --- |
| `studio-full` *(skill preset)* | 72 | 50 | 95 | 0 | 0 |
| `centered` | 70 | 50 | 50 | 0 | 0 |
| `bleed-bottom` | 85 | 50 | 120 | 0 | 0 |
| `bleed-top` | 85 | 50 | -20 | 0 | 0 |
| `float-center` | 60 | 50 | 50 | 0 | 0 |
| `tilt-left` | 65 | 50 | 60 | -8 | 0 |
| `tilt-right` | 65 | 50 | 60 | 8 | 0 |
| `perspective` | 65 | 50 | 50 | 0 | 15 |
| `float-bottom` | 55 | 50 | 70 | 0 | 0 |

---

## 5. UI Breakout Overlays & Curved Callout Arrows (Secret Sauce)

Screenshot Editor renders `screenshot.overlays[]` **on top of the device screenshot** (`drawOverlays()`):

```js
let imgWidth = dims.width * (ol.scale / 100);
let imgHeight = (img.height / img.width) * imgWidth;
const x = (dims.width - imgWidth) * (ol.x / 100);
const y = (dims.height - imgHeight) * (ol.y / 100);
const radius = ol.cornerRadius * (imgWidth / 400);
```

### Pattern A: Magnified UI Breakout Card (Breaks Past Phone Bezels)

Crop a high-value UI widget (e.g., result photo card, chart card, metric card, summary panel) from the raw screenshot using `cropBox: [x0, y0, x1, y1]` (measured with `scripts/inspect_screenshot.py --grid-out`):
- **`scale`**: `78`–`84` (strictly wider than the `~68%–71%` phone frame so it dramatically overlaps both left and right edges!)
- **`x`**: `50` (horizontally centered over the phone)
- **`y`**: align vertically over the widget's natural position on the phone (`y ≈ 38–55` for upper/mid cards)
- **`cornerRadius`**: `14`–`22` (clean card corners)
- **`shadow`**: `{ enabled: true, color: "#000000", blur: 40, opacity: 45, x: 0, y: 18 }` (deep floating elevation!)

### Pattern B: Magnified Bottom Input / Action Pill Breakout

Crop a bottom chat input bar, search bar, or primary CTA bar from the raw screenshot:
- **`scale`**: `88`–`92` (bold, full-width floating pill extending well beyond both phone sides!)
- **`x`**: `50`, **`y`**: `93`–`96`
- **`cornerRadius`**: `40`–`60` (smooth pill silhouette)
- **`shadow`**: `{ enabled: true, color: "#000000", blur: 45, opacity: 50, x: 0, y: 20 }`

### Pattern C: Curved Attention Callout Arrow Overlay

Highlight a key action button, FAB, highlighted row, or breakout widget using `build_project.py`'s built-in `arrow` renderer (4×-supersampled anti-aliased Bezier curve on a transparent PNG):
- **CRITICAL EDITOR BUG TO AVOID**: Screenshot Editor's `drawOverlays()` draws a **solid black filled rounded rectangle** whenever `ol.shadow.enabled === true`. For any transparent PNG (arrows, stickers, cutout icons), **`shadow.enabled` MUST be `false` and `cornerRadius` MUST be `0`**! Instead, enable `"softShadow": true` inside the `arrow` spec so the soft drop shadow is baked cleanly into the transparent PNG alpha channel!
- **Color choice**: Pick a high-contrast accent color that pops unmistakably against both the UI and background (never assume one fixed color for all apps — e.g., bold crimson `#ff1e1e` on cool teal/blue/dark UIs, bright amber `#ffb703` on deep indigo/purple, crisp white `#ffffff` or emerald `#10b981` on warm red/orange).
- **Placement**: Size `scale: 28–42`, position cleanly with `x`/`y` so the tail originates from open space or a related label and the tip lands cleanly just beside (not obscuring!) the target button or widget.

### Gallery Cadence Rule for Overlays
- **DO** use breakout pop-outs + callout arrows on **1–2 key feature slides** (e.g., Slide 2 and Slide 4).
- **DO NOT** put overlays on every single slide — keep Slide 1 (Hero Hook) and alternating breather slides (e.g., Slide 3) clean and unobstructed so the gallery feels intentional, balanced, and premium.

---

## 6. 3D Device Mode (`use3D: true`)

- **Models**: `device3D: "iphone"` (`models/iphone-15-pro-max.glb`) or `"samsung"` (`models/samsung-galaxy-s25-ultra.glb`).
- **Positioning (`formatVersion: 2`)**: `availableSpaceY = (1 - scale/100) * 2`, `availableSpaceX = (1 - scale/100) * 0.9`. Keep `scale` in `68..80` (never `100`).
- **Rotation**: `rotation3D: { x, y, z }` in `-45..45` (subtle angles like `{ x: 4, y: -14, z: 2 }`).
- **Tradeoffs**: 2D `shadow`, `frame`, `cornerRadius`, `rotation`, and `perspective` are unused in 3D mode; requires HTTP serving + browser WebGL.

---

## 7. Known Screenshot Editor Quirks to Account For

1. **Background images do not persist**: Always use `gradient` or `solid`.
2. **Transparent overlay `shadow.enabled: true` paints a solid black box**: Always set `shadow.enabled: false` and `cornerRadius: 0` on transparent PNG overlays (arrows/badges).
3. **`syncUIWithState()` omits `screenshot-y` slider sync**: Canvas rendering, saving, and re-exporting all use `screenshot.y` accurately; only the right-sidebar `Vertical Position` slider display retains its prior number until nudged.
4. **Side-preview `shadow.color` format**: Must be strict 6-digit `#rrggbb` (side previews append 2-digit hex alpha directly).
5. **Overlay hydration on initial import**: Overlays (`imageSrc`) hydrate on slide 0 immediately via `updateOverlaysList()` and across all slides when visited or after page reload (`loadState()`).
6. **UI Slider Bounds**: Keep values inside HTML `<input>` bounds:
   - `screenshot.scale`: `30..100`, `x`/`y`: `-30..130`, `cornerRadius`: `0..100`, `rotation`: `-45..45`, `rotation3D.*`: `-45..45`
   - `shadow.blur`: `0..100`, `opacity`: `0..100`, `x`: `-50..50`, `y`: `-50..100`
   - `frame.width`: `1..50`, `opacity`: `0..100`
   - `headlineSize`: `12..300`, `subheadlineSize`: `12..200`, `offsetY`: `0..100`, `lineHeight`: `80..250`, `subheadlineOpacity`: `0..100`
   - `overlay.scale`: `5..120`, `opacity`: `0..100`, `x`/`y`: `-50..150`, `rotation`: `-180..180`, `cornerRadius`: `0..100`, `strokeWidth`: `0..24` (`0.5` step; `0.5..24` on stroke-based shapes and SVGs)
