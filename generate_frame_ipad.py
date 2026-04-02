#!/usr/bin/env python3
"""
Generate iPad 12.9" device frame template PNG.
Output: assets/device_frame_ipad.png — standalone device image (not positioned on canvas).
compose.py positions this dynamically based on text height.

iPad 12.9" App Store Connect canvas: 2048×2732
"""

from PIL import Image, ImageDraw, ImageChops

# ── Device dimensions ───────────────────────────────────────────────
# Width is ~85% of 2048 canvas
DEVICE_W = 1740
DEVICE_H = 3000           # tall enough to bleed off any canvas
DEVICE_CORNER_R = 60
BEZEL = 22
SCREEN_CORNER_R = 40

# No Dynamic Island on iPad — just a small front camera pill at top center
CAM_W = 14
CAM_H = 14

# Home indicator bar (bottom of screen, Face ID iPads)
HOME_W = 400
HOME_H = 10
HOME_CORNER_R = 5

SCREEN_W = DEVICE_W - 2 * BEZEL
SCREEN_H = DEVICE_H - 2 * BEZEL


def generate():
    frame = Image.new("RGBA", (DEVICE_W, DEVICE_H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)

    # ── Device body ──────────────────────────────────────────────────
    fd.rounded_rectangle(
        [0, 0, DEVICE_W - 1, DEVICE_H - 1],
        radius=DEVICE_CORNER_R,
        fill=(30, 30, 30, 255),
    )
    fd.rounded_rectangle(
        [1, 1, DEVICE_W - 2, DEVICE_H - 2],
        radius=DEVICE_CORNER_R - 1,
        fill=(20, 20, 20, 255),
    )

    # ── Screen cutout (transparent) ─────────────────────────────────
    screen_x = BEZEL
    screen_y = BEZEL

    cutout = Image.new("L", (DEVICE_W, DEVICE_H), 255)
    ImageDraw.Draw(cutout).rounded_rectangle(
        [screen_x, screen_y, screen_x + SCREEN_W, screen_y + SCREEN_H],
        radius=SCREEN_CORNER_R,
        fill=0,
    )
    frame.putalpha(ImageChops.multiply(frame.getchannel("A"), cutout))

    # ── Front camera (small circle at top center of screen) ─────────
    cam_x = (DEVICE_W - CAM_W) // 2
    cam_y = screen_y + 18
    ImageDraw.Draw(frame).ellipse(
        [cam_x, cam_y, cam_x + CAM_W, cam_y + CAM_H],
        fill=(0, 0, 0, 255),
    )

    # ── Home indicator bar (bottom of screen area) ──────────────────
    home_x = (DEVICE_W - HOME_W) // 2
    home_y = screen_y + SCREEN_H - 28
    ImageDraw.Draw(frame).rounded_rectangle(
        [home_x, home_y, home_x + HOME_W, home_y + HOME_H],
        radius=HOME_CORNER_R,
        fill=(60, 60, 60, 200),
    )

    # ── Side buttons ────────────────────────────────────────────────
    btn_color = (25, 25, 25, 255)
    fd2 = ImageDraw.Draw(frame)

    # Power button (top, right side)
    fd2.rounded_rectangle(
        [DEVICE_W, 200, DEVICE_W + 4, 310],
        radius=2, fill=btn_color,
    )
    # Volume up (left side)
    fd2.rounded_rectangle(
        [-4, 280, 0, 390],
        radius=2, fill=btn_color,
    )
    # Volume down (left side)
    fd2.rounded_rectangle(
        [-4, 420, 0, 530],
        radius=2, fill=btn_color,
    )

    out = "assets/device_frame_ipad.png"
    frame.save(out, "PNG")
    print(f"✓ {out} ({DEVICE_W}×{DEVICE_H})")
    print(f"  BEZEL={BEZEL}, SCREEN_W={SCREEN_W}, SCREEN_H={SCREEN_H}")
    print(f"  SCREEN_CORNER_R={SCREEN_CORNER_R}")


if __name__ == "__main__":
    generate()
