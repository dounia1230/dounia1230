"""Render the profile banner: name, role and an animated ASCII Saturn.

Run: python scripts/render_ascii.py
Fonts: set PROFILE_SANS_FONT and PROFILE_MONO_FONT to IBM Plex Sans and IBM Plex Mono
(.ttf, .otf, .woff or .woff2). Other installed fonts are used as a fallback.

Writes a light and a dark version of the GIF and of a still frame, in black and white
to match the portfolio. The README picks one with prefers-color-scheme and shows the
still frame under prefers-reduced-motion. The GIFs need no scripts or services.
"""

import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1280, 520
FRAMES = 96
GRID = 32
THEMES = {
    # Same tokens as the portfolio: ink, paper, drafting grid, muted text.
    "light": {"ink": (0, 0, 0), "paper": (255, 255, 255), "grid": (236, 236, 236), "muted": (89, 89, 89)},
    "dark": {"ink": (255, 255, 255), "paper": (0, 0, 0), "grid": (28, 28, 28), "muted": (166, 166, 166)},
}
SANS = ["C:/Windows/Fonts/segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
MONO = ["C:/Windows/Fonts/consola.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]


def load_font(variable, candidates, size, weight=None):
    for path in [os.environ.get(variable), *candidates]:
        if path and Path(path).is_file():
            font = ImageFont.truetype(path, size)
            if weight is not None:
                try:
                    font.set_variation_by_axes([weight])
                except (OSError, ValueError):
                    pass  # Not a variable font; use it as is.
            return font
    raise FileNotFoundError(f"Set {variable} to an installed font file.")


def mix(a, b, amount):
    return tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


def saturn_geometry():
    # An oblate planet and separate concentric rings share a 3D depth buffer.
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 320, endpoint=False), np.linspace(0, np.pi, 120))
    planet = np.stack((np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), .91 * np.cos(v)), axis=-1).reshape(-1, 3)
    normals = np.stack((np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v) / .91), axis=-1).reshape(-1, 3)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    angle, radius = np.meshgrid(np.linspace(0, 2 * np.pi, 560, endpoint=False), np.linspace(1.25, 2.32, 130))
    # Leave the Cassini division empty, so the rings read as distinct bands.
    keep = (radius <= 1.86) | (radius >= 1.99)
    ring_radius, ring_angle = radius[keep], angle[keep]
    rings = np.stack((ring_radius * np.cos(ring_angle), ring_radius * np.sin(ring_angle), np.zeros_like(ring_radius)), axis=-1)
    return u.ravel(), v.ravel(), np.concatenate((planet, rings)), normals, ring_radius, ring_angle


def saturn_cells(geometry, frame, columns, rows):
    """Return {(row, column): brightness} for one animation frame."""
    u, v, points, normals, ring_radius, ring_angle = geometry
    light = np.array([-.35, -.55, 1.0])
    light /= np.linalg.norm(light)
    phase = 2 * np.pi * frame / FRAMES
    tilt = 1.27 + .05 * np.sin(phase)
    spin = -.36 + .05 * np.cos(phase)
    ca, sa, cb, sb = np.cos(tilt), np.sin(tilt), np.cos(spin), np.sin(spin)
    rotation = np.array([[cb, -sb, 0], [sb, cb, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
    surface = points @ rotation.T
    normal = normals @ rotation.T
    perspective = 12 / (12 - surface[:, 2])
    px = np.rint(columns / 2 + surface[:, 0] * perspective * 16.8).astype(int)
    py = np.rint(rows / 2 - 1 + surface[:, 1] * perspective * 12.4).astype(int)
    illumination = np.clip(normal @ light, 0, 1)
    # Latitude bands and drifting cloud texture make the planet rotate.
    clouds = .045 * np.sin(u * 5 + phase * 2 + np.cos(v) * 9)
    bands = .09 * np.sin(np.cos(v) * 33 + clouds * 3)
    planet_shade = np.clip(.46 + .47 * (1 - illumination) + bands + clouds, .32, .97)
    ring_shade = .18 + .17 * (.5 + .5 * np.sin(ring_radius * 92))
    ring_shade += .05 * np.sin(ring_angle + phase)
    ring_shade[ring_radius < 1.44] *= .6
    brightness = np.concatenate((planet_shade, np.clip(ring_shade, .1, .8)))
    valid = (px >= 0) & (px < columns) & (py >= 0) & (py < rows)
    if not valid.all():
        raise ValueError(f"Saturn leaves the character grid in frame {frame}.")
    depth = np.full((rows, columns), -np.inf)
    shade = np.full((rows, columns), -1.0)
    for index in np.argsort(surface[:, 2]):
        x, y = px[index], py[index]
        if surface[index, 2] > depth[y, x]:
            depth[y, x] = surface[index, 2]
            shade[y, x] = brightness[index]
    return shade


def render(theme_name, geometry):
    theme = THEMES[theme_name]
    ink, paper = theme["ink"], theme["paper"]
    sans = lambda size, weight=400: load_font("PROFILE_SANS_FONT", SANS, size, weight)
    mono = lambda size: load_font("PROFILE_MONO_FONT", MONO, size)

    base = Image.new("RGB", (WIDTH, HEIGHT), paper)
    draw = ImageDraw.Draw(base)
    for x in range(0, WIDTH, GRID):
        draw.line((x, 0, x, HEIGHT), fill=theme["grid"])
    for y in range(0, HEIGHT, GRID):
        draw.line((0, y, WIDTH, y), fill=theme["grid"])
    draw.rectangle((0, 0, WIDTH - 1, HEIGHT - 1), outline=ink)

    draw.text((64, 150), "Dounia Ouakil", font=sans(76, 600), fill=ink)
    draw.text((66, 262), "AI & Data Science engineering student", font=sans(30), fill=ink)
    draw.text((66, 306), "EMSI, Casablanca, Morocco", font=sans(30), fill=theme["muted"])

    # The figure: a ruled box holding Saturn, captioned like the portfolio's figures.
    box = (608, 48, 1216, 440)
    draw.rectangle((box[0], box[1], box[2], box[3]), fill=paper, outline=ink)
    draw.text((box[0], box[3] + 16), "Fig. 1 — Saturn, drawn in text characters", font=mono(17), fill=theme["muted"])

    glyphs = ".,:;!~=+*?%$#@"
    glyph_font = mono(12)
    columns, rows, cell_x, cell_y = 92, 41, 6.5, 9.2
    origin_x = box[0] + (box[2] - box[0] - columns * cell_x) / 2
    origin_y = box[1] + (box[3] - box[1] - rows * cell_y) / 2 - 2

    # A shared ink-to-paper palette prevents flicker in the lettering and background.
    palette = []
    for amount in np.linspace(0, 1, 256):
        palette.extend(mix(ink, paper, amount))
    palette_image = Image.new("P", (1, 1))
    palette_image.putpalette(palette)

    frames, still = [], None
    for frame in range(FRAMES):
        shade = saturn_cells(geometry, frame, columns, rows)
        image = base.copy()
        painter = ImageDraw.Draw(image)
        for y, x in np.argwhere(shade >= 0):
            value = shade[y, x]
            glyph = glyphs[round(value * (len(glyphs) - 1))]
            color = mix(ink, paper, .48 - .48 * value)
            painter.text((origin_x + x * cell_x, origin_y + y * cell_y), glyph, font=glyph_font, fill=color)
        if frame == 0:
            still = image
        frames.append(image.quantize(palette=palette_image, dither=Image.Dither.NONE))

    still.save(ROOT / "assets" / f"ascii-hero-{theme_name}.png", optimize=True)
    frames[0].save(
        ROOT / "assets" / f"ascii-hero-{theme_name}.gif",
        save_all=True, append_images=frames[1:], duration=80, loop=0, optimize=True, disposal=1,
    )


def main():
    geometry = saturn_geometry()
    for theme_name in THEMES:
        render(theme_name, geometry)
    print(f"Rendered {FRAMES} frames, {WIDTH}x{HEIGHT}, light and dark, {FRAMES * .08:.2f}s loop.")


if __name__ == "__main__":
    main()
