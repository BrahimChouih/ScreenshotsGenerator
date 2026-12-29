# Task: Analyze Screenshot Editor and Create a Reusable AI Agent Skill

I want you to deeply analyze this project and create a reusable AI agent skill that generates professional, fully editable App Store screenshot projects using this application's native project format.

I am executing this prompt inside the source code folder of Screenshot Editor.

You have access to its source code. Do not make assumptions about how it works. First understand its architecture, functionality, internal project structure, and native file format.

**The most important requirement: The skill must generate a native `.screenshotproject` file that I can open directly in Screenshot Editor, inspect, and modify. It must NOT export final PNG/JPG screenshots.**

## 1. Analyze Screenshot Editor

Before creating the skill, thoroughly inspect the project.

Understand:

- Overall architecture and technology stack.
- How the browser-based editor works.
- Available templates, layouts, components, and customization options.
- How raw application screenshots are imported and processed.
- How text, fonts, colors, backgrounds, images, and other design elements are handled.
- How screenshot dimensions and platform formats are configured.
- How screenshot projects are created, loaded, saved, and modified.
- How the editor represents individual screenshots, artboards, layers, elements, and their properties.

### Native Project File Format (Critical)

Investigate the actual `.screenshotproject` format.

Find out:

- Its internal structure and serialization format.
- How project data is represented.
- How individual screenshot designs are stored.
- How text and visual elements are represented.
- How raw image assets are stored or referenced.
- How fonts, templates, backgrounds, and other assets are handled.
- How project versions and compatibility are managed.
- How the application imports and opens an existing project.
- Whether assets are embedded or referenced externally.
- Whether there are existing project examples, fixtures, or test files.

Understand exactly what makes a valid project file that Screenshot Editor can open and edit.

Do not confuse exported image files with native editable project files.

## 2. Create a Reusable AI Agent Skill

After completing the analysis, create a reusable skill that teaches an AI agent how to generate professional App Store screenshot projects using this tool.

The skill will be executed from the root directory of different mobile application projects.

At runtime, I will provide:

- Raw application screenshots.
- Application source code OR project documentation (sometimes both).

The skill must inspect the current application project and extract the information needed to build its screenshot campaign.

The skill must never be tied to a particular application or brand.

## 3. Dynamic Application Understanding

The skill must analyze the target application and identify:

- Application purpose and value proposition.
- Target audience.
- Main user problems and how the application solves them.
- Most valuable features and user benefits.
- Brand identity and visual theme.
- Primary and secondary colors.
- Typography and design language.
- Relevant assets, illustrations, and icons.
- Existing UI patterns and visual identity.

Use the actual application source code and documentation as the source of truth.

Treat raw screenshots as visual references of the real application.

Do not invent features, functionality, or UI elements that do not exist.

Do not assume the application uses Flutter, SwiftUI, React Native, or any particular technology.

## 4. Screenshot Content Strategy (Very Important)

I have a specific approach to App Store screenshot headlines. The skill must follow it consistently.

### Headline Structure

Use one connected, short, benefit-focused marketing message.

The opening action word or command must be naturally connected to the rest of the headline.

It must NOT be a separate label, category, or title above another independent sentence.

Examples:

- TRACK / YOUR ALLOWANCE
- NEVER / MISS A DOSE
- CARE / FOR THOSE YOU LOVE
- TRACK / YOUR PROGRESS
- STAY / IN CONTROL

The slash represents a possible visual line break. The complete headline must read as one natural and coherent message.

For example:

WRONG:
REMIND
Never Miss a Dose

CORRECT:
NEVER
MISS A DOSE

### Writing Rules

- Start with a strong and relevant action word or command.
- Make the entire headline communicate one clear benefit or outcome.
- Keep headlines short, powerful, natural, and easy to understand.
- Focus on the user's problem, desired outcome, or benefit.
- Avoid separating the action word from an unrelated message.
- Avoid generic marketing language and exaggerated claims.
- Avoid long sentences, paragraphs, and unnecessary descriptions.
- Avoid simply listing application features.
- Avoid repetitive headlines across screenshots.
- Never force the same opening word across every screenshot.

The result should feel like professionally written App Store marketing copy, not AI-generated feature descriptions.

All headlines must be adapted to the actual application.

## 5. Screenshot Storytelling and Ordering

Do not simply place random application screens inside attractive templates.

Build a coherent screenshot sequence that communicates the application's value.

The skill should:

1. Identify the strongest selling points.
2. Prioritize the most valuable benefits.
3. Match each benefit with the most relevant raw application screenshot.
4. Create a logical progression between screenshots.
5. Make the first screenshot especially compelling.
6. Avoid repeating the same information or showing similar screens without a clear reason.

Every screenshot must have a purpose.

The sequence should help potential users understand why the application is useful and encourage them to download it.

Determine an appropriate number of screenshots based on the available material and supported platform formats.

Do not add unnecessary screenshots just to fill a sequence.

## 6. Design and Visual Direction

The design must be based on the actual application.

- Follow the application's existing brand identity.
- Extract colors and visual styling from source code whenever possible.
- Maintain visual consistency across the entire screenshot sequence.
- Use the real application UI as the visual focus.
- Make headlines prominent and easy to read.
- Maintain excellent spacing, hierarchy, alignment, and contrast.
- Use backgrounds, gradients, shapes, and decorative elements only when they improve the composition.
- Avoid clutter and excessive decoration.
- Avoid generic AI-generated App Store screenshot designs.
- Do not introduce a completely different visual identity.

Create a cohesive, professional marketing campaign for the actual product.

## 7. Generate the Native Screenshot Project (MOST IMPORTANT)

The final deliverable of this skill must be an actual native `.screenshotproject` file.

It must be compatible with the existing Screenshot Editor.

The skill must:

- Generate the project using the actual file format discovered during source code analysis.
- Include all designed screenshots/artboards in the project.
- Include the selected headlines and their formatting.
- Preserve editable text elements.
- Preserve editable layouts and visual elements wherever supported.
- Include the original application screenshots.
- Include the required backgrounds, colors, fonts, and other assets.
- Preserve the correct dimensions and positioning.
- Organize the screens in the intended sequence.
- Make the project ready for further editing inside Screenshot Editor.

### Single-File Requirement

My preferred output is ONE self-contained `.screenshotproject` file.

Investigate whether the native format supports embedded assets. Use the existing supported mechanism to keep the project portable and self-contained whenever possible.

Do not silently create a file that depends on temporary paths or assets that will disappear when the generation process ends.

If the actual project format requires external assets, document that limitation and follow the editor's real supported project structure rather than inventing an incompatible format.

### Important Restrictions

- Do NOT export PNG or JPG files as the final deliverable.
- Do NOT generate flattened screenshots instead of editable designs.
- Do NOT create a fake `.screenshotproject` extension around unrelated data.
- Do NOT invent a new project format.
- Do NOT bypass the editor's actual project structure.
- Do NOT unnecessarily modify Screenshot Editor's existing functionality.

The purpose is to create a project that I can open in Screenshot Editor and continue editing myself.

## 8. Validation

Do not consider the skill complete just because it generates a file with the correct extension.

Verify that:

1. The `.screenshotproject` file is structurally valid.
2. Screenshot Editor can actually open it.
3. All generated screenshot designs appear correctly.
4. All required image assets are available.
5. Text and design elements remain editable.
6. The screenshot order is correct.
7. There are no broken assets or missing dependencies.
8. The project can be saved again by the editor without errors.

Prefer an actual import/open test using the existing editor.

## 9. Expected Skill Workflow

When I invoke this skill from an application project directory, it should:

1. Analyze the target application's source code and/or documentation.
2. Understand the application's purpose, audience, features, and branding.
3. Inspect the supplied raw application screenshots.
4. Develop the screenshot content strategy.
5. Write headlines following my preferred connected action-word approach.
6. Plan screenshot ordering and visual direction.
7. Use the capabilities of Screenshot Editor to construct the designs.
8. Generate a valid native `.screenshotproject` file.
9. Validate that the generated project can be opened in Screenshot Editor.
10. Provide the location of the generated project file.

The skill must be reusable across completely different applications without requiring me to explain these preferences again.

## 10. Skill Structure and Documentation

Before creating the skill, inspect whether this project or the available AI agent environment already has an established skill structure or convention.

Follow the appropriate convention.

The skill must be:

- Self-contained and reusable.
- Clear and actionable.
- Specific to Screenshot Editor's real capabilities.
- Capable of analyzing different application projects.
- Structured into logical sections and workflows.
- Detailed enough for another AI agent to follow without this original conversation.

Include supporting reference documents when necessary, especially for:

- Native `.screenshotproject` structure.
- Project creation and serialization.
- Asset management.
- Editor import and validation workflow.
- Supported dimensions and design capabilities.
- Known limitations.

Keep the main skill instructions focused and easy to follow.

## 11. Important Constraints

- Do not hardcode any application-specific information.
- Do not hardcode brand colors, headlines, features, or marketing content.
- Do not assume a particular mobile development framework.
- Do not modify Screenshot Editor unnecessarily.
- Do not replace the existing editor with another solution.
- Do not generate fictional application UI.
- Do not compromise screenshot quality.
- Do not generate an actual screenshot campaign for Screenshot Editor itself.
- Do not stop at a written content plan or visual specification.
- The actual native editable project file is the required deliverable.

## Final Deliverables

I expect you to:

1. Create the complete reusable AI agent skill in the appropriate location and format.
2. Include necessary supporting reference files.
3. Document how the skill creates native `.screenshotproject` files.
4. Explain the actual project file structure and asset handling.
5. Document supported screenshot dimensions and any limitations discovered.
6. Provide exact instructions for invoking the skill from another application project folder.
7. Explain the required input files and the expected `.screenshotproject` output.

**First understand the existing editor and its native project format. Then create the skill around its real capabilities. The ultimate goal is to generate editable native screenshot projects that open directly in Screenshot Editor, not exported image files.**