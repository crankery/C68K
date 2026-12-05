#!/usr/bin/env python3
"""Pad a 16-bit 68000 ROM image and split it into even/odd x8 flash files."""

import argparse
from pathlib import Path

ROM_SIZE = 1024 * 1024
CHIP_SIZE = ROM_SIZE // 2


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="interleaved binary starting at ROM offset zero")
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()

    image = args.input.read_bytes()
    if len(image) > ROM_SIZE:
        parser.error(f"input is {len(image)} bytes; maximum is {ROM_SIZE}")

    image = image.ljust(ROM_SIZE, b"\xff")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "rom-1m.bin").write_bytes(image)
    even = image[0::2]
    odd = image[1::2]
    assert len(even) == len(odd) == CHIP_SIZE
    (args.output_dir / "rom-even-u4.bin").write_bytes(even)
    (args.output_dir / "rom-odd-u3.bin").write_bytes(odd)


if __name__ == "__main__":
    main()
