#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later

"""Build Biseau from the installed or extracted Bibata Modern Classic v2.0.7."""

import argparse
import shutil
import struct
import tempfile
from pathlib import Path

from PIL import Image


IMAGE_CHUNK = 0xFFFD0002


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


def convert_cursor(source, output):
    blob = bytearray(source.read_bytes())
    for _, start, width, height, _, _ in image_chunks(blob):
        end = start + width * height * 4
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
            "Comment=Bibata Modern Classic cursors in grayscale\n"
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
