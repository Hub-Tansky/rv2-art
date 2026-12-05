#!/usr/bin/env python3
"""Build a selective wall-prop overlay from an existing rv2-art pack."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import struct
import subprocess

CELL_SIZE = 256
SHEET_SIZE = CELL_SIZE * 4

# Master filename, fit box (width, height) and centre in the 256 px cell.
CELLS = {
    "winter-coming": {
        8: ("frosted-snow-shovel.png", (211, 210), (130, 130)),
        11: ("single-crate-01-cross-lash.png", (213, 206), (127, 133)),
        14: ("sandbags-02-staggered.png", (211, 188), (120, 126)),
    },
    "scrap-deck": {
        5: ("pipe-overhead.png", (134, 134), (128, 128)),
    },
}
BUNDLE = Path(__file__).resolve().parents[1]


def ffmpeg(*args, input_bytes=None):
    return subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", *map(str, args)],
        input=input_bytes, stdout=subprocess.PIPE, check=True,
    ).stdout


def png_size(file):
    with file.open("rb") as png:
        header = png.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError(f"{file} is not a PNG")
    return struct.unpack(">II", header[16:24])


def pixels(file, scale=None):
    args = ["-i", file]
    if scale:
        w, h = scale
        args += ["-vf", f"format=gbrap,premultiply=inplace=1,scale={w}:{h}:flags=lanczos,"
                         "unpremultiply=inplace=1,format=rgba"]
    return ffmpeg(*args, "-frames:v", 1, "-f", "rawvideo", "-pix_fmt", "rgba", "pipe:1")


def fit_cell(master, fit, center):
    width, height = png_size(master)
    scale = min(fit[0] / width, fit[1] / height)
    width, height = round(width * scale), round(height * scale)
    left, top = center[0] - width // 2, center[1] - height // 2
    if not (4 <= left <= CELL_SIZE - width - 4 and 4 <= top <= CELL_SIZE - height - 4):
        raise ValueError(f"{master.name} would touch a cell edge")

    sprite = bytearray(pixels(master, (width, height)))
    for i in range(0, len(sprite), 4):
        if sprite[i + 3] < 13:
            sprite[i:i + 4] = b"\0" * 4

    cell = bytearray(CELL_SIZE * CELL_SIZE * 4)
    for y in range(height):
        src = y * width * 4
        dst = ((top + y) * CELL_SIZE + left) * 4
        cell[dst:dst + width * 4] = sprite[src:src + width * 4]
    return cell


def write_png(path, data, size):
    path.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg("-f", "rawvideo", "-pixel_format", "rgba", "-video_size", f"{size}x{size}",
           "-i", "pipe:0", "-frames:v", "1", "-compression_level", "9", "-n", path,
           input_bytes=data)


def build_atlas(theme, edits, installed_main, output):
    relative = Path("main/textures/themes") / theme / "wall_props.png"
    base = installed_main.parent / relative
    if png_size(base) != (SHEET_SIZE, SHEET_SIZE):
        raise ValueError(f"{base} must be {SHEET_SIZE}×{SHEET_SIZE}")
    sheet = bytearray(pixels(base))
    for index, (name, fit, center) in edits.items():
        cell = fit_cell(BUNDLE / "src" / name, fit, center)
        x = (index % 4) * CELL_SIZE
        y = (index // 4) * CELL_SIZE
        for line in range(CELL_SIZE):
            src = line * CELL_SIZE * 4
            dst = ((y + line) * SHEET_SIZE + x) * 4
            sheet[dst:dst + CELL_SIZE * 4] = cell[src:src + CELL_SIZE * 4]
        write_png(output / "cells" / theme / f"{index:02d}-{name}", cell, CELL_SIZE)
    destination = output / relative
    write_png(destination, sheet, SHEET_SIZE)
    return relative, sha256(base.read_bytes()).hexdigest(), sha256(destination.read_bytes()).hexdigest()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path, help="Pack root containing main/pack.tsv")
    parser.add_argument("output", type=Path, help="Separate destination for the overlay and cells")
    args = parser.parse_args()
    pack, output = args.pack.resolve(), args.output.resolve()
    if output == pack or pack in output.parents:
        parser.error("Use a separate output directory.")
    if not (pack / "main/pack.tsv").is_file():
        parser.error("The pack root must contain main/pack.tsv.")
    hashes = [build_atlas(theme, cells, pack / "main", output) for theme, cells in CELLS.items()]
    with (output / "atlas-baseline.tsv").open("x", encoding="utf-8") as file:
        file.write("file\tbase_sha256\tpatched_sha256\n")
        for row in hashes:
            file.write("\t".join(map(str, row)) + "\n")


if __name__ == "__main__":
    main()
