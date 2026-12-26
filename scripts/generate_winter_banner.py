"""Render the profile's original winter graphic and seamless snowfall loop.

Optional design utility: requires Pillow. The daily statistics workflow does
not run this script or install its dependencies. No external images are used.
"""

import math
from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 960, 260
FRAMES = 64
FRAME_MS = 80


def font(size, bold=False):
    names = [
        Path("C:/Windows/Fonts") / ("segoeuib.ttf" if bold else "segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu") / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
    ]
    for name in names:
        if name.exists():
            return ImageFont.truetype(str(name), size)
    return ImageFont.load_default(size=size)


def backdrop():
    image = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = image.load()
    for y in range(HEIGHT):
        for x in range(WIDTH):
            glow = math.exp(-(((x - 775) / 260) ** 2 + ((y - 90) / 170) ** 2))
            horizon = y / HEIGHT
            pixels[x, y] = (
                int(9 + 5 * glow + 3 * horizon),
                int(21 + 33 * glow + 8 * horizon),
                int(40 + 48 * glow + 12 * horizon),
            )
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, WIDTH - 1, HEIGHT - 1), radius=16, outline="#315775", width=2)
    draw.line((40, 48, 64, 48), fill="#93ddfb", width=2)
    draw.text((74, 37), "WINTER EDITION", font=font(13, True), fill="#c0e9fc")
    draw.text((WIDTH - 205, 37), "KHIVA / UZBEKISTAN", font=font(12), fill="#9ebfd4")
    draw.text((40, 81), "Building with Python.", font=font(43, True), fill="#f0f9ff")
    draw.text((42, 142), "Practical backends. Clear APIs. Useful software.", font=font(19), fill="#bbdcf2")

    x = 42
    for label in ("DJANGO", "FASTAPI", "AI & ML"):
        label_font = font(11, True)
        length = int(draw.textlength(label, font=label_font)) + 24
        draw.rounded_rectangle((x, 187, x + length, 214), radius=8, fill="#122d45", outline="#315775")
        draw.text((x + 12, 192), label, font=label_font, fill="#a8e2ff")
        x += length + 9

    # A quiet geometric snow crystal, kept away from the readable copy.
    cx, cy = 795, 137
    for radius, color in ((78, "#1e3d56"), (62, "#244963")):
        draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=color, width=1)
    for arm in range(6):
        angle = arm * math.pi / 3
        tip = (cx + math.cos(angle) * 48, cy + math.sin(angle) * 48)
        draw.line((cx, cy, *tip), fill="#a2dffc", width=2)
        for distance in (25, 39):
            px, py = cx + math.cos(angle) * distance, cy + math.sin(angle) * distance
            for direction in (-1, 1):
                fork_angle = angle + math.pi + direction * math.pi / 3
                draw.line((px, py, px + math.cos(fork_angle) * 12, py + math.sin(fork_angle) * 12), fill="#72b4dc", width=2)

    # Low snow banks anchor the scene without covering the text.
    draw.polygon([(0, 247), (80, 242), (175, 249), (310, 246), (445, 252), (610, 244), (770, 251), (880, 241), (959, 246), (959, 259), (0, 259)], fill="#7fabc4")
    draw.polygon([(0, 254), (120, 250), (260, 255), (435, 252), (610, 257), (790, 250), (959, 255), (959, 259), (0, 259)], fill="#d8edf7")
    return image


def render():
    rng = random.Random(5679)
    particles = [
        (rng.uniform(0, WIDTH), rng.uniform(0, HEIGHT), rng.uniform(0.6, 1.8), rng.uniform(0, math.tau), rng.choice((1, 1, 2)))
        for _ in range(105)
    ]
    background = backdrop()
    # One fixed palette prevents GIF colour flicker between frames.
    palette = background.quantize(colors=112, method=Image.Quantize.MEDIANCUT)
    palette_data = palette.getpalette()
    for index, color in enumerate(((172, 210, 231), (207, 231, 245), (240, 249, 255)), start=112):
        palette_data[index * 3:index * 3 + 3] = color
    palette.putpalette(palette_data)
    frames = []
    for frame in range(FRAMES):
        phase = frame / FRAMES
        image = background.copy()
        draw = ImageDraw.Draw(image, "RGBA")
        for x, y, radius, offset, cycles in particles:
            px = x + 9 * math.sin(phase * math.tau + offset)
            py = (y + phase * HEIGHT * cycles) % HEIGHT
            # Snow remains subtle across the text, with a gentle edge fade.
            edge = min(1, py / 12, (HEIGHT - py) / 12)
            alpha = int((95 if radius < 1 else 155) * max(0, edge))
            if 35 < px < 640 and 80 < py < 220:
                alpha //= 3
            draw.ellipse((px - radius, py - radius, px + radius, py + radius), fill=(229, 245, 255, alpha))
        frames.append(image.quantize(palette=palette, dither=Image.Dither.NONE))
    target = ROOT / "assets"
    target.mkdir(exist_ok=True)
    frames[0].convert("RGB").save(target / "winter-banner.png", optimize=True)
    frames[0].save(
        target / "winter-banner.gif", save_all=True, append_images=frames[1:],
        duration=FRAME_MS, loop=0, disposal=1, optimize=True,
    )
    print(f"Winter banner: {FRAMES} frames, {FRAMES * FRAME_MS / 1000:.2f}s seamless loop")
    print(f"GIF: {(target / 'winter-banner.gif').stat().st_size:,} bytes")


if __name__ == "__main__":
    render()
