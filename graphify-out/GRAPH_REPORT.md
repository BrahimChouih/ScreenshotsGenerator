# Graph Report - ScreenshotsGenerator  (2026-12-27)

## Corpus Check
- 31 files · ~463,131 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 532 nodes · 892 edges · 66 communities (34 shown, 32 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 12 edges (avg confidence: 0.67)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c80aecc7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- app.js
- updateCanvas
- build
- setupEventListeners
- package.json
- three-renderer.js
- language-utils.js
- speckit.analyze.md
- magical-titles.js
- renderScreenshotToCanvas
- SpecKit Analyze Command
- main.js
- speckit.specify.md
- Canvas Rendering Pipeline Architecture
- llm.js
- dependencies
- translateAllText
- Graphify Query Rule
- Main App HTML Shell
- CLAUDE.md
- Docker Compose AppScreen Service
- App Store Screenshot Generator
- preload.js
- preload-preferences.js
- App Showcase Screenshot Image
- createNewScreenshot
- getText
- GitHub Funding Configuration
- Build and Publish Docker Image Workflow
- Build Electron App Workflow
- Electron Preferences Window
- Application Favicon Asset
- speckit.plan.md
- Task Generation Rules
- getScreenshotSettings
- renderFontList
- speckit.checklist.md
- exportAll
- speckit.clarify.md
- speckit.constitution.md
- speckit.implement.md
- speckit.taskstoissues.md
- graphify.md
- graphify.md
- Graphify Codebase Rule
- Graphify Workflow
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
- validate_project.py
- build_project
- saveState
- Screenshot Editor Design Capabilities, Math & Studio Craft Guide
- Validation & Editor Import Verification Workflow
- SKILL.md
- 5. UI Breakout Overlays & Curved Callout Arrows (Secret Sauce)
- Nested Object Schemas
- 4. 2D Device Rendering Math & Locked Studio Grid Recipes

## God Nodes (most connected - your core abstractions)
1. `setupEventListeners()` - 43 edges
2. `updateCanvas()` - 40 edges
3. `syncUIWithState()` - 27 edges
4. `saveState()` - 18 edges
5. `getTextSettings()` - 17 edges
6. `updateScreenshotList()` - 17 edges
7. `getCurrentScreenshot()` - 13 edges
8. `switchProject()` - 13 edges
9. `updateGradientStopsUI()` - 13 edges
10. `Task: Analyze Screenshot Editor and Create a Reusable AI Agent Skill` - 13 edges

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

## Communities (66 total, 32 thin omitted)

### Community 0 - "app.js"
Cohesion: 0.05
Nodes (46): aiTranslateAll(), cancelTransfer(), canvas, canvasFarLeft, canvasFarRight, canvasLeft, canvasRight, canvasWrapper (+38 more)

### Community 1 - "updateCanvas"
Cohesion: 0.32
Nodes (18): applyStyleToAll(), applyTranslations(), drawBackground(), drawNoise(), duplicateScreenshot(), getBackground(), getCanvasDimensions(), init() (+10 more)

### Community 2 - "build"
Cohesion: 0.06
Nodes (33): build, appId, directories, dmg, files, linux, mac, productName (+25 more)

### Community 3 - "setupEventListeners"
Cohesion: 0.13
Nodes (22): addHeadlineLanguage(), addSubheadlineLanguage(), fetchAllGoogleFonts(), getText(), getTextSettings(), initFontPicker(), initSingleFontPicker(), loadGoogleFont() (+14 more)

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

### Community 9 - "renderScreenshotToCanvas"
Cohesion: 0.21
Nodes (15): drawBackgroundToContext(), drawDeviceFrame(), drawDeviceFrameToContext(), drawNoiseToContext(), drawOverlays(), drawOverlaysToContext(), drawScreenshot(), drawScreenshotToContext() (+7 more)

### Community 11 - "main.js"
Cohesion: 0.31
Nodes (8): { app, BrowserWindow, Menu, shell, dialog, ipcMain }, createMenu(), createWindow(), fs, isDev, path, showAboutWindow(), showPreferencesWindow()

### Community 12 - "speckit.specify.md"
Cohesion: 0.25
Nodes (7): For AI Generation, General Guidelines, Outline, Quick Guidelines, Section Requirements, Success Criteria Guidelines, User Input

### Community 14 - "llm.js"
Cohesion: 0.33
Nodes (3): generateModelOptions(), getSelectedModel(), llmProviders

### Community 15 - "dependencies"
Cohesion: 0.33
Nodes (5): @kilocode/plugin, @opencode-ai/plugin, dependencies, @kilocode/plugin, @opencode-ai/plugin

### Community 16 - "translateAllText"
Cohesion: 0.28
Nodes (13): createProject(), deleteProject(), duplicateProject(), exportCurrent(), exportProjectAsFile(), exportProjectById(), loadProjectsMeta(), renameProject() (+5 more)

### Community 18 - "Main App HTML Shell"
Cohesion: 0.67
Nodes (3): About Info Icon SVG Asset, External CDN Scripts Integration, Main App HTML Shell

### Community 19 - "CLAUDE.md"
Cohesion: 0.25
Nodes (6): Agent Instructions, Architecture, Development, External Dependencies, Key Functions, Project Overview

### Community 21 - "App Store Screenshot Generator"
Cohesion: 0.08
Nodes (24): AI Translation, App Store Screenshot Generator, Apps Using This Project, Author, Backgrounds, Building locally, Credits, Device Mockups (+16 more)

### Community 25 - "createNewScreenshot"
Cohesion: 0.22
Nodes (9): Campaign Spec Input Format for `scripts/build_project.py`, Lifecycle Inside Screenshot Editor, Mandatory Top-Level Checks in `importProjectFromFile()`, Native `.screenshotproject` File Format Reference, Overview, Spec Helper Capabilities, `state.screenshots[]` Entry Schema, Supported Language Codes (+1 more)

### Community 26 - "getText"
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

### Community 35 - "renderFontList"
Cohesion: 0.18
Nodes (18): addOverlay(), applyPositionPreset(), closeLanguagesModal(), deleteOverlay(), formatValue(), getCurrentScreenshot(), openSettingsModal(), resetPosition() (+10 more)

### Community 36 - "speckit.checklist.md"
Cohesion: 0.33
Nodes (5): Anti-Examples: What NOT To Do, Checklist Purpose: "Unit Tests for English", Example Checklist Types & Sample Items, Execution Steps, User Input

### Community 37 - "exportAll"
Cohesion: 0.60
Nodes (5): exportAll(), exportAllForLanguage(), exportAllLanguages(), hideExportProgress(), showExportProgress()

### Community 57 - "validate_project.py"
Cohesion: 0.23
Nodes (20): main(), Path, render_grid_overlay(), sample_palette(), _check_2d_layout_overlap(), _check_font(), _check_hex(), _check_range() (+12 more)

### Community 58 - "build_project"
Cohesion: 0.29
Nodes (17): build_overlays(), build_project(), crop_ui_breakout(), deep_merge(), encode_image_bytes(), encode_image_file(), _hex_to_rgba(), main() (+9 more)

### Community 59 - "saveState"
Cohesion: 0.38
Nodes (10): addProjectLanguage(), importProjectFromFile(), openLanguagesModal(), removeProjectLanguage(), saveState(), switchGlobalLanguage(), updateAddLanguageSelect(), updateLanguageButton() (+2 more)

### Community 60 - "Screenshot Editor Design Capabilities, Math & Studio Craft Guide"
Cohesion: 0.29
Nodes (7): 1. Supported Output Dimensions (`state.outputDevice`), 2. Signature Two-Tier Heroic Typography Math, 3. Background Capabilities & Brand Gradient Craft, 6. 3D Device Mode (`use3D: true`), 7. Known Screenshot Editor Quirks to Account For, Calibrated Two-Tier Typography Scale (Studio Gold Standard), Screenshot Editor Design Capabilities, Math & Studio Craft Guide

### Community 61 - "Validation & Editor Import Verification Workflow"
Cohesion: 0.29
Nodes (6): 8-Point Acceptance Checklist, Option A: Automated Headless Verification (Recommended when Playwright/Chromium is available), Option B: Manual Verification in Screenshot Editor (Fallback when no headless browser is installed), Step 1: Automated Structural & Geometric Validation, Step 2: Live Screenshot Editor Import & Round-Trip Verification, Validation & Editor Import Verification Workflow

### Community 63 - "5. UI Breakout Overlays & Curved Callout Arrows (Secret Sauce)"
Cohesion: 0.40
Nodes (5): 5. UI Breakout Overlays & Curved Callout Arrows (Secret Sauce), Gallery Cadence Rule for Overlays, Pattern A: Magnified UI Breakout Card (Breaks Past Phone Bezels), Pattern B: Magnified Bottom Input / Action Pill Breakout, Pattern C: Curved Attention Callout Arrow Overlay

### Community 64 - "Nested Object Schemas"
Cohesion: 0.40
Nodes (5): `BackgroundConfig`, Nested Object Schemas, `OverlayConfig` (Optional items inside `screenshot.overlays[]`), `ScreenshotConfig`, `TextConfig`

### Community 65 - "4. 2D Device Rendering Math & Locked Studio Grid Recipes"
Cohesion: 0.50
Nodes (4): 4. 2D Device Rendering Math & Locked Studio Grid Recipes, Alternative 2D Recipes (Use only when appropriate for the app), Built-In Position Presets (`applyPositionPreset`), Recommended Primary Grid: `studio-full` (Locked Full-Phone Framing)

## Knowledge Gaps
- **233 isolated node(s):** `@kilocode/plugin`, `@opencode-ai/plugin`, `state`, `languageFlags`, `googleFonts` (+228 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `setupEventListeners()` connect `renderFontList` to `app.js`, `updateCanvas`, `setupEventListeners`, `exportAll`, `language-utils.js`, `magical-titles.js`, `renderScreenshotToCanvas`, `translateAllText`, `saveState`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Why does `handleTranslationFileSelect()` connect `language-utils.js` to `renderFontList`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Why does `closeScreenshotTranslationsModal()` connect `language-utils.js` to `renderFontList`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `setupEventListeners()` (e.g. with `addOverlay()` and `closeLanguagesModal()`) actually correct?**
  _`setupEventListeners()` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Deep-merge dictionaries without mutating inputs; lists replace wholesale.`, `Read an image file, validate its bytes, and return data URL + dimensions.`, `Crop a UI widget/card directly from a raw app screenshot using normalized     co` to the rest of the system?**
  _240 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.052244897959183675 - nodes in this community are weakly interconnected._
- **Should `build` be split into smaller, more focused modules?**
  _Cohesion score 0.06060606060606061 - nodes in this community are weakly interconnected._