"""Export a KiCad PCB's Gerbers and Excellon drills into one ZIP archive."""

import argparse
import subprocess
import tempfile
import zipfile
from pathlib import Path


LAYERS = "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kicad-cli", default="kicad-cli")
    parser.add_argument("board", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()

    args.archive.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="pcb-", dir=args.archive.parent) as directory:
        output = Path(directory)
        subprocess.run(
            [args.kicad_cli, "pcb", "export", "gerbers", "--layers", LAYERS,
             "--output", str(output), str(args.board)],
            check=True,
        )
        subprocess.run(
            [args.kicad_cli, "pcb", "export", "drill", "--format", "excellon",
             "--output", str(output), str(args.board)],
            check=True,
        )
        files = sorted(path for path in output.iterdir() if path.is_file())
        if not files or not any(path.suffix == ".drl" for path in files):
            raise RuntimeError(f"KiCad did not produce Gerbers and drill files for {args.board}")
        with zipfile.ZipFile(args.archive, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path, path.name)
    print(f"Wrote {args.archive} ({len(files)} files)")


if __name__ == "__main__":
    main()
