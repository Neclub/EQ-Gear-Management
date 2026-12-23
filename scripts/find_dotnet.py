"""Print the path to the .NET SDK CLI (dotnet.exe), or exit 1 if missing."""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def _candidates() -> list[Path]:
    paths: list[Path] = []
    override = os.environ.get("IP_DOTNET", "").strip()
    if override:
        paths.append(Path(override))
    which = shutil.which("dotnet")
    if which:
        paths.append(Path(which))
    pf = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
    user = Path(os.environ.get("USERPROFILE", ""))
    paths.append(pf / "dotnet" / "dotnet.exe")
    if str(user):
        paths.append(user / ".dotnet" / "dotnet.exe")
    return paths


def main() -> int:
    for path in _candidates():
        if path.is_file():
            print(path.resolve())
            return 0
    print(
        "ERROR: dotnet.exe not found. Install the .NET 8+ SDK from https://aka.ms/dotnet/download or set IP_DOTNET.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
