#!/usr/bin/env python3
"""Download rosco_m68k's pinned vasm source and build the m68k/mot assembler."""

import hashlib
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

URL = "http://phoenix.owl.de/tags/vasm1_9d.tar.gz"
SHA256 = "0e5d4285bdca8d1db9eae4ea8061788bce603bf5c1f369f070c2218b4915c985"


def main() -> None:
    build = Path(sys.argv[1]) if len(sys.argv) == 2 else Path("build")
    build.mkdir(parents=True, exist_ok=True)
    archive = build / "vasm1_9d.tar.gz"
    source = build / "vasm"

    if not archive.exists():
        print(f"Downloading {URL}")
        try:
            with urllib.request.urlopen(URL, timeout=30) as response, archive.open("wb") as output:
                shutil.copyfileobj(response, output)
        except Exception as error:
            archive.unlink(missing_ok=True)
            raise SystemExit(f"Could not download vasm: {error}") from error

    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"vasm archive SHA-256 mismatch: {digest}")

    if not (source / "Makefile").exists():
        with tarfile.open(archive, "r:gz") as tar:
            directories = {
                Path(name.removeprefix("./")).parts[0]
                for name in tar.getnames()
                if name.removeprefix("./").strip("/")
            }
            if len(directories) != 1:
                raise SystemExit(f"unexpected vasm archive roots: {sorted(directories)}")
            root = directories.pop()
            tar.extractall(build)  # The bytes were verified against the pinned SHA-256.
            extracted = build / root
            if extracted != source:
                extracted.rename(source)

    subprocess.run(["make", "-C", str(source), "CPU=m68k", "SYNTAX=mot"], check=True)
    if not (source / "vasmm68k_mot").exists():
        raise SystemExit("vasm build did not produce vasmm68k_mot")


if __name__ == "__main__":
    main()
