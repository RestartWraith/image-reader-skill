"""
OCR helper for read-image skill.
Extracts text from images using Tesseract OCR.
Falls back to EasyOCR if tesseract is not available.
"""
import argparse
import os
import sys
from pathlib import Path


def ocr_with_pytesseract(image_path: str) -> str:
    """Extract text using pytesseract with layout analysis."""
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        return ""

    try:
        img = Image.open(image_path)
    except Exception as e:
        return f"[ERROR: Cannot open image — {e}]"

    results = []

    # Full page OCR
    try:
        full_text = pytesseract.image_to_string(img, lang="chi_sim+eng")
        if full_text.strip():
            results.append("### Full Text (Chinese + English)\n```\n" + full_text.strip() + "\n```")
    except Exception:
        # Fall back to English only
        try:
            full_text = pytesseract.image_to_string(img, lang="eng")
            if full_text.strip():
                results.append("### Full Text\n```\n" + full_text.strip() + "\n```")
        except Exception:
            pass

    # Bounding box data for spatial layout
    try:
        data = pytesseract.image_to_data(img, lang="chi_sim+eng", output_type=pytesseract.Output.DICT)
    except Exception:
        try:
            data = pytesseract.image_to_data(img, lang="eng", output_type=pytesseract.Output.DICT)
        except Exception:
            data = None

    if data:
        blocks = {}
        for i in range(len(data["text"])):
            text = data["text"][i].strip()
            if not text:
                continue
            block_num = data["block_num"][i]
            if block_num not in blocks:
                blocks[block_num] = []
            blocks[block_num].append({
                "text": text,
                "x": data["left"][i],
                "y": data["top"][i],
                "w": data["width"][i],
                "h": data["height"][i],
                "conf": data["conf"][i],
            })

        if blocks:
            w, h = img.size
            results.append(f"### Text Blocks (image: {w}x{h})")
            for block_id, items in blocks.items():
                # Determine zone
                avg_x = sum(it["x"] + it["w"] / 2 for it in items) / len(items)
                avg_y = sum(it["y"] + it["h"] / 2 for it in items) / len(items)
                h_zone = "left" if avg_x < w * 0.33 else ("center" if avg_x < w * 0.66 else "right")
                v_zone = "top" if avg_y < h * 0.33 else ("middle" if avg_y < h * 0.66 else "bottom")
                zone = f"{v_zone}-{h_zone}"

                block_text = " ".join(it["text"] for it in items)
                avg_conf = sum(it["conf"] for it in items) / len(items)
                results.append(
                    f"- **Block {block_id}** [{zone}] (confidence: {avg_conf:.0f}%): {block_text}"
                )

    if not results:
        return "[No text detected by Tesseract OCR]"

    return "\n\n".join(results)


def ocr_with_easyocr(image_path: str) -> str:
    """Fallback: use EasyOCR if available."""
    try:
        import easyocr
    except ImportError:
        return ""

    try:
        reader = easyocr.Reader(["ch_sim", "en"], gpu=False)
        results = reader.readtext(image_path)
    except Exception as e:
        return f"[EasyOCR error: {e}]"

    if not results:
        return "[No text detected by EasyOCR]"

    lines = ["### EasyOCR Results"]
    for bbox, text, confidence in results:
        x_coords = [p[0] for p in bbox]
        y_coords = [p[1] for p in bbox]
        zone = "top" if min(y_coords) < 100 else ("bottom" if max(y_coords) > 500 else "middle")
        lines.append(f"- [{zone}] ({confidence:.2f}): {text}")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="OCR text extraction for read-image skill")
    parser.add_argument("image_path", help="Path to the image file")
    parser.add_argument("--lang", default="chi_sim+eng", help="Languages for Tesseract")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    image_path = args.image_path

    if not os.path.exists(image_path):
        print(f"[ERROR: File not found: {image_path}]")
        sys.exit(1)

    # Check file is an image
    ext = Path(image_path).suffix.lower()
    supported = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".tiff", ".tif"}
    if ext not in supported:
        print(f"[WARNING: Unrecognized extension '{ext}', attempting anyway...]")

    print(f"## OCR Results for: {os.path.basename(image_path)}\n")

    # Try tesseract first
    result = ocr_with_pytesseract(image_path)
    if result and not result.startswith("[No text"):
        print(result)
        print("\n*(OCR engine: Tesseract)*")
        return

    # Fallback to EasyOCR
    result = ocr_with_easyocr(image_path)
    if result and not result.startswith("[No text"):
        print(result)
        print("\n*(OCR engine: EasyOCR)*")
        return

    # Nothing worked
    print("[No OCR text could be extracted. The image may not contain text, or OCR engines are not installed.]")
    print("\nInstallation instructions:")
    print("  Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
    print("  pip install pytesseract pillow")
    print("  Or: pip install easyocr")


if __name__ == "__main__":
    main()
