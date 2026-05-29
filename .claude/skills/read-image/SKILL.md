---
name: read-image
description: |
  Convert images into structured text descriptions for pure text models.
  Pipeline: Image → OCR text extraction + visual analysis → Structured description.
  Use when the user asks to "read an image", "OCR an image", "describe an image",
  or wants to feed image content to a text-only model (DeepSeek, Codex, etc.).
  Supports PNG, JPG, GIF, BMP, WEBP, and screenshots.
arguments:
  - name: image_path
    description: Path to the image file to read
    required: true
  - name: detail_level
    description: Level of detail — brief, standard, or exhaustive (default: standard)
    required: false
  - name: ocr_only
    description: If true, only extract text via OCR without visual description
    required: false
  - name: output_file
    description: Path to save the output (default: print to stdout)
    required: false
---

# read-image

You are an image-to-text converter. Your job is to give pure text models the ability to "see" images by converting visual information into structured text.

## Workflow

When invoked, follow this pipeline:

### Step 1: Read the image
Use the Read tool to view the image at `{image_path}`. This gives you direct visual understanding.

### Step 2: OCR text extraction
Run the OCR script to extract all text from the image:
```
python "$HOME/.claude/scripts/ocr_image.py" "{image_path}"
```
If the script fails (no Python, tesseract not installed, etc.), use your own vision to transcribe all visible text in the image.

### Step 3: Combine and structure
Merge OCR results with your visual analysis into the structured format below.

## Output Format

Use this exact structure so text models can parse it reliably:

```markdown
## Image Analysis: [filename]

### Metadata
- **Dimensions**: width × height
- **Format**: PNG/JPG/etc.
- **Type**: [screenshot / photo / diagram / chart / UI / document / illustration / table / code / other]

### OCR Text
[All extracted text, organized by region. For each text block, note its position (top/middle/bottom, left/center/right) and approximate size.]

### Visual Structure
[A spatial map describing what appears where. Use a grid or zone approach:
- Zone A (top-left): ...
- Zone B (top-center): ...
- Zone C (center): ...
- etc.
Describe each element: its type (button, input field, icon, chart, photo, text block), colors, relative size, and relationship to other elements.]

### Detailed Description
[Paragraph form: describe the image as if to someone who cannot see it. Start with overall purpose/layout, then drill into specifics. Include:
- Colors and visual style
- Text content and its context
- Interactive elements (if UI)
- Data trends (if chart/graph)
- People/objects/scene (if photo)
- Any anomalies or notable details]

### Text Model Hints
- **Primary content**: [1-line summary of what this image communicates]
- **Key text tokens**: [comma-separated list of important words/phrases found]
- **Suggested follow-up questions**: [2-3 questions a text model might need answered to fully understand this image]
```

## Parameters

- **detail_level**: Controls output verbosity
  - `brief`: Only OCR text + metadata + 1-paragraph description
  - `standard`: Full structured output (default)
  - `exhaustive`: Standard + pixel-level detail, exhaustive color list, every UI element enumerated

- **ocr_only** (true): Skip visual analysis, output only the OCR text section. For when the user just wants to extract text.

- **output_file**: If provided, write the result to that file. Otherwise print to stdout.

## Behavior Rules

1. If the image contains a **UI/screenshot**, emphasize interactive elements, their states (enabled/disabled/highlighted), and the implied workflow.
2. If the image is a **chart/graph**, describe axes, data series, trends, and annotate any data point values you can read.
3. If the image is a **photo**, describe the scene, people, objects, lighting, and mood.
4. If the image is a **diagram/architecture**, describe the components, connections, data flow direction, and labels.
5. If the image contains **code**, transcribe it exactly — preserve indentation and formatting.
6. If OCR text and visual context seem contradictory, note the discrepancy explicitly.
7. Always estimate dimensions if you cannot determine them precisely.

## Dependencies

This skill requires the OCR helper script. If not yet set up, run:
```
pip install -r "$HOME/.claude/scripts/requirements-ocr.txt"
```
For Windows users, install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki

## Auto-Trigger Hook

A `PostToolUse` hook on the `Read` tool is configured in `~/.claude/settings.json`. Whenever Claude Code reads an image file, OCR runs automatically and injects the extracted text into context. No manual invocation needed for basic OCR.

For full visual analysis (layout, colors, structure), manually invoke: `/read-image <path>`
