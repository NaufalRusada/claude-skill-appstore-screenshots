#!/usr/bin/env python3
"""
App Store Screenshot Composer
Composites headline text, device frame template, and app screenshot
into a pixel-perfect App Store Connect image.

Supports:
  --device iphone  →  1290×2796  (iPhone 6.7", default)
  --device ipad    →  2048×2732  (iPad 12.9")

The device frame is positioned dynamically based on text height,
matching the proportions seen in professional App Store screenshots.
"""

import argparse
import io
import os
import urllib.request
import zipfile
from PIL import Image, ImageDraw, ImageFont

# ── Font ─────────────────────────────────────────────────────────────
SF_PRO_PATH = "/Library/Fonts/SF-Pro-Display-Black.otf"
FONT_CACHE_DIR = os.path.join(os.path.dirname(__file__), "assets", "fonts")
INTER_BLACK_CACHE = os.path.join(FONT_CACHE_DIR, "Inter-Black.ttf")
INTER_ZIP_URL = "https://github.com/rsms/inter/releases/download/v4.0/Inter-4.0.zip"
INTER_ZIP_ENTRY = "extras/ttf/Inter-Black.ttf"


def get_font_path():
    """Return SF Pro path if installed, otherwise auto-download Inter Black."""
    if os.path.exists(SF_PRO_PATH):
        return SF_PRO_PATH
    if os.path.exists(INTER_BLACK_CACHE):
        return INTER_BLACK_CACHE
    os.makedirs(FONT_CACHE_DIR, exist_ok=True)
    print("SF Pro Display Black not found — downloading Inter Black font...")
    try:
        data = urllib.request.urlopen(INTER_ZIP_URL).read()
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            with open(INTER_BLACK_CACHE, "wb") as f:
                f.write(zf.read(INTER_ZIP_ENTRY))
        print(f"✓ Inter Black saved to {INTER_BLACK_CACHE}")
        return INTER_BLACK_CACHE
    except Exception as e:
        raise RuntimeError(
            f"Could not download Inter Black font: {e}\n"
            "Please install SF Pro Display Black manually:\n"
            "  https://developer.apple.com/fonts/"
        )


FONT_PATH = get_font_path()

# ── Device configs ───────────────────────────────────────────────────
DEVICE_CONFIGS = {
    "iphone": {
        "canvas_w": 1320,
        "canvas_h": 2868,
        "device_w": 1056,
        "bezel": 15,
        "screen_corner_r": 62,
        "device_y": 740,
        "text_top": 200,
        "verb_size_max": 256,
        "verb_size_min": 150,
        "desc_size": 124,
        "verb_desc_gap": 20,
        "desc_line_gap": 24,
        "frame_file": "device_frame.png",
    },
    "ipad": {
        "canvas_w": 2048,
        "canvas_h": 2732,
        "device_w": 1740,
        "bezel": 22,
        "screen_corner_r": 40,
        "device_y": 900,
        "text_top": 260,
        "verb_size_max": 380,
        "verb_size_min": 220,
        "desc_size": 190,
        "verb_desc_gap": 30,
        "desc_line_gap": 36,
        "frame_file": "device_frame_ipad.png",
    },
}

FONT_PATH = "/Library/Fonts/SF-Pro-Display-Black.otf"


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def word_wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        if draw.textlength(test, font=font) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_font(text, max_w, size_max, size_min):
    """Return the largest font size where text fits within max_w."""
    dummy = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    for size in range(size_max, size_min - 1, -4):
        font = ImageFont.truetype(FONT_PATH, size)
        bbox = dummy.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_w:
            return font
    return ImageFont.truetype(FONT_PATH, size_min)


def draw_centered(draw, canvas_w, desc_line_gap, y, text, font, max_w=None):
    lines = word_wrap(draw, text, font, max_w) if max_w else [text]
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        h = bbox[3] - bbox[1]
        # Use anchor="mt" (middle-top) for pixel-perfect horizontal centering
        # Adjust y by bbox[1] offset so text top aligns with intended position
        draw.text((canvas_w // 2, y - bbox[1]), line, fill="white", font=font, anchor="mt")
        y += h + desc_line_gap
    return y


def compose(bg_hex, verb, desc, screenshot_path, output_path, device="iphone"):
    cfg = DEVICE_CONFIGS[device]
    canvas_w = cfg["canvas_w"]
    canvas_h = cfg["canvas_h"]
    device_w = cfg["device_w"]
    bezel = cfg["bezel"]
    screen_corner_r = cfg["screen_corner_r"]
    device_y = cfg["device_y"]
    text_top = cfg["text_top"]
    verb_size_max = cfg["verb_size_max"]
    verb_size_min = cfg["verb_size_min"]
    desc_size = cfg["desc_size"]
    verb_desc_gap = cfg["verb_desc_gap"]
    desc_line_gap = cfg["desc_line_gap"]
    frame_path = os.path.join(os.path.dirname(__file__), "assets", cfg["frame_file"])

    screen_w = device_w - 2 * bezel
    max_text_w = int(canvas_w * 0.92)

    bg = hex_to_rgb(bg_hex)

    # ── 1. Canvas ───────────────────────────────────────────────────
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (*bg, 255))
    draw = ImageDraw.Draw(canvas)

    # ── 2. Fonts ────────────────────────────────────────────────────
    verb_font = fit_font(verb.upper(), max_text_w, verb_size_max, verb_size_min)
    desc_font = ImageFont.truetype(FONT_PATH, desc_size)

    # ── 3. Draw text ────────────────────────────────────────────────
    y = text_top
    y = draw_centered(draw, canvas_w, desc_line_gap, y, verb.upper(), verb_font)
    y += verb_desc_gap
    draw_centered(draw, canvas_w, desc_line_gap, y, desc.upper(), desc_font, max_w=max_text_w)

    device_x = (canvas_w - device_w) // 2
    screen_x = device_x + bezel
    screen_y = device_y + bezel

    # ── 4. Screenshot into screen area ──────────────────────────────
    shot = Image.open(screenshot_path).convert("RGBA")

    # Scale to fill screen width
    scale = screen_w / shot.width
    sc_w = screen_w
    sc_h = int(shot.height * scale)
    shot = shot.resize((sc_w, sc_h), Image.LANCZOS)

    # Screen extends to bottom of canvas + overflow
    screen_h = canvas_h - screen_y + 500

    # Screen mask (rounded rect)
    scr_mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(scr_mask).rounded_rectangle(
        [screen_x, screen_y, screen_x + screen_w, screen_y + screen_h],
        radius=screen_corner_r,
        fill=255,
    )

    # Black screen bg + screenshot on top
    scr_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(scr_layer).rounded_rectangle(
        [screen_x, screen_y, screen_x + screen_w, screen_y + screen_h],
        radius=screen_corner_r,
        fill=(0, 0, 0, 255),
    )
    scr_layer.paste(shot, (screen_x, screen_y))
    scr_layer.putalpha(scr_mask)

    canvas = Image.alpha_composite(canvas, scr_layer)

    # ── 5. Device frame template ───────────────────────────────────
    frame_template = Image.open(frame_path).convert("RGBA")

    # Place frame template onto canvas-sized layer at calculated position
    frame_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    frame_layer.paste(frame_template, (device_x, device_y))
    canvas = Image.alpha_composite(canvas, frame_layer)

    # ── 6. Save ────────────────────────────────────────────────────
    canvas.convert("RGB").save(output_path, "PNG")
    print(f"✓ {output_path} ({canvas_w}×{canvas_h})")


def main():
    p = argparse.ArgumentParser(description="Compose App Store screenshot")
    p.add_argument("--bg", required=True, help="Background hex colour (#E31837)")
    p.add_argument("--verb", required=True, help="Action verb (TRACK)")
    p.add_argument("--desc", required=True, help="Benefit descriptor (TRADING CARD PRICES)")
    p.add_argument("--screenshot", required=True, help="Simulator screenshot path")
    p.add_argument("--output", required=True, help="Output file path")
    p.add_argument("--device", default="iphone", choices=["iphone", "ipad"],
                   help="Device type: iphone 6.9\" (default) or ipad")
    args = p.parse_args()

    compose(args.bg, args.verb, args.desc, args.screenshot, args.output, args.device)


if __name__ == "__main__":
    main()
