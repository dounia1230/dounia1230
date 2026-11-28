"""Render the profile's ASCII torus with Pillow and NumPy.

Run: python scripts/render_ascii.py
Optional font paths: PROFILE_SANS_FONT and PROFILE_MONO_FONT.
The checked-in GIF works in GitHub READMEs without scripts or services.
"""

import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1280, 540
FRAMES = 96
BACKGROUND = "#f4f1eb"
INK = "#232620"
MUTED = "#64675e"
ACCENT = "#586746"


def load_font(variable, candidates, size):
    for path in [os.environ.get(variable), *candidates]:
        if path and Path(path).is_file():
            return ImageFont.truetype(path, size)
    raise FileNotFoundError(f"Set {variable} to an installed TrueType font.")


def main():
    sans_paths = ["C:/Windows/Fonts/bahnschrift.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    mono_paths = ["C:/Windows/Fonts/consola.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]
    sans = lambda size: load_font("PROFILE_SANS_FONT", sans_paths, size)
    mono = lambda size: load_font("PROFILE_MONO_FONT", mono_paths, size)
    base = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(base)
    for x in range(32, WIDTH, 40):
        draw.line((x, 0, x, HEIGHT), fill="#eae7e1")
    draw.line((48, 63, 1232, 63), fill="#d3d4cb")
    draw.text((56, 28), "DO / ENGINEERING INTELLIGENCE", font=mono(15), fill=MUTED)
    draw.text((1224, 28), "CASABLANCA, MA", font=mono(15), fill=MUTED, anchor="ra")
    draw.text((56, 110), "DOUNIA", font=sans(96), fill=INK)
    draw.text((56, 207), "OUAKIL", font=sans(96), fill=INK)
    draw.rectangle((59, 331, 95, 334), fill=ACCENT)
    draw.text((59, 356), "AI & DATA SCIENCE", font=mono(21), fill=INK)
    draw.text((59, 388), "Agents. Documents. Business systems.", font=mono(17), fill=MUTED)
    draw.line((48, 474, 1232, 474), fill="#d3d4cb")
    draw.ellipse((58, 499, 67, 508), fill=ACCENT)
    draw.text((80, 495), "OPEN TO PFE / FEB 2027 / 6 MONTHS", font=mono(15), fill=ACCENT)
    draw.text((1224, 495), "DATA  >  CONTEXT  >  ACTION", font=mono(15), fill=MUTED, anchor="ra")
    draw.text((664, 88), "[ 01 / CONTINUOUS CURIOSITY ]", font=mono(12), fill=MUTED)
    draw.text((1222, 443), "ASCII STUDY / TORUS", font=mono(12), fill=MUTED, anchor="ra")

    # Sample the surface; normals determine glyph density and ink shade.
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 360, endpoint=False), np.linspace(0, 2 * np.pi, 100, endpoint=False))
    points = np.stack(((1.65 + .64 * np.cos(v)) * np.cos(u), (1.65 + .64 * np.cos(v)) * np.sin(u), .64 * np.sin(v)), axis=-1).reshape(-1, 3)
    normals = np.stack((np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v)), axis=-1).reshape(-1, 3)
    light = np.array([-.35, -.55, 1.0])
    light /= np.linalg.norm(light)
    glyphs = np.array(list(".,:;!~=+*?%$#@"))
    glyph_font = mono(11)
    columns, rows = 92, 41
    cell_x, cell_y = 6.2, 8.4
    frames = []
    palette_image = Image.new("P", (1, 1))
    palette = []
    # A shared palette prevents flicker in the lettering and background.
    for amount in np.linspace(0, 1, 64):
        palette.extend(round(a + (b - a) * amount) for a, b in zip((35, 38, 32), (244, 241, 235)))
    palette.extend([88, 103, 70])
    palette.extend([0] * (768 - len(palette)))
    palette_image.putpalette(palette)

    for frame in range(FRAMES):
        phase = 2 * np.pi * frame / FRAMES
        tilt = 1.10 + .19 * np.sin(phase)
        spin = -.48 + .20 * np.cos(phase)
        ca, sa, cb, sb = np.cos(tilt), np.sin(tilt), np.cos(spin), np.sin(spin)
        rotate_x = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
        rotate_z = np.array([[cb, -sb, 0], [sb, cb, 0], [0, 0, 1]])
        rotation = rotate_z @ rotate_x
        surface = points @ rotation.T
        normal = normals @ rotation.T
        perspective = 7.8 / (7.8 - surface[:, 2])
        px = np.rint(columns / 2 + surface[:, 0] * perspective * 17.8).astype(int)
        py = np.rint(rows / 2 - 2 + surface[:, 1] * perspective * 9.5).astype(int)
        brightness = np.clip((normal @ light + .3) / 1.3, 0, 1)
        valid = (px >= 0) & (px < columns) & (py >= 0) & (py < rows)
        if not valid.all():
            raise ValueError(f"Torus leaves the character grid in frame {frame}.")
        depth = np.full((rows, columns), -np.inf)
        shade = np.full((rows, columns), -1.0)
        for index in np.argsort(surface[:, 2]):
            if valid[index]:
                x, y = px[index], py[index]
                if surface[index, 2] > depth[y, x]:
                    depth[y, x] = surface[index, 2]
                    shade[y, x] = brightness[index]

        image = base.copy()
        painter = ImageDraw.Draw(image)
        for y, x in np.argwhere(shade >= 0):
            value = shade[y, x]
            glyph = str(glyphs[round(value * (len(glyphs) - 1))])
            fade = .48 - .48 * value
            color = tuple(round(a + (b - a) * fade) for a, b in zip((35, 38, 32), (244, 241, 235)))
            painter.text((651 + x * cell_x, 95 + y * cell_y), glyph, font=glyph_font, fill=color)
        if frame == 0:
            image.save(ROOT / "assets" / "ascii-hero-still.png", optimize=True)
        frames.append(image.quantize(palette=palette_image, dither=Image.Dither.NONE))

    frames[0].save(ROOT / "assets" / "ascii-hero.gif", save_all=True, append_images=frames[1:], duration=80, loop=0, optimize=True, disposal=1)
    print(f"Rendered {FRAMES} frames, {WIDTH}x{HEIGHT}, {FRAMES * .08:.2f}s seamless loop.")


if __name__ == "__main__":
    main()
