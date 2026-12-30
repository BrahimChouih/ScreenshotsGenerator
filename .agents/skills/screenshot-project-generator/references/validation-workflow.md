# Validation & Editor Import Verification Workflow

Never treat a `.screenshotproject` file as complete solely because the file was written. Always run automated structural validation AND, whenever Screenshot Editor is available locally, verify a real import/open/re-save round-trip.

---

## Step 1: Automated Structural & Geometric Validation

Run the bundled pure-Python validator on the generated `.screenshotproject`:

```bash
python3 <SKILL_DIR>/scripts/validate_project.py <path/to/project.screenshotproject>
```

The validator verifies every contract enforced by Screenshot Editor:

1. **JSON & Top-Level Envelope**: Valid UTF-8 JSON; `version` truthy (`1`), `project.name` non-empty, `project.formatVersion == 2`, `state` object present.
2. **Canvas & Language Consistency**: Valid `outputDevice` (one of 14 presets or `custom` with `100..4000` dims), `currentLanguage` in `projectLanguages`, all language codes supported by `languageFlags`.
3. **Self-Contained Embedded Assets**: Every slide has `localizedImages` with valid `data:image/(png|jpeg|webp|gif);base64,...` strings that decode cleanly into valid image headers with positive pixel dimensions. No broken paths or external URLs.
4. **No Non-Persisting Features**: Fails if `background.type == "image"` (which cannot survive export/import in Screenshot Editor).
5. **Strict Rendering & UI Safety**:
   - All nested objects (`gradient.stops`, `shadow`, `frame`, `rotation3D`, `overlays`, `headlines`, `subheadlines`, `defaults`) exist with expected types so `syncUIWithState()` and `updateCanvas()` never throw.
   - All hex colors are 6-digit `#rrggbb` (required by `<input type="color">` and `drawScreenshotToContext`).
   - Text `position` is `"top"` or `"bottom"`, weights are valid strings (`"300"`–`"900"`), and font strings match system fonts or `"'Font Name', ..."`.
   - Overlays use `imageSrc` (decodable base64 Data URL) and do not contain raw `image` objects.
6. **Layout, Overlay & Popout Placement & Contrast Heuristics**:
   - Estimates headline bounding box vs 2D screenshot bounding box on the target canvas and warns if text is likely to collide with the device mockup or exceed UI slider bounds.
   - Checks every overlay's and popout's exact canvas bounding box for off-canvas clipping and headline collisions, and validates popout crop bounds, shadow/border hex colors, and slider ranges.
   - Checks vector overlay (`shape`/`svg`) WCAG contrast against the slide background so dull/low-contrast arrow colors are caught automatically.
   - Flags baked transparent PNG arrows/icons and recommends native `type: "shape"` or Iconify `type: "svg"` overlays.

Fix every reported error (exit code != 0) and inspect any warnings before proceeding.

---

## Step 2: Live Screenshot Editor Import & Round-Trip Verification

When Screenshot Editor's source directory is available locally (or running in a browser):

### Option A: Automated Headless Verification (Recommended when Playwright/Chromium is available)

1. Start Screenshot Editor over local HTTP in the background:
   ```bash
   python3 -m http.server 8000 --directory <SCREENSHOT_EDITOR_DIR>
   ```
   *(Never open `index.html` via `file://` — IndexedDB persistence and 3D `.glb` loading require HTTP.)*
2. Load `http://localhost:8000` in a browser, upload the `.screenshotproject` file via `#import-project-input`, and verify:
   - Zero uncaught `pageerror` or `console.error` events.
   - The success alert reports `"Project \"...\" imported successfully with N screenshot(s)!"`.
   - `state.screenshots.length` matches the expected slide count and slide order matches the strategy.
   - Clicking through every slide (`0..N-1`) renders non-blank pixels on `#preview-canvas`, updates `#headline-text` (and `#subheadline-text` when enabled) to the expected editable copy, and keeps controls interactive.
   - **Visual Self-Audit (Scratch QA Only)**: Export each slide's live `#preview-canvas` via `canvas.toDataURL('image/png')` to a temporary scratch folder (e.g., `/tmp/ssed-qa/`), inspect every slide visually with your file-reading tool to verify typography hierarchy, zero text/device overlap, razor-sharp breakout card crops, accurate callout arrow targeting, and consistent gallery polish. Iterate on `campaign-spec.json` if any alignment can be improved, then **delete `/tmp/ssed-qa/`** before delivering!
   - Editing a headline or style updates the canvas cleanly and saves to IndexedDB without errors.
   - Triggering `exportProjectAsFile()` produces a valid `.screenshotproject` JSON with the same slides and embedded assets.
   - Reloading the page restores the imported project cleanly from IndexedDB (`loadState()`), including all overlays hydrated cleanly.
3. Stop the temporary HTTP server when finished.

### Option B: Manual Verification in Screenshot Editor (Fallback when no headless browser is installed)

If no automated browser runner is available in the environment:

1. Start Screenshot Editor (`python3 -m http.server 8000` in the Screenshot Editor directory, or open the hosted editor at `https://yuzu-hub.github.io/appscreen/`).
2. Click the **Project** selector dropdown in the top-left sidebar → click **Import Project...** → choose the generated `.screenshotproject` file.
3. Verify the 8-point acceptance checklist below.

---

## 8-Point Acceptance Checklist

- [ ] `.screenshotproject` passes `validate_project.py` with 0 errors.
- [ ] Screenshot Editor imports and opens the project with zero errors.
- [ ] Every designed slide renders correctly in the main canvas and side previews.
- [ ] All raw app screenshot images (and any overlays) display sharply with zero broken assets.
- [ ] Headlines, fonts, colors, backgrounds, and device positions remain fully editable in the right sidebar.
- [ ] Slides appear in the exact intended storytelling sequence.
- [ ] No external file path dependencies exist — moving the `.screenshotproject` file to another folder still opens identically.
- [ ] Re-exporting the project from Screenshot Editor (`Project dropdown → export icon`) succeeds without errors.
