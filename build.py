#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Build Biseau from the installed or extracted Bibata Modern Classic v2.0.7."""

import argparse
import shutil
import struct
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw


IMAGE_CHUNK = 0xFFFD0002
INK = 22
RIM = 246
BADGE = 62
SAMPLES = 8

BADGES = {
    "context-menu": "i",
    "copy": "plus",
    "circle": "x",
    "link": "link",
    "pointer-move": "square",
}
CORNER_DIRECTIONS = {
    "top_left_corner": (1, 1),
    "top_right_corner": (-1, 1),
    "bottom_left_corner": (1, -1),
    "bottom_right_corner": (-1, -1),
}
# Inclusive pixel spans from tip to heel at the usual 20 px size.
ARROW_ROWS = (
    (1, 2), (0, 3), (0, 4), (0, 5), (0, 7), (0, 7),
    (0, 9), (0, 9), (0, 11), (0, 11), (0, 13), (0, 14),
    (0, 13), (0, 8), (0, 6), (0, 5), (0, 4), (1, 3),
)


def image_chunks(blob):
    magic, header, _, count = struct.unpack_from("<4sIII", blob)
    if magic != b"Xcur":
        raise ValueError("not an XCursor file")
    for index in range(count):
        kind, size, offset = struct.unpack_from("<III", blob, header + index * 12)
        if kind != IMAGE_CHUNK:
            continue
        header_length, _, _, _, width, height, x, y, _ = struct.unpack_from(
            "<9I", blob, offset
        )
        yield size, offset + header_length, width, height, x, y


def draw_cursor(name, width, height, hot_x, hot_y):
    """Draw on a 20-unit grid relative to the original click point."""
    canvas = Image.new("RGBA", (width * SAMPLES, height * SAMPLES))
    draw = ImageDraw.Draw(canvas)
    scale = min(width, height) * SAMPLES / 20
    x_dir, y_dir = CORNER_DIRECTIONS.get(name, (1, 1))
    if name == "right_ptr":
        x_dir = -1

    def point(x, y):
        return (
            round((hot_x + 0.5) * SAMPLES + x * scale * x_dir),
            round((hot_y + 0.5) * SAMPLES + y * scale * y_dir),
        )

    def polygon(shade, *points):
        draw.polygon([point(*p) for p in points], fill=(shade, shade, shade, 255))

    def line(shade, thickness, *points):
        draw.line(
            [point(*p) for p in points],
            fill=(shade, shade, shade, 255),
            width=max(1, round(thickness * scale)),
        )

    def arrow_row(shade, row, left, right):
        x0, y0 = point(left - 1.5, row - 0.5)
        x1, y1 = point(right - 0.5, row + 0.5)
        draw.rectangle((min(x0, x1), y0, max(x0, x1) - 1, y1 - 1),
                       fill=(shade, shade, shade, 255))

    if name in CORNER_DIRECTIONS:
        polygon(RIM, (-1, -1), (6.5, -1), (6.5, 2.5), (2.5, 2.5),
                (2.5, 6.5), (-1, 6.5))
        polygon(INK, (0, 0), (5.5, 0), (5.5, 1.5), (1.5, 1.5),
                (1.5, 5.5), (0, 5.5))
        polygon(RIM, (3, 3), (16.8, 3), (16.8, 5.6), (14.9, 10.3),
                (10.3, 14.9), (5.6, 16.8), (3, 16.8))
        polygon(INK, (4.25, 4.25), (15.55, 4.25), (15.55, 5.4), (13.85, 9.65),
                (9.65, 13.85), (5.4, 15.55), (4.25, 15.55))
    elif name == "center_ptr":
        polygon(RIM, (-0.75, -0.65), (0.75, -0.65), (7.65, 14.7), (6.45, 16.25),
                (0, 14.1), (-6.45, 16.25), (-7.65, 14.7))
        polygon(INK, (0, 1.05), (6.2, 14.95), (0, 12.7), (-6.2, 14.95))
    else:
        for row, (left, right) in enumerate(ARROW_ROWS):
            arrow_row(RIM, row, left, right)
        # Keep a one-pixel rim on the sides and against the rows above/below.
        interior = zip(ARROW_ROWS, ARROW_ROWS[1:-1], ARROW_ROWS[2:])
        for row, (above, (left, right), below) in enumerate(interior, start=1):
            arrow_row(INK, row, max(left + 1, above[0], below[0]),
                      min(right - 1, above[1], below[1]))

        if name in BADGES:
            polygon(RIM, (6.1, -0.3), (13.1, -0.3), (14.6, 1.2), (14.6, 7.75),
                    (13.1, 9.25), (6.1, 9.25), (4.6, 7.75), (4.6, 1.2))
            polygon(BADGE, (6.6, 0.9), (12.6, 0.9), (13.4, 1.7), (13.4, 7.25),
                    (12.6, 8.05), (6.6, 8.05), (5.8, 7.25), (5.8, 1.7))
            match BADGES[name]:
                case "i":
                    line(RIM, 1.25, (9.6, 4), (9.6, 6.75))
                    line(RIM, 1.25, (9, 2.65), (10.2, 2.65))
                case "plus":
                    line(RIM, 1.2, (9.6, 2.2), (9.6, 6.8))
                    line(RIM, 1.2, (7.3, 4.5), (11.9, 4.5))
                case "x":
                    line(RIM, 1.2, (7.95, 2.85), (11.25, 6.15))
                    line(RIM, 1.2, (7.95, 6.15), (11.25, 2.85))
                case "link":
                    line(RIM, 1.0, (9, 3.25), (7.6, 3.25), (6.95, 4),
                         (6.95, 5), (7.6, 5.75), (9, 5.75))
                    line(RIM, 1.0, (10.2, 3.25), (11.6, 3.25), (12.25, 4),
                         (12.25, 5), (11.6, 5.75), (10.2, 5.75))
                    line(RIM, 1.0, (8.5, 4.5), (10.7, 4.5))
                case "square":
                    polygon(RIM, (7.8, 2.7), (11.4, 2.7), (11.4, 6.3), (7.8, 6.3))

    return canvas.resize((width, height), Image.Resampling.BOX).convert("RGBa")


def convert_cursor(source, output):
    blob = bytearray(source.read_bytes())
    redraw = source.name in BADGES or source.name in CORNER_DIRECTIONS or source.name in (
        "left_ptr", "right_ptr", "center_ptr"
    )
    for _, start, width, height, x, y in image_chunks(blob):
        end = start + width * height * 4
        if redraw:
            gray, _, _, alpha = draw_cursor(source.name, width, height, x, y).split()
        else:
            # The stored RGB channels are already premultiplied. Luminance is
            # linear in those channel values, so alpha can be copied directly.
            frame = Image.frombytes("RGBA", (width, height), bytes(blob[start:end]),
                                    "raw", "BGRA")
            red, green, blue, alpha = frame.split()
            gray = Image.merge("RGB", (red, green, blue)).convert("L")
        blob[start:end] = Image.merge("RGBA", (gray, gray, gray, alpha)).tobytes()
    output.write_bytes(blob)


def build(source, output):
    files = source / "cursors"
    if not (files / "left_ptr").is_file():
        raise ValueError(f"no Bibata cursors found in {files}")
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"output already exists: {output}")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".biseau-", dir=output.parent) as temp:
        staging = Path(temp) / "theme"
        cursors = staging / "cursors"
        cursors.mkdir(parents=True)
        entries = sorted(files.iterdir())
        for entry in entries:
            target = cursors / entry.name
            if entry.is_symlink():
                alias = entry.readlink()
                if alias.name != str(alias) or not entry.is_file():
                    raise ValueError(f"invalid cursor alias: {entry.name} -> {alias}")
                target.symlink_to(alias)
            else:
                convert_cursor(entry, target)
        (staging / "index.theme").write_text(
            "[Icon Theme]\nName=Biseau\n"
            "Comment=Neutral, chamfered cursors based on Bibata Modern Classic\n"
            "Inherits=Adwaita\n",
            encoding="utf-8",
        )
        shutil.copyfile(Path(__file__).with_name("LICENSE"), staging / "LICENSE")
        staging.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new theme directory")
    parser.add_argument("--source", type=Path,
                        default=Path("/usr/share/icons/Bibata-Modern-Classic"))
    args = parser.parse_args()
    try:
        build(args.source, args.output)
    except (OSError, ValueError, struct.error) as error:
        parser.exit(1, f"biseau: {error}\n")


if __name__ == "__main__":
    main()
