"""Run a small hand-encoded 68010 ROM through the C68K bus model."""

import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path


def main() -> None:
    # SSP, PC; MOVE.L #$11223344,$0; MOVE.L #$55667788,$4;
    # MOVE.W #$4afc,$40000; MOVE.L $0,D0; STOP #$2700.
    words = (
        0x003FF000, 0x00E00008,
        0x23FC, 0x1122, 0x3344, 0x0000, 0x0000,
        0x23FC, 0x5566, 0x7788, 0x0000, 0x0004,
        0x33FC, 0x4AFC, 0x0004, 0x0000,
        0x2039, 0x0000, 0x0000,
        0x4E72, 0x2700,
    )
    image = struct.pack(">II" + "H" * (len(words) - 2), *words)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "overlay.bin"
        path.write_bytes(image)
        result = subprocess.run([sys.argv[1], str(path)], check=True, capture_output=True, text=True)
    state = json.loads(result.stdout)
    assert state["sp"] == 0x003FF000, state
    assert state["pc"] == 0x00E0002E, state  # instruction after STOP
    assert state["ram0"] == 0x11223344, state
    assert state["ram4"] == 0x55667788, state
    assert state["d0"] == 0x11223344, state
    assert state["boot"] == 0, state
    assert state["bad_accesses"] == 0, state
    assert state["rom_reads"] > 0, state
    assert state["ram_reads"] >= 4, state
    print("MC68010 reset, low ROM reads, RAM-under-ROM writes and overlay exit OK")


if __name__ == "__main__":
    main()
