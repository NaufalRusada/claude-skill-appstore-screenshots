#!/usr/bin/env python3
"""
Showcase Image Generator
Creates a preview image showing up to 3 final App Store screenshots
side-by-side on a white background with an optional GitHub link at the bottom.
"""

import argparse
import io
import os
import urllib.request
import zipfile
from PIL import Image, ImageDraw, ImageFont

# ── Font ─────────────────────────────────────────────────────────────
SF_PRO_PATH = "/Library/Fonts/SF-Pro-Display-Regular.otf"
FONT_CACHE_DIR = os.path.join(os.path.dirname(__file__), "assets", "fonts")
INTER_REGULAR_CACHE = os.path.join(FONT_CACHE_DIR, "Inter-Regular.ttf")
INTER_ZIP_URL = "https://github.com/rsms/inter/releases/download/v4.0/Inter-4.0.zip"
INTER_ZIP_ENTRY = "extras/ttf/Inter-Regular.ttf"


def get_font_path():
    """Return SF Pro path if installed, otherwise auto-download Inter Regular."""
    if os.path.exists(SF_PRO_PATH):
        return SF_PRO_PATH
    if os.path.exists(INTER_REGULAR_CACHE):
        return INTER_REGULAR_CACHE
    os.makedirs(FONT_CACHE_DIR, exist_ok=True)
    print("SF Pro Display Regular not found — downloading Inter Regular font...")
    try:
        data = urllib.request.urlopen(INTER_ZIP_URL).read()
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            with open(INTER_REGULAR_CACHE, "wb") as f:
                f.write(zf.read(INTER_ZIP_ENTRY))
        print(f"✓ Inter Regular saved to {INTER_REGULAR_CACHE}")
        return INTER_REGULAR_CACHE
    except Exception as e:
        raise RuntimeError(
            f"Could not download Inter Regular font: {e}\n"
            "Please install SF Pro Display manually:\n"
            "  https://developer.apple.com/fonts/"
        )


FONT_PATH = get_font_path()

# ── Layout ──────────────────────────────────────────────────────────
PADDING = 60
GAP = 40
BOTTOM_BAR_H = 100
FONT_SIZE_MAX = 48
FONT_SIZE_MIN = 16
TEXT_COLOUR = "#000000"
BG_COLOUR = (255, 255, 255)


def fit_text_font(text, max_w, size_max, size_min):
    """Return the largest font size where text fits within max_w."""
    dummy = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    for size in range(size_max, size_min - 1, -2):
        try:
            font = ImageFont.truetype(FONT_PATH, size)
        except OSError:
            font = ImageFont.load_default()
            return font
        bbox = dummy.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_w:
            return font
    return ImageFont.truetype(FONT_PATH, size_min)


def create_showcase(screenshots, output_path, github_url=None):
    # Load screenshots
    images = [Image.open(p).convert("RGBA") for p in screenshots]

    # Scale all to same height
    target_h = 800
    scaled = []
    for img in images:
        ratio = target_h / img.height
        scaled.append(img.resize((int(img.width * ratio), target_h), Image.LANCZOS))

    # Calculate canvas size
    total_w = sum(s.width for s in scaled) + GAP * (len(scaled) - 1) + PADDING * 2
    total_h = target_h + PADDING * 2 + (BOTTOM_BAR_H if github_url else 0)

    canvas = Image.new("RGB", (total_w, total_h), BG_COLOUR)

    # Place screenshots
    x = PADDING
    for s in scaled:
        canvas.paste(s, (x, PADDING), s if s.mode == "RGBA" else None)
        x += s.width + GAP

    # Add GitHub URL text
    if github_url:
        draw = ImageDraw.Draw(canvas)
        max_text_w = total_w - PADDING * 2
        font = fit_text_font(github_url, max_text_w, FONT_SIZE_MAX, FONT_SIZE_MIN)

        text_y = PADDING + target_h + (BOTTOM_BAR_H // 2)
        draw.text(
            (total_w // 2, text_y),
            github_url,
            fill=TEXT_COLOUR,
            font=font,
            anchor="mm",
        )

    canvas.save(output_path, "PNG")
    print(f"✓ {output_path} ({total_w}×{total_h})")


def main():
    p = argparse.ArgumentParser(description="Generate showcase image")
    p.add_argument(
        "--screenshots",
        nargs="+",
        required=True,
        help="Paths to final screenshot PNGs (up to 3)",
    )
    p.add_argument("--output", required=True, help="Output file path")
    p.add_argument("--github", default=None, help="GitHub URL to display at bottom")
    args = p.parse_args()

    create_showcase(args.screenshots, args.output, args.github)


if __name__ == "__main__":
    main()
