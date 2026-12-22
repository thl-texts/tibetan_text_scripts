#!/usr/bin/env python
"""OCR a single scanned Kama page with Tesseract (Tibetan model) and print the text.

Looks for the scan at <scans>/kama-vol-NNN/out_NNNN.tif, e.g.:

    python ocr_page.py -v 92 -p 141              # -> resources/ocr/kama-vol-092-p0141.txt
    python ocr_page.py -v 92 -p 141 -o page.txt  # custom output file
    python ocr_page.py -v 92 -p 141 --stdout     # print instead of saving

Requires the `tesseract` command (brew install tesseract) with the `bod` language data.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

SCANS_DIR = Path("/Users/thangrove/Documents/thl/catalogs/Kama/scans")
OUT_DIR = Path(__file__).resolve().parent / "resources" / "ocr"


def scan_path(vol, page, scans_dir=SCANS_DIR):
    return Path(scans_dir) / f"kama-vol-{vol:03d}" / f"out_{page:04d}.tif"


def ocr_page(img, lang="bod", psm=6):
    """Run tesseract on img and return the recognized text."""
    result = subprocess.run(
        ["tesseract", str(img), "stdout", "-l", lang, "--psm", str(psm)],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        sys.exit(f"tesseract failed:\n{result.stderr}")
    return result.stdout


def main():
    ap = argparse.ArgumentParser(description="OCR one Kama scan page (Tibetan).")
    ap.add_argument("-v", "--volume", type=int, required=True, help="volume number, e.g. 92")
    ap.add_argument("-p", "--page", type=int, required=True, help="scan page (image) number, e.g. 141")
    ap.add_argument("-d", "--scans-dir", default=str(SCANS_DIR), help="root folder of kama-vol-NNN scan folders")
    ap.add_argument("-o", "--output", help="output file (default: resources/ocr/kama-vol-NNN-pNNNN.txt)")
    ap.add_argument("--stdout", action="store_true", help="print the text instead of saving a file")
    ap.add_argument("-l", "--lang", default="bod", help="tesseract language (default: bod)")
    ap.add_argument("--psm", type=int, default=6, help="tesseract page segmentation mode (default: 6)")
    args = ap.parse_args()

    if not shutil.which("tesseract"):
        sys.exit("tesseract not found. Install it with: brew install tesseract")

    img = scan_path(args.volume, args.page, args.scans_dir)
    if not img.is_file():
        sys.exit(f"Scan not found: {img}")

    text = ocr_page(img, args.lang, args.psm)
    if args.stdout:
        print(text, end="")
        return
    out = Path(args.output) if args.output else OUT_DIR / f"kama-vol-{args.volume:03d}-p{args.page:04d}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
