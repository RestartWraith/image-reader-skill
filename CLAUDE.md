# OCR Skill Project

Converts images into structured text descriptions, giving pure text models (DeepSeek, Codex, Claude without vision) the ability to "see" images.

## Pipeline

```
Image → OCR (Tesseract/EasyOCR) + Visual Analysis (Claude Vision) → Structured Markdown
```

## Two-Layer Architecture

| Layer | Trigger | What It Does |
|-------|---------|--------------|
| **Auto-Hook** | Automatic — fires whenever Read tool opens an image | Runs OCR, injects extracted text into context |
| **Skill** | Manual — `/read-image <path>` | Full pipeline: OCR + visual description + structured output |

## Installation (Already Done)

- **Skill**: `~/.claude/skills/read-image/SKILL.md`
- **OCR Script**: `~/.claude/scripts/ocr_image.py`
- **Hook**: `~/.claude/settings.json` → `PostToolUse` on `Read` tool
- **Hook Script**: `~/.claude/scripts/hook_read_image.sh`

## Usage

### Automatic (OCR text extraction)
Just paste/drag an image into Claude Code. The hook fires automatically and extracts text.

### Manual (Full visual analysis)
```
/read-image screenshot.png
/read-image chart.png detail_level=exhaustive
/read-image document.jpg ocr_only=true
/read-image diagram.png output_file=analysis.md
```

## Setup (for new machines)

```bash
pip install -r requirements.txt
# Windows: install Tesseract from https://github.com/UB-Mannheim/tesseract/wiki
```
