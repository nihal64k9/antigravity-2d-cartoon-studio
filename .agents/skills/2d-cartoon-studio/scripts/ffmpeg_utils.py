"""Shared helpers for locating FFmpeg/FFprobe binaries on Windows and POSIX."""

from __future__ import annotations

import os
import shutil
from pathlib import Path


def find_media_tool(tool_name: str) -> str:
    """Return the path to `ffmpeg` or `ffprobe`, checking PATH and WinGet."""
    found = shutil.which(tool_name)
    if found:
        return found

    exe_name = f"{tool_name}.exe" if os.name == "nt" else tool_name
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        winget_root = Path(local_app_data) / "Microsoft" / "WinGet"
        for search_dir in (winget_root / "Links", winget_root / "Packages"):
            if not search_dir.exists():
                continue
            matches = sorted(search_dir.rglob(exe_name))
            if matches:
                return str(matches[-1])

    raise FileNotFoundError(
        f"Could not locate '{tool_name}'. Ensure FFmpeg is installed and on PATH."
    )
