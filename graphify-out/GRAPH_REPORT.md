# Graph Report - ScreenshotsGenerator  (2026-12-30)

## Corpus Check
- 32 files · ~148,851 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 614 nodes · 1133 edges · 64 communities (35 shown, 29 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.69)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2607b62f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Screenshot Editor Design Capabilities, Math & Studio Craft Guide
- app.js
- build
- setupEventListeners
- package.json
- three-renderer.js
- language-utils.js
- speckit.analyze.md
- magical-titles.js
- getScreenshotSettings
- SpecKit Analyze Command
- main.js
- speckit.specify.md
- Canvas Rendering Pipeline Architecture
- llm.js
- dependencies
- elements-library.js
- setupEventListeners
- Main App HTML Shell
- CLAUDE.md
- Docker Compose AppScreen Service
- App Store Screenshot Generator
- preload.js
- graphify.md
- App Showcase Screenshot Image
- switchProject
- Native `.screenshotproject` File Format Reference
- GitHub Funding Configuration
- Build and Publish Docker Image Workflow
- Build Electron App Workflow
- Electron Preferences Window
- Application Favicon Asset
- speckit.plan.md
- Task Generation Rules
- getScreenshotSettings
- graphify.md
- speckit.checklist.md
- removeProjectLanguage
- speckit.clarify.md
- speckit.constitution.md
- speckit.implement.md
- speckit.taskstoissues.md
- preload-preferences.js
- translateAllText
- Validation & Editor Import Verification Workflow
- createNewScreenshot
- SpecKit Checklist Command
- SpecKit Clarify Command
- SpecKit Constitution Command
- SpecKit Implement Command
- SpecKit Plan Command
- SpecKit Specify Command
- SpecKit Tasks Command
- SpecKit Tasks to Issues Command
- 3D iPhone Rendering Architecture
- AI Provider Selection UI
- App Store Screenshot Generator Documentation
- build_project.py
- SKILL.md
- saveState
- updateCanvas
- 5. UI Breakout Overlays & Curved Callout Arrows (Secret Sauce)
- Nested Object Schemas
- 4. 2D Device Rendering Math & Locked Studio Grid Recipes

## God Nodes (most connected - your core abstractions)
1. `updateCanvas()` - 52 edges
2. `setupEventListeners()` - 47 edges
3. `syncUIWithState()` - 34 edges
4. `getCurrentScreenshot()` - 24 edges
5. `saveState()` - 18 edges
6. `getTextSettings()` - 17 edges
7. `updateScreenshotList()` - 16 edges
8. `switchProject()` - 14 edges
9. `validate_project_data()` - 13 edges
10. `updateGradientStopsUI()` - 13 edges

## Surprising Connections (you probably didn't know these)
- `setupEventListeners()` --indirect_call--> `closeScreenshotTranslationsModal()`  [INFERRED]
  app.js → language-utils.js
- `setupEventListeners()` --indirect_call--> `handleTranslationFileSelect()`  [INFERRED]
  app.js → language-utils.js
- `setupEventListeners()` --indirect_call--> `generateMagicalTitles()`  [INFERRED]
  app.js → magical-titles.js
- `setupEventListeners()` --indirect_call--> `hideMagicalTitlesDialog()`  [INFERRED]
  app.js → magical-titles.js
- `Main App HTML Shell` --references--> `About Info Icon SVG Asset`  [EXTRACTED]
  index.html → img/info.svg

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **SpecKit Workflow Suite** — _opencode_command_speckit_specify_speckit_specify_command, _opencode_command_speckit_plan_speckit_plan_command, _opencode_command_speckit_tasks_speckit_tasks_command, _opencode_command_speckit_implement_speckit_implement_command [EXTRACTED 1.00]

## Communities (64 total, 29 thin omitted)

### Community 0 - "Screenshot Editor Design Capabilities, Math & Studio Craft Guide"
Cohesion: 0.29
Nodes (7): 1. Supported Output Dimensions (`state.outputDevice`), 2. Signature Two-Tier Heroic Typography Math, 3. Background Capabilities & Brand Gradient Craft, 6. 3D Device Mode (`use3D: true`), 7. Known Screenshot Editor Quirks to Account For, Calibrated Two-Tier Typography Scale (Studio Gold Standard), Screenshot Editor Design Capabilities, Math & Studio Craft Guide

### Community 1 - "app.js"
Cohesion: 0.07
Nodes (40): artboardStrip, cancelTransfer(), canvas, canvasArea, canvasViewport, canvasWrapper, convertProject(), ctx (+32 more)

### Community 2 - "build"
Cohesion: 0.06
Nodes (33): build, appId, directories, dmg, files, linux, mac, productName (+25 more)

### Community 3 - "setupEventListeners"
Cohesion: 0.08
Nodes (50): addHeadlineLanguage(), addProjectLanguage(), addSubheadlineLanguage(), aiTranslateAll(), applyPositionPreset(), applyTranslations(), closeLanguagesModal(), createProject() (+42 more)

### Community 4 - "package.json"
Cohesion: 0.07
Nodes (26): electron, electron-builder, author, email, name, url, description, devDependencies (+18 more)

### Community 5 - "three-renderer.js"
Cohesion: 0.17
Nodes (20): animateThreeJS(), basePositionOffset, createRoundedScreenImage(), createScreenOverlay(), deviceConfigs, getUse3D(), initThreeJS(), loadCachedPhoneModel() (+12 more)

### Community 6 - "language-utils.js"
Cohesion: 0.13
Nodes (12): addLocalizedImage(), closeDuplicateDialog(), closeScreenshotTranslationsModal(), duplicateQueue, findScreenshotByBaseFilename(), getBaseFilename(), handleTranslationFileSelect(), initDuplicateDialogListeners() (+4 more)

### Community 7 - "speckit.analyze.md"
Cohesion: 0.08
Nodes (23): 1. Initialize Analysis Context, 2. Load Artifacts (Progressive Disclosure), 3. Build Semantic Models, 4. Detection Passes (Token-Efficient Analysis), 5. Severity Assignment, 6. Produce Compact Analysis Report, 7. Provide Next Actions, 8. Offer Remediation (+15 more)

### Community 8 - "magical-titles.js"
Cohesion: 0.31
Nodes (9): dismissMagicalTitlesTooltip(), generateMagicalTitles(), generateTitlesWithAnthropic(), generateTitlesWithGoogle(), generateTitlesWithOpenAI(), getScreenshotDataUrl(), hideMagicalTitlesDialog(), parseDataUrl() (+1 more)

### Community 9 - "getScreenshotSettings"
Cohesion: 0.20
Nodes (15): drawBackgroundToContext(), drawDeviceFrame(), drawDeviceFrameToContext(), drawNoiseToContext(), drawPopouts(), drawPopoutsToContext(), drawScreenshot(), drawScreenshotToContext() (+7 more)

### Community 11 - "main.js"
Cohesion: 0.24
Nodes (10): { app, BrowserWindow, Menu, shell, dialog, ipcMain }, createMenu(), createWindow(), fs, isDev, path, showAboutWindow(), showPreferencesWindow() (+2 more)

### Community 12 - "speckit.specify.md"
Cohesion: 0.25
Nodes (7): For AI Generation, General Guidelines, Outline, Quick Guidelines, Section Requirements, Success Criteria Guidelines, User Input

### Community 14 - "llm.js"
Cohesion: 0.33
Nodes (3): generateModelOptions(), getSelectedModel(), llmProviders

### Community 15 - "dependencies"
Cohesion: 0.33
Nodes (5): @kilocode/plugin, @opencode-ai/plugin, dependencies, @kilocode/plugin, @opencode-ai/plugin

### Community 16 - "elements-library.js"
Cohesion: 0.12
Nodes (24): initElementsPicker(), setOverlaySetting(), _analyzeSvgElement(), analyzeSvgStroke(), ELEMENT_CATEGORIES, ELEMENT_SWATCH_COLORS, _elementImageCache, ELEMENTS_LIBRARY (+16 more)

### Community 17 - "setupEventListeners"
Cohesion: 0.23
Nodes (15): addOverlay(), addShapeOverlay(), addSvgOverlay(), deleteOverlay(), drawOverlays(), drawOverlaysToContext(), getCanvasDimensions(), getCurrentScreenshot() (+7 more)

### Community 18 - "Main App HTML Shell"
Cohesion: 0.67
Nodes (3): About Info Icon SVG Asset, External CDN Scripts Integration, Main App HTML Shell

### Community 19 - "CLAUDE.md"
Cohesion: 0.25
Nodes (6): Agent Instructions, Architecture, Development, External Dependencies, Key Functions, Project Overview

### Community 21 - "App Store Screenshot Generator"
Cohesion: 0.08
Nodes (24): AI Translation, App Store Screenshot Generator, Apps Using This Project, Author, Backgrounds, Building locally, Credits, Device Mockups (+16 more)

### Community 25 - "switchProject"
Cohesion: 0.23
Nodes (23): _bg_average_rgb(), _check_2d_layout_overlap(), _check_font(), _check_hex(), _check_overlays_geometry_and_contrast(), _check_range(), _contrast_ratio(), decode_data_url() (+15 more)

### Community 26 - "Native `.screenshotproject` File Format Reference"
Cohesion: 0.20
Nodes (10): 1. Storytelling & Slide Cadence, 2. Headline Architecture & Writing Rules (Strict), Phase 1: Dynamic Application Understanding, Phase 2: Inspect Raw Application Screenshots, Phase 3: Content Strategy, Headlines & Storytelling Sequence, Phase 4: Studio-Grade Visual Direction & Breakout Overlays, Phase 5: Generate the Native `.screenshotproject` File, Phase 6: Validate & Visually Audit in Screenshot Editor (+2 more)

### Community 32 - "speckit.plan.md"
Cohesion: 0.29
Nodes (6): Key rules, Outline, Phase 0: Outline & Research, Phase 1: Design & Contracts, Phases, User Input

### Community 33 - "Task Generation Rules"
Cohesion: 0.29
Nodes (6): Checklist Format (REQUIRED), Outline, Phase Structure, Task Generation Rules, Task Organization, User Input

### Community 34 - "getScreenshotSettings"
Cohesion: 0.11
Nodes (18): 10. Skill Structure and Documentation, 11. Important Constraints, 1. Analyze Screenshot Editor, 2. Create a Reusable AI Agent Skill, 3. Dynamic Application Understanding, 4. Screenshot Content Strategy (Very Important), 5. Screenshot Storytelling and Ordering, 6. Design and Visual Direction (+10 more)

### Community 36 - "speckit.checklist.md"
Cohesion: 0.33
Nodes (5): Anti-Examples: What NOT To Do, Checklist Purpose: "Unit Tests for English", Example Checklist Types & Sample Items, Execution Steps, User Input

### Community 37 - "removeProjectLanguage"
Cohesion: 0.33
Nodes (12): addPopout(), deletePopout(), formatValue(), getCropPreviewLayout(), getPopouts(), getSelectedPopout(), setPopoutProperty(), setupCropPreviewDrag() (+4 more)

### Community 43 - "translateAllText"
Cohesion: 0.22
Nodes (9): Campaign Spec Input Format for `scripts/build_project.py`, Lifecycle Inside Screenshot Editor, Mandatory Top-Level Checks in `importProjectFromFile()`, Native `.screenshotproject` File Format Reference, Overview, Spec Helper Capabilities, `state.screenshots[]` Entry Schema, Supported Language Codes (+1 more)

### Community 44 - "Validation & Editor Import Verification Workflow"
Cohesion: 0.29
Nodes (6): 8-Point Acceptance Checklist, Option A: Automated Headless Verification (Recommended when Playwright/Chromium is available), Option B: Manual Verification in Screenshot Editor (Fallback when no headless browser is installed), Step 1: Automated Structural & Geometric Validation, Step 2: Live Screenshot Editor Import & Round-Trip Verification, Validation & Editor Import Verification Workflow

### Community 45 - "createNewScreenshot"
Cohesion: 0.29
Nodes (7): createNewScreenshot(), handleFiles(), handleFilesFromElectron(), processElectronFilesSequentially(), processElectronImageFile(), processFilesSequentially(), processImageFile()

### Community 57 - "build_project.py"
Cohesion: 0.08
Nodes (49): _apply_point_to(), build_overlays(), build_project(), _choose_arrow_orientation(), compute_screenshot_rect(), crop_ui_breakout(), deep_merge(), encode_image_bytes() (+41 more)

### Community 59 - "saveState"
Cohesion: 0.31
Nodes (10): applyCanvasZoomLayout(), fitAllArtboards(), getArtboardGap(), getPreviewScale(), scrollArtboardIntoView(), setCanvasZoom(), setupZoomControls(), stepCanvasZoom() (+2 more)

### Community 60 - "updateCanvas"
Cohesion: 0.31
Nodes (18): applyStyleToAll(), drawBackground(), drawNoise(), duplicateScreenshot(), getBackground(), importProjectFromFile(), init(), initSync() (+10 more)

### Community 61 - "5. UI Breakout Overlays & Curved Callout Arrows (Secret Sauce)"
Cohesion: 0.40
Nodes (5): 5. UI Breakout Overlays & Curved Callout Arrows (Secret Sauce), Gallery Cadence Rule for Overlays, Pattern A: Magnified UI Breakout Card (Breaks Past Phone Bezels — Pixel-Exact Auto-Anchoring), Pattern B: Magnified Bottom Input / Action Pill Breakout, Pattern C: Vector Callout Arrows & Accents (Built-In Library or Online Iconify API ONLY)

### Community 62 - "Nested Object Schemas"
Cohesion: 0.40
Nodes (5): `BackgroundConfig`, Nested Object Schemas, `OverlayConfig` (Optional items inside `screenshot.overlays[]`), `ScreenshotConfig`, `TextConfig`

### Community 63 - "4. 2D Device Rendering Math & Locked Studio Grid Recipes"
Cohesion: 0.50
Nodes (4): 4. 2D Device Rendering Math & Locked Studio Grid Recipes, Alternative 2D Recipes (Use only when appropriate for the app), Built-In Position Presets (`applyPositionPreset`), Recommended Primary Grid: `studio-full` (Locked Full-Phone Framing)

## Knowledge Gaps
- **225 isolated node(s):** `@kilocode/plugin`, `@opencode-ai/plugin`, `state`, `languageFlags`, `googleFonts` (+220 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `setupEventListeners()` connect `setupEventListeners` to `app.js`, `removeProjectLanguage`, `language-utils.js`, `magical-titles.js`, `getScreenshotSettings`, `createNewScreenshot`, `elements-library.js`, `setupEventListeners`, `saveState`, `updateCanvas`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Why does `initElementsPicker()` connect `elements-library.js` to `app.js`, `setupEventListeners`, `updateCanvas`, `setupEventListeners`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Why does `handleTranslationFileSelect()` connect `language-utils.js` to `setupEventListeners`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `setupEventListeners()` (e.g. with `addOverlay()` and `closeLanguagesModal()`) actually correct?**
  _`setupEventListeners()` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Deep-merge dictionaries without mutating inputs; lists replace wholesale.`, `Return height / width aspect ratio of an SVG string from its viewBox or width/he`, `Exact mirror of app.js drawScreenshotToContext() -> (left, top, width, height).` to the rest of the system?**
  _239 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06553911205073996 - nodes in this community are weakly interconnected._
- **Should `build` be split into smaller, more focused modules?**
  _Cohesion score 0.06060606060606061 - nodes in this community are weakly interconnected._