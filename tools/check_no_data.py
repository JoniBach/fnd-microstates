"""Fail if the repository tracks a data file.

This repository is public, so recordings must never be committed. The check lists every
file Git tracks and fails on EEG and array file types, and on any file above a size limit.
See docs/data-governance.md.

Run from the repository root:  python tools/check_no_data.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

MAX_BYTES = 1_000_000

DATA_SUFFIXES = frozenset(
    {
        ".edf",
        ".bdf",
        ".gdf",
        ".vhdr",
        ".vmrk",
        ".eeg",
        ".set",
        ".fdt",
        ".fif",
        ".cnt",
        ".e",
        ".mff",
        ".trc",
        ".nwb",
        ".mat",
        ".h5",
        ".hdf5",
        ".npy",
        ".npz",
        ".pkl",
        ".pickle",
        ".parquet",
        ".feather",
        ".xlsx",
        ".xls",
        ".zip",
        ".tar",
        ".gz",
        ".7z",
        ".dcm",
    }
)


def problems(paths: list[Path], root: Path) -> list[str]:
    """Return one message for each tracked file that breaks a rule."""
    found = []
    for path in paths:
        suffixes = {s.lower() for s in path.suffixes}
        if suffixes & DATA_SUFFIXES:
            found.append(f"{path}: data file type is not allowed")
            continue
        full = root / path
        if full.is_file() and full.stat().st_size > MAX_BYTES:
            found.append(f"{path}: larger than {MAX_BYTES // 1000} kB")
    return found


def tracked_files(root: Path) -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, check=True, capture_output=True, text=True
    ).stdout
    return [Path(p) for p in out.split("\0") if p]


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    found = problems(tracked_files(root), root)
    for message in found:
        print(message, file=sys.stderr)
    if found:
        print(
            "\nData files must not enter this repository. See docs/data-governance.md.",
            file=sys.stderr,
        )
        return 1
    print("No data files are tracked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
