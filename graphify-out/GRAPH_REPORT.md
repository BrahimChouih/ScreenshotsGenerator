# Graph Report - ScreenshotsGenerator  (2026-12-30)

## Corpus Check
- 35 files · ~81,042 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 3, .glb 2, .icns 1)

## Summary
- 656 nodes · 1148 edges · 63 communities (39 shown, 24 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 43 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `af62f81a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- with
- app.js
- build
- setupEventListeners
- package.json
- three-renderer.js
- language-utils.js
- speckit.analyze.md
- magical-titles.js
- updateCanvas
- SpecKit Analyze Command
- main.js
- speckit.specify.md
- Canvas Rendering Pipeline Architecture
- llm.js
- with
- elements-library.js
- getCurrentScreenshot
- Main App HTML Shell
- CLAUDE.md
- Docker Compose AppScreen Service
- App Store Screenshot Generator
- electron
- appscreen
- App Showcase Screenshot Image
- saveState
- Screenshot Editor Design Capabilities, Math & Studio Craft Guide
- GitHub Funding Configuration
- Build and Publish Docker Image Workflow
- Build Electron App Workflow
- Electron Preferences Window
- Application Favicon Asset
- speckit.plan.md
- Task Generation Rules
- getScreenshotSettings
- healthcheck
- speckit.checklist.md
- removeProjectLanguage
- speckit.clarify.md
- speckit.constitution.md
- speckit.implement.md
- speckit.taskstoissues.md
- scripts
- translateAllText
- author
- linux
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
- dmg
- saveState
- syncUIWithState
- win
- repository

## God Nodes (most connected - your core abstractions)
1. `updateCanvas()` - 48 edges
2. `setupEventListeners()` - 45 edges
3. `syncUIWithState()` - 35 edges
4. `saveState()` - 22 edges
5. `updateScreenshotList()` - 19 edges
6. `getTextSettings()` - 17 edges
7. `updateGradientStopsUI()` - 16 edges
8. `getCurrentScreenshot()` - 15 edges
9. `importProjectFromFile()` - 15 edges
10. `switchProject()` - 14 edges

## Surprising Connections (you probably didn't know these)
- `Built-In Position Presets (`applyPositionPreset`)` --references--> `applyPositionPreset()`  [INFERRED]
  .agents/skills/screenshot-project-generator/references/design-capabilities.md → app.js
- `Pattern C: Curved Attention Callout Arrow Overlay` --references--> `drawOverlays()`  [INFERRED]
  .agents/skills/screenshot-project-generator/references/design-capabilities.md → app.js
- `7. Known Screenshot Editor Quirks to Account For` --references--> `updateOverlaysList()`  [INFERRED]
  .agents/skills/screenshot-project-generator/references/design-capabilities.md → app.js
- `Calibrated Two-Tier Typography Scale (Studio Gold Standard)` --references--> `updateSingleFontPickerPreview()`  [INFERRED]
  .agents/skills/screenshot-project-generator/references/design-capabilities.md → app.js
- `Nested Object Schemas` --references--> `saveState()`  [INFERRED]
  .agents/skills/screenshot-project-generator/references/project-format.md → app.js

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **SpecKit Workflow Suite** — _opencode_command_speckit_specify_speckit_specify_command, _opencode_command_speckit_plan_speckit_plan_command, _opencode_command_speckit_tasks_speckit_tasks_command, _opencode_command_speckit_implement_speckit_implement_command [EXTRACTED 1.00]

## Communities (63 total, 24 thin omitted)

### Community 0 - "with"
Cohesion: 0.06
Nodes (35): runs-on, steps, strategy, GH_TOKEN, GITHUB_TOKEN, os, platform, jobs (+27 more)

### Community 1 - "app.js"
Cohesion: 0.07
Nodes (41): artboardStrip, canvas, canvasArea, canvasViewport, canvasWrapper, convertProject(), createNewScreenshot(), ctx (+33 more)

### Community 2 - "build"
Cohesion: 0.20
Nodes (10): build, appId, directories, files, mac, productName, output, category (+2 more)

### Community 3 - "setupEventListeners"
Cohesion: 0.11
Nodes (30): 2. Signature Two-Tier Heroic Typography Math, Calibrated Two-Tier Typography Scale (Studio Gold Standard), addHeadlineLanguage(), addSubheadlineLanguage(), applyPositionPreset(), applyTranslations(), closeLanguagesModal(), formatValue() (+22 more)

### Community 4 - "package.json"
Cohesion: 0.20
Nodes (10): description, devDependencies, electron@^28.0.0, electron-builder@^24.9.1, homepage, license, main, name (+2 more)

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

### Community 9 - "updateCanvas"
Cohesion: 0.14
Nodes (25): `BackgroundConfig`, Nested Object Schemas, `OverlayConfig` (Optional items inside `screenshot.overlays[]`), `ScreenshotConfig`, `TextConfig`, Step 1: Automated Structural & Geometric Validation, drawBackground(), drawBackgroundToContext() (+17 more)

### Community 11 - "main.js"
Cohesion: 0.24
Nodes (8): { app, BrowserWindow, Menu, shell, dialog, ipcMain }, createMenu(), createWindow(), fs, isDev, path, showAboutWindow(), showPreferencesWindow()

### Community 12 - "speckit.specify.md"
Cohesion: 0.25
Nodes (7): For AI Generation, General Guidelines, Outline, Quick Guidelines, Section Requirements, Success Criteria Guidelines, User Input

### Community 14 - "llm.js"
Cohesion: 0.33
Nodes (3): generateModelOptions(), getSelectedModel(), llmProviders

### Community 15 - "with"
Cohesion: 0.06
Nodes (33): permissions, runs-on, steps, env, IMAGE_NAME, REGISTRY, jobs, build-and-push (+25 more)

### Community 16 - "elements-library.js"
Cohesion: 0.15
Nodes (16): ELEMENT_CATEGORIES, ELEMENT_SWATCH_COLORS, _elementImageCache, ELEMENTS_LIBRARY, fetchOnlineElementSvg(), getCustomSvgImage(), getElementDefinition(), getElementImage() (+8 more)

### Community 17 - "getCurrentScreenshot"
Cohesion: 0.18
Nodes (18): addOverlay(), addShapeOverlay(), addSvgOverlay(), deleteOverlay(), exportCurrent(), exportProjectById(), getCurrentScreenshot(), initElementsPicker() (+10 more)

### Community 18 - "Main App HTML Shell"
Cohesion: 0.67
Nodes (3): About Info Icon SVG Asset, External CDN Scripts Integration, Main App HTML Shell

### Community 19 - "CLAUDE.md"
Cohesion: 0.25
Nodes (6): Agent Instructions, Architecture, Development, External Dependencies, Key Functions, Project Overview

### Community 21 - "App Store Screenshot Generator"
Cohesion: 0.08
Nodes (24): AI Translation, App Store Screenshot Generator, Apps Using This Project, Author, Backgrounds, Building locally, Credits, Device Mockups (+16 more)

### Community 22 - "electron"
Cohesion: 0.40
Nodes (3): { contextBridge, ipcRenderer }, { contextBridge, ipcRenderer }, electron

### Community 23 - "appscreen"
Cohesion: 0.12
Nodes (15): build, container_name, healthcheck, image, ports, restart, context, dockerfile (+7 more)

### Community 25 - "saveState"
Cohesion: 0.19
Nodes (21): Campaign Spec Input Format for `scripts/build_project.py`, Lifecycle Inside Screenshot Editor, Mandatory Top-Level Checks in `importProjectFromFile()`, Native `.screenshotproject` File Format Reference, Overview, Spec Helper Capabilities, `state.screenshots[]` Entry Schema, Supported Language Codes (+13 more)

### Community 26 - "Screenshot Editor Design Capabilities, Math & Studio Craft Guide"
Cohesion: 0.06
Nodes (30): 1. Supported Output Dimensions (`state.outputDevice`), 3. Background Capabilities & Brand Gradient Craft, 4. 2D Device Rendering Math & Locked Studio Grid Recipes, 5. UI Breakout Overlays & Curved Callout Arrows (Secret Sauce), 6. 3D Device Mode (`use3D: true`), Alternative 2D Recipes (Use only when appropriate for the app), Built-In Position Presets (`applyPositionPreset`), Gallery Cadence Rule for Overlays (+22 more)

### Community 32 - "speckit.plan.md"
Cohesion: 0.29
Nodes (6): Key rules, Outline, Phase 0: Outline & Research, Phase 1: Design & Contracts, Phases, User Input

### Community 33 - "Task Generation Rules"
Cohesion: 0.29
Nodes (6): Checklist Format (REQUIRED), Outline, Phase Structure, Task Generation Rules, Task Organization, User Input

### Community 34 - "getScreenshotSettings"
Cohesion: 0.11
Nodes (18): 10. Skill Structure and Documentation, 11. Important Constraints, 1. Analyze Screenshot Editor, 2. Create a Reusable AI Agent Skill, 3. Dynamic Application Understanding, 4. Screenshot Content Strategy (Very Important), 5. Screenshot Storytelling and Ordering, 6. Design and Visual Direction (+10 more)

### Community 35 - "healthcheck"
Cohesion: 0.15
Nodes (12): container_name, healthcheck, image, ports, restart, interval, retries, start_period (+4 more)

### Community 36 - "speckit.checklist.md"
Cohesion: 0.33
Nodes (5): Anti-Examples: What NOT To Do, Checklist Purpose: "Unit Tests for English", Example Checklist Types & Sample Items, Execution Steps, User Input

### Community 37 - "removeProjectLanguage"
Cohesion: 0.43
Nodes (8): addProjectLanguage(), openLanguagesModal(), removeProjectLanguage(), switchGlobalLanguage(), updateAddLanguageSelect(), updateLanguageButton(), updateLanguageMenu(), updateLanguagesList()

### Community 42 - "scripts"
Cohesion: 0.25
Nodes (8): scripts, build, build:linux, build:mac, build:win, dev, serve, start

### Community 43 - "translateAllText"
Cohesion: 0.38
Nodes (7): aiTranslateAll(), setTranslateStatus(), showTranslateConfirmDialog(), translateAllText(), translateWithAnthropic(), translateWithGoogle(), translateWithOpenAI()

### Community 44 - "author"
Cohesion: 0.50
Nodes (4): author, email, name, url

### Community 45 - "linux"
Cohesion: 0.50
Nodes (4): linux, category, icon, target

### Community 57 - "build_project.py"
Cohesion: 0.09
Nodes (27): build_overlays(), build_project(), crop_ui_breakout(), deep_merge(), encode_image_bytes(), encode_image_file(), fetch_iconify_svg(), _hex_to_rgba() (+19 more)

### Community 58 - "dmg"
Cohesion: 0.67
Nodes (3): dmg, contents, title

### Community 59 - "saveState"
Cohesion: 0.31
Nodes (10): applyCanvasZoomLayout(), fitAllArtboards(), getArtboardGap(), getPreviewScale(), scrollArtboardIntoView(), setCanvasZoom(), setupZoomControls(), stepCanvasZoom() (+2 more)

### Community 60 - "syncUIWithState"
Cohesion: 0.27
Nodes (16): 7. Known Screenshot Editor Quirks to Account For, applyStyleToAll(), cancelTransfer(), duplicateScreenshot(), invalidateArtboards(), loadState(), checkAllLoaded(), migrate3DPosition() (+8 more)

### Community 61 - "win"
Cohesion: 0.67
Nodes (3): win, icon, target

### Community 62 - "repository"
Cohesion: 0.67
Nodes (3): repository, type, url

## Knowledge Gaps
- **23 isolated node(s):** `GitHub Funding Configuration`, `Build and Publish Docker Image Workflow`, `Build Electron App Workflow`, `SpecKit Analyze Command`, `SpecKit Checklist Command` (+18 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 307 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `setupEventListeners()` connect `setupEventListeners` to `app.js`, `language-utils.js`, `magical-titles.js`, `updateCanvas`, `getCurrentScreenshot`, `saveState`, `removeProjectLanguage`, `translateAllText`, `saveState`, `syncUIWithState`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `updateCanvas()` (e.g. with `Lifecycle Inside Screenshot Editor` and `Step 1: Automated Structural & Geometric Validation`) actually correct?**
  _`updateCanvas()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `GitHub Funding Configuration`, `Build and Publish Docker Image Workflow`, `Build Electron App Workflow` to the rest of the system?**
  _23 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.06190476190476191 - nodes in this community are weakly interconnected._
- **Why does `importProjectFromFile()` connect `saveState` to `app.js`, `setupEventListeners`, `updateCanvas`, `getCurrentScreenshot`, `removeProjectLanguage`, `syncUIWithState`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `setupEventListeners()` (e.g. with `addOverlay()` and `closeLanguagesModal()`) actually correct?**
  _`setupEventListeners()` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06871035940803383 - nodes in this community are weakly interconnected._