#!/usr/bin/env python3
"""
Generate PWA icons.
Priority: cairosvg -> Pillow -> ImageMagick convert -> stdlib raster.
Run: python3 generate_icons.py
"""
from __future__ import annotations

import math
import os
import shutil
import struct
import subprocess
import tempfile
import zlib

ICONS_DIR = os.path.join(os.path.dirname(__file__), 'static', 'icons')
SVG_PATH = os.path.join(ICONS_DIR, 'icon.svg')

# Palette
BG = (23, 36, 61)      # #17243d
TRACK = (45, 58, 84)   # #2d3a54
ACCENT = (255, 123, 108)  # #FF7B6C
WHITE = (255, 255, 255)

SPECS = [
    ('icon-192.png', 192, 0.06),
    ('icon-512.png', 512, 0.06),
    ('icon-192-maskable.png', 192, 0.14),
    ('icon-512-maskable.png', 512, 0.14),
]

BASE_SVG_BODY = """  <circle cx=\"256\" cy=\"256\" r=\"155\" fill=\"none\" stroke=\"#2d3a54\" stroke-width=\"36\"/>
    <circle cx=\"256\" cy=\"256\" r=\"155\" fill=\"none\" stroke=\"#FF7B6C\" stroke-width=\"36\"
                    stroke-linecap=\"round\" stroke-dasharray=\"740 244\" stroke-dashoffset=\"122\"
                    transform=\"rotate(-90 256 256)\"/>
    <rect x=\"244\" y=\"150\" width=\"24\" height=\"106\" rx=\"12\" fill=\"#ffffff\"/>
    <rect x=\"256\" y=\"244\" width=\"86\" height=\"24\" rx=\"12\" fill=\"#ffffff\"/>
    <circle cx=\"256\" cy=\"256\" r=\"18\" fill=\"#FF7B6C\"/>
"""

BASE_SVG = """<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 512 512\">
    <rect width=\"512\" height=\"512\" rx=\"112\" fill=\"#17243d\"/>
""" + BASE_SVG_BODY + """</svg>"""


def build_svg(scale: float) -> str:
    if abs(scale - 1.0) < 1e-6:
        return BASE_SVG
    group = f"""
  <g transform=\"translate(256 256) scale({scale:.4f}) translate(-256 -256)\">"""
    end_group = "</g>"
    return "\n".join([
        "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 512 512\">",
        "  <rect width=\"512\" height=\"512\" rx=\"112\" fill=\"#17243d\"/>",
        group,
        BASE_SVG_BODY.rstrip(),
        end_group,
        "</svg>",
    ])


def write_png(path: str, width: int, height: int, pixels: list[tuple[int, int, int]]):
    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', crc)

    ihdr = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        row_offset = y * width
        for x in range(width):
            r, g, b = pixels[row_offset + x]
            rows += bytes((r, g, b))

    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n')
        f.write(chunk(b'IHDR', ihdr))
        f.write(chunk(b'IDAT', zlib.compress(bytes(rows), 9)))
        f.write(chunk(b'IEND', b''))


def raster_icon(size: int, padding: float) -> list[tuple[int, int, int]]:
    pixels = [BG] * (size * size)
    cx = cy = size / 2.0
    scale = (size / 512.0) * (1.0 - 2.0 * padding)

    ring_r = 155.0 * scale
    ring_w = 36.0 * scale
    ring_half = ring_w / 2.0

    for y in range(size):
        dy = (y + 0.5) - cy
        for x in range(size):
            dx = (x + 0.5) - cx
            d = math.hypot(dx, dy)
            if abs(d - ring_r) <= ring_half:
                pixels[y * size + x] = TRACK

    for y in range(size):
        dy = (y + 0.5) - cy
        for x in range(size):
            dx = (x + 0.5) - cx
            d = math.hypot(dx, dy)
            if abs(d - ring_r) <= ring_half:
                angle = (math.degrees(math.atan2(dy, dx)) + 360.0) % 360.0
                if angle >= 270.0 or angle <= 180.0:
                    pixels[y * size + x] = ACCENT

    def rect_from_base(x: float, y: float, w: float, h: float) -> tuple[int, int, int, int]:
        sx = cx + (x - 256.0) * scale
        sy = cy + (y - 256.0) * scale
        ex = sx + w * scale
        ey = sy + h * scale
        return (int(round(sx)), int(round(sy)), int(round(ex)), int(round(ey)))

    x0, y0, x1, y1 = rect_from_base(244, 150, 24, 106)
    for y in range(max(0, y0), min(size, y1)):
        for x in range(max(0, x0), min(size, x1)):
            pixels[y * size + x] = WHITE

    x0, y0, x1, y1 = rect_from_base(256, 244, 86, 24)
    for y in range(max(0, y0), min(size, y1)):
        for x in range(max(0, x0), min(size, x1)):
            pixels[y * size + x] = WHITE

    pr = 18.0 * scale
    min_x = int(max(0, math.floor(cx - pr - 1)))
    max_x = int(min(size - 1, math.ceil(cx + pr + 1)))
    min_y = int(max(0, math.floor(cy - pr - 1)))
    max_y = int(min(size - 1, math.ceil(cy + pr + 1)))
    for y in range(min_y, max_y + 1):
        dy = (y + 0.5) - cy
        for x in range(min_x, max_x + 1):
            dx = (x + 0.5) - cx
            if math.hypot(dx, dy) <= pr:
                pixels[y * size + x] = ACCENT

    return pixels


def render_with_cairosvg(specs: list[tuple[str, int, float]]) -> bool:
    try:
        import cairosvg  # type: ignore
    except Exception:
        return False

    for filename, size, padding in specs:
        scale = 1.0 - 2.0 * padding
        svg = build_svg(scale)
        out_path = os.path.join(ICONS_DIR, filename)
        cairosvg.svg2png(bytestring=svg.encode('utf-8'), write_to=out_path,
                         output_width=size, output_height=size)
    return True


def render_with_pillow(specs: list[tuple[str, int, float]]) -> bool:
    try:
        from PIL import Image, ImageDraw  # type: ignore
    except Exception:
        return False

    for filename, size, padding in specs:
        img = Image.new('RGB', (size, size), BG)
        draw = ImageDraw.Draw(img)
        scale = (size / 512.0) * (1.0 - 2.0 * padding)
        cx = cy = size / 2.0

        ring_r = 155.0 * scale
        ring_w = max(1, int(round(36.0 * scale)))
        bbox = [cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r]
        draw.ellipse(bbox, outline=TRACK, width=ring_w)
        draw.arc(bbox, start=270, end=180, fill=ACCENT, width=ring_w)

        def rect_from_base(x: float, y: float, w: float, h: float) -> list[float]:
            sx = cx + (x - 256.0) * scale
            sy = cy + (y - 256.0) * scale
            ex = sx + w * scale
            ey = sy + h * scale
            return [sx, sy, ex, ey]

        v = rect_from_base(244, 150, 24, 106)
        h = rect_from_base(256, 244, 86, 24)
        radius = max(1, int(round(12.0 * scale)))
        try:
            draw.rounded_rectangle(v, radius=radius, fill=WHITE)
            draw.rounded_rectangle(h, radius=radius, fill=WHITE)
        except Exception:
            draw.rectangle(v, fill=WHITE)
            draw.rectangle(h, fill=WHITE)

        pr = 18.0 * scale
        draw.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], fill=ACCENT)

        out_path = os.path.join(ICONS_DIR, filename)
        img.save(out_path, 'PNG')
    return True


def render_with_imagemagick(specs: list[tuple[str, int, float]]) -> bool:
    if shutil.which('convert') is None:
        return False

    for filename, size, padding in specs:
        scale = 1.0 - 2.0 * padding
        svg = build_svg(scale)
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_svg = os.path.join(tmpdir, 'icon.svg')
            with open(tmp_svg, 'w', encoding='utf-8') as f:
                f.write(svg)
            out_path = os.path.join(ICONS_DIR, filename)
            subprocess.run(
                ['convert', tmp_svg, '-resize', f'{size}x{size}', out_path],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
    return True


def render_with_stdlib(specs: list[tuple[str, int, float]]):
    for filename, size, padding in specs:
        pixels = raster_icon(size, padding)
        out_path = os.path.join(ICONS_DIR, filename)
        write_png(out_path, size, size, pixels)


def main():
    os.makedirs(ICONS_DIR, exist_ok=True)

    if render_with_cairosvg(SPECS):
        method = 'cairosvg'
    elif render_with_pillow(SPECS):
        method = 'pillow'
    elif render_with_imagemagick(SPECS):
        method = 'imagemagick'
    else:
        render_with_stdlib(SPECS)
        method = 'stdlib'

    print(f'Icons generated with {method}.')


if __name__ == '__main__':
    main()
