---
name: screenshot-project-generator
description: >-
  Analyze any mobile application's codebase, documentation, and raw screenshots to design
  a studio-grade, conversion-focused App Store / Play Store screenshot campaign and generate
  a native, self-contained, fully editable `.screenshotproject` file for Screenshot Editor
  (yuzu.shot). Use when the user asks to create an editable Screenshot Editor project from
  an app repository and raw screenshots. Do NOT use to export flattened PNG/JPG images.
user-invocable: true
---

# Screenshot Project Generator

Create a studio-grade, brand-faithful, fully editable **`.screenshotproject`** file for **Screenshot Editor (`yuzu.shot`)** from any mobile application project and its raw screenshots.

## Non-Negotiable Rules

1. **Native editable project only**: The final deliverable MUST be ONE self-contained `.screenshotproject` file built to Screenshot Editor's real JSON format (with all raw screenshots and any breakout/callout overlays embedded inline as base64 Data URLs).
   - **NEVER** deliver flattened PNG or JPG files as the final output (any temporary inspection grids or QA renders in `/tmp` must be deleted before finishing).
   - **NEVER** invent a custom schema or wrap unrelated data with a `.screenshotproject` extension.
   - **NEVER** leave external file paths or temporary dependencies inside the project file.
2. **Dynamic, app-agnostic analysis**: Inspect the target application's actual source code and/or documentation. Never hardcode app names, brand colors, features, headlines, or assume any framework (Flutter, SwiftUI, UIKit, React Native, Kotlin/Compose, Expo, etc.).
3. **Truthful representation**: Treat the codebase/docs as the source of truth and raw screenshots as real UI references. Never invent features, metrics, or UI that do not exist in the app.
4. **Validated & visually audited**: Always run `scripts/validate_project.py`, and whenever Screenshot Editor + a headless browser are available locally, import the file into the real editor and visually inspect every rendered slide before delivering.

---

## Workflow

Follow these phases in order. Read the linked reference docs when needed rather than guessing editor behavior.

### Phase 1: Dynamic Application Understanding

Inspect the current application workspace (source code, docs, or both — whatever is present):

- **Core product**: App name, purpose, primary value proposition, target audience, main user problems, and concrete outcomes/benefits.
- **Real features & concrete proof points**: Inspect screens/views/components, navigation, onboarding flows, models, localization files (e.g., count of real supported languages if notable), README, store metadata, or product docs.
- **Brand & visual identity**: Extract real design tokens from code (theme files, CSS/Tailwind variables, Swift `Asset Catalog` / `Color` extensions, Flutter `ThemeData`, Android `colors.xml`, React Native theme objects, app icon):
  - Primary, secondary, surface, and high-impact accent hex colors (`#rrggbb`).
  - Light vs dark UI polarity and aesthetic mood (bold & approachable, sleek dark fintech, warm wellness, crisp minimal utility, etc.).
  - Font personality used in the app (to match with an available Google Font or System Font in Screenshot Editor).

If essential details are missing from both code and docs (for example, target store size or primary positioning angle), ask brief, targeted questions before building. Never ask questions the codebase already answers.

### Phase 2: Inspect Raw Application Screenshots

Locate and visually inspect **every** supplied raw screenshot using your file-reading tool (and `scripts/inspect_screenshot.py` for exact pixel dimensions & dominant palette):

- Record for each image: file path, pixel dimensions & aspect ratio, what exact screen/state it depicts, UI polarity, visual quality (flag empty states, placeholder data, debug banners, or redundant views), and **high-impact UI elements worth popping out** (hero result cards, input bars, charts, summary pills, floating action buttons).
- Detect localized raw screenshots (e.g., `home_en.png`, `home_de.png`) so they pair under `localizedImages` instead of duplicating slides.
- Choose the matching `outputDevice` (e.g., `iphone-6.9` `1320×2868` or `iphone-6.5` `1284×2778` for iOS portraits, `ipad-12.9` for iPad, `android-phone` / `android-phone-hd` for Android, or `custom` if requested). See [`references/design-capabilities.md`](./references/design-capabilities.md).

### Phase 3: Content Strategy, Headlines & Storytelling Sequence

#### 1. Storytelling & Slide Cadence

Build a purposeful, cohesive narrative sequence rather than dumping every raw screen into slides:

1. Identify the strongest selling points and rank user benefits by download motivation.
2. Pair each high-value benefit with the single best raw screenshot that proves it visually.
3. Structure a deliberate **story + visual cadence** across slides:
   - **Slide 1 (Hero Hook — Clean & Immediate)**: Show the core user action/entry point unobstructed so viewers instantly understand what the app does.
   - **Slide 2 (Hero Output / Core Value — Breakout Spotlight)**: Show the payoff screen with a magnified UI breakout overlay (and optional curved callout arrow pointing to a key result or next-step action) for immediate visual depth.
   - **Slide 3 (Differentiator — Clean Breather Slide)**: Highlight a clear standout capability (e.g., multi-language support, offline mode, smart analytics, customization) with a clean, uncluttered full-screen view to create breathing room.
   - **Slide 4+ (Power Feature / Trust / Outcome — Breakout or Clean)**: Spotlight the killer advanced feature (e.g., AI assistant, deep controls, progress insights) with a focused breakout pop-out where it amplifies clarity.
4. Pick the right slide count for the available material (typically 4–6 punchy slides; fewer if only 2–3 distinct high-value screens exist). Never pad with repetitive or low-value screens.

#### 2. Headline Architecture & Writing Rules (Strict)

Use Screenshot Editor's **Two-Tier Heroic Headline** pattern — pairing **`headline`** (giant ALL-CAPS opening action word) with **`subheadline`** (`subheadlineEnabled: true`, bold ALL-CAPS connected continuation at `subheadlineOpacity: 100`, same font and color) so both tiers read as **ONE single, unbroken, benefit-focused marketing sentence** with dramatic visual hierarchy!

**How the two tiers connect** (`headline` → giant Tier 1; `subheadline` → bold Tier 2 with explicit `\n` break):
- **`TRACK`** → `YOUR ALLOWANCE`
- **`NEVER`** → `MISS A DOSE`
- **`SCAN`** → `ANY PRESCRIPTION\nINSTANTLY`
- **`EXTRACT`** → `NAME, DOSE & SAFETY\nIN ONE TAP`
- **`READ`** → `RESULTS IN 50+\nLANGUAGES`
- **`ASK`** → `AI FOR UNLIMITED\nANSWERS`
- **`CARE`** → `FOR THOSE YOU LOVE`
- **`STAY`** → `IN CONTROL`

**Contrast — WRONG vs CORRECT:**
- **WRONG** (disconnected category label above a separate sentence):
  - `headline`: `REMIND`
  - `subheadline`: `Never Miss a Dose`
- **CORRECT** (one natural, unified command/benefit sentence):
  - `headline`: `NEVER`
  - `subheadline`: `MISS A DOSE`

**Copywriting checklist for every slide:**
- **Lead with ONE giant, high-energy opening action verb/command** in `headline` (1 word ideally, max 2 short words, ALL CAPS) that flows grammatically straight into `subheadline`.
- **Be concrete and specific** using real app proof points (e.g., real counts, real outcomes, real speed like `"IN ONE TAP"`, `"IN SECONDS"`, `"50+ LANGUAGES"`) — never invent unverified claims.
- Keep `subheadline` crisp, scannable, ALL CAPS, `1–2` tight lines (`2–6` words total) with explicit `\n` line breaks for balanced line lengths.
- Vary opening verbs across slides — never repeat the same opening verb across every slide.
- **Avoid**: generic marketing fluff, long sentences, feature-list jargon, low-opacity muted subheadlines (keep `subheadlineOpacity: 100` for high-impact legibility), or disconnected category labels.

### Phase 4: Studio-Grade Visual Direction & Breakout Overlays

Read [`references/design-capabilities.md`](./references/design-capabilities.md) for exact calibrated sizes, colors, and formulas.

1. **Signature Brand Background (Locked Across Gallery)**:
   - Derive a **rich, vibrant diagonal gradient** (`angle: 125–145`) directly from the app's true primary/accent brand color (or a clean brand-matched solid/dark surface if the app's identity is monochrome/editorial).
   - Keep the **same background gradient across all slides** (or ultra-subtle harmonic variation) so the App Store horizontal scroll strip looks like ONE flagship, iconic brand campaign.
   - **Hard editor constraint**: NEVER use `background.type: "image"` (it does not persist across `.screenshotproject` export/import). Keep `noise: false` (or `<= 10` max).
2. **Locked Studio Typography & Full-Device Grid**:
   - Use ONE bold geometric/rounded display font family across all slides matching the app's personality (e.g., `'Nunito', sans-serif`, `'Rubik', sans-serif`, `'Plus Jakarta Sans', sans-serif`, `'Outfit', sans-serif`, `'Montserrat', sans-serif`, or `'SF Pro Rounded', -apple-system`), formatted strictly as `"'Font Name', sans-serif"` for Google Fonts.
   - Calibrate the two-tier text scale proportionally to canvas width (`headlineSize ≈ 13.5–14.5%` of width, `subheadlineSize ≈ 7.3–7.8%` of width, `offsetY: 4.5–5.5`, `lineHeight: 142–150`, `subheadlineOpacity: 100`, crisp WCAG contrast).
   - Lock consistent full-device framing across the gallery (`preset: "studio-full"` → `scale: 71–74`, `x: 50`, `y: 94–97`, `cornerRadius: 46–54`, sleek bezel `frame: { enabled: true, color: "#1d1d1f", width: 8–10, opacity: 90–100 }`, soft shadow) so the entire phone silhouette—including its rounded bottom edge—sits cleanly below the two-tier headline with generous breathing room and zero overlap! (Use `bleed-bottom` or `use3D: true` only when it genuinely fits the app's layout better.)
3. **Strategic UI Breakout Popouts & Vector Callout Elements (Native Editable Popouts & Overlays)**:
   - On **1–2 key feature slides** (never every slide — keep Slide 1 and alternating breather slides clean!), elevate visual depth using Screenshot Editor's native **`popouts[]`** (Popouts tab) for magnified screenshot widgets and **`overlays[]`** (Overlay tab) for vector callout arrows/shapes:
     - **Native Magnified UI Popouts (`popouts[]` — PREFERRED for Cropped Screenshot Buttons, Cards & Pills!)**:
       - Always use native `slide.popouts[]` (instead of baking cropped PNGs into `overlays[]`) when magnifying any component from the slide's own screenshot! Native Popouts stay 100% live-editable in Screenshot Editor's **Popouts** tab (interactive 8-handle crop preview, live position/size/rotation/opacity/cornerRadius/shadow/border controls, and direct canvas drag-to-reposition) with zero duplicate base64 image bloat.
       1. Run `python3 <SKILL_DIR>/scripts/inspect_screenshot.py <raw_img> --detect-cards --grid-out /tmp/grid_slideN.png` and inspect `/tmp/grid_slideN.png` with your file-reading tool. Use the detected card/button bands + the fine 2%/5%/10% grid to determine exact `[x0, y0, x1, y1]` bounds.
       2. **Mandatory crop verification before building**: Run `python3 <SKILL_DIR>/scripts/inspect_screenshot.py <raw_img> --preview-crop x0,y0,x1,y1 --trim-margin --crop-out /tmp/crop_slideN.png` and visually inspect `/tmp/crop_slideN.png` with your file-reading tool! Confirm zero sliced text/corners and zero stray strips from neighboring UI rows; tighten `cropBox` until the widget is razor-clean.
       3. In `campaign-spec.json`, add a `popouts` array on the slide using `"cropBox": [x0, y0, x1, y1]`, `"trimMargin": true`, `"anchorToCrop": true` (default when `x`/`y` omitted), `"magnify": 1.24` (or explicit `width`), `cornerRadius: 14–22` (or `28–40` for floating pill buttons), `shadow`, and optional crisp `border: { enabled: true, color: "#ffffff", width: 3, opacity: 100 }`. `build_project.py` converts `cropBox` to native `cropX`/`cropY`/`cropWidth`/`cropHeight` percentages and auto-anchors center `x`/`y` directly over the widget (or nudge with `"offsetX"` / `"offsetY"` in % of canvas for floating callout offset).
       4. Delete `/tmp/grid_slideN.png` and `/tmp/crop_slideN.png` once verified.
       - *(Reserve raster `overlays[]` with `cropFrom` only when cropping a widget from a *different* screenshot file than the slide's own image.)*
     - **Vector Callout Arrows, Sparkles & Badges (STRICTLY Built-In Library or Online Iconify API — NEVER Baked PNGs!)**:
       - **NEVER** draw or embed raster PNG arrows or icons (`"arrow"` spec is forbidden). Always use native editable vector overlays (`type: "shape"` from `elements-library.js`, or `type: "svg"` fetched live from the **Iconify API** via `"iconify": "prefix:name"`):
         - **Built-in library arrows**: `arrow-curved-up`, `arrow-loop`, `arrow-dashed-curve`, `arrow-straight` (with adjustable `strokeWidth: 7–9.5` so arrows read boldly at App Store thumbnail size).
         - **Online Iconify API icons/arrows**: Search with `python3 <SKILL_DIR>/scripts/inspect_screenshot.py --search-iconify "arrow-bend"` (or `"arrow-curve"`, `"sparkle"`, etc.). Verified crisp arrows: `ph:arrow-bend-right-down-bold`, `ph:arrow-bend-left-down-bold`, `ph:arrow-bend-down-right-bold`, `ph:arrow-bend-down-left-bold`, `ph:arrow-bend-up-right-bold`, `ph:arrow-bend-up-left-bold`, `lucide:corner-down-right`, `lucide:corner-down-left`, `tabler:arrow-curve-right`, `tabler:arrow-curve-left`. `build_project.py` fetches and embeds the SVG inline as `svgContent` so the `.screenshotproject` stays 100% self-contained.
       - **Exact Arrow Placement (`pointTo` — NEVER Guess Arrow `x`/`y`/`rotation`!)**:
         - Always use `pointTo` in `campaign-spec.json`:
           ```json
           {
             "type": "shape",
             "shapeId": "arrow-curved-up",
             "fillColor": "#FFD60A",
             "strokeWidth": 8,
             "scale": 18,
             "pointTo": { "screenshot": [0.82, 0.74], "from": "top-left", "gapPx": 20 }
           }
           ```
           (Or `"type": "svg", "iconify": "ph:arrow-bend-right-down-bold"` with the same `pointTo`!) `build_project.py` automatically selects the optimal `flipX`/`flipY`/`rotation` and solves exact `x`/`y` so the arrowhead tip lands cleanly `gapPx` beside the exact target UI element without covering it!
       - **Eye-Catching Color & Shadow Rules (Mandatory)**:
         - Pick a high-contrast electric accent color that pops immediately against BOTH the slide background gradient AND the local app UI (never dull or tone-on-tone!):
           - On dark / deep / teal / blue / purple / green backgrounds: **Electric Yellow `#FFD60A`** (highest eye-catch), **Pure Crisp White `#FFFFFF`**, **Electric Cyan `#00F0FF`**, or **Neon Lime `#B8FF2C`**.
           - On bright / white / warm / pastel backgrounds: **Electric Coral `#FF2D55`**, **Vivid Red-Orange `#FF3B30`**, **Bold Amber `#FF6B00`**, or **Vivid Cobalt `#007AFF`**.
         - Always keep a crisp alpha-aware drop shadow enabled (`shadow: { enabled: true, color: "#000000", blur: 18, opacity: 45, x: 0, y: 6 }`) on vector callout arrows/icons so they lift cleanly off both dark gradients and light phone UIs.
       - Every popout card/button and every vector arrow, shape, and SVG stays 100% movable (including direct mouse drag-and-drop on the canvas), resizable, recolorable, and editable in Screenshot Editor's **Popouts** and **Overlay** tabs!

### Phase 5: Generate the Native `.screenshotproject` File

Read [`references/project-format.md`](./references/project-format.md) for the full schema and `build_project.py` campaign spec options.

1. Write a clean campaign specification JSON file (in a scratch/temp path) defining `projectName`, `outputDevice`, `currentLanguage`, `projectLanguages`, `defaults`, and ordered `slides[]` (including two-tier `headline` + `subheadline` and any `cropBox` / `arrow` overlays).
2. Run the bundled generator script:
   ```bash
   python3 <SKILL_DIR>/scripts/build_project.py \
     --spec <path/to/campaign-spec.json> \
     --out <path/to/app-name.screenshotproject>
   ```
   Where `<SKILL_DIR>` is the directory containing this `SKILL.md`.
3. Clean up any temporary spec/grid files so only the self-contained `.screenshotproject` deliverable remains at the target path.

### Phase 6: Validate & Visually Audit in Screenshot Editor

Follow [`references/validation-workflow.md`](./references/validation-workflow.md):

1. Run the standalone validator:
   ```bash
   python3 <SKILL_DIR>/scripts/validate_project.py --strict <path/to/output.screenshotproject>
   ```
   Fix **all** errors and inspect every warning (including text-overlap or transparent-overlay shadow warnings).
2. **Live Screenshot Editor Import + Visual Self-Audit (Strongly Recommended)**:
   - Whenever Screenshot Editor is accessible locally and Chrome/Playwright is available, serve Screenshot Editor over HTTP, import the `.screenshotproject` via `importProjectFromFile()`, capture temporary renders of `#preview-canvas` for every slide into `/tmp/` (NOT in the project output!), **visually inspect every slide with your file-reading tool** to verify typography balance, zero text/device overlap, razor-sharp breakout crops, accurate arrow targeting, and visual consistency, iterate if anything can be sharper, verify `exportProjectAsFile()` round-trip, and **delete all temporary `/tmp/` preview PNGs before finishing**.

### Phase 7: Report Deliverables to the User

Provide a concise final report containing:
- Exact path to the generated `.screenshotproject` file (and file size).
- Target `outputDevice` & dimensions, language(s), brand gradient/font choices, and visual cadence.
- Slide-by-slide summary (order, raw screenshot used, Tier 1 giant verb + Tier 2 connected benefit, any breakout/callout overlays, and strategic purpose).
- Validation & visual QA results.
- One-line reminder of how to open and edit it in Screenshot Editor:
  *Serve Screenshot Editor locally (`python3 -m http.server 8000`) or open the hosted app → click the **Project** dropdown (top-left) → **Import Project...** → select the `.screenshotproject` file.*
