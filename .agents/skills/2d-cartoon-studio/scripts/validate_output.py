"""Validate that the final rendered MP4 has valid video and audio streams."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from ffmpeg_utils import find_media_tool


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate final rendered cartoon MP4.")
    parser.add_argument("video", nargs="?", default="output/final.mp4")
    args = parser.parse_args()

    video_path = Path(args.video)
    if not video_path.exists() or video_path.stat().st_size == 0:
        print(f"FAIL: Output video missing or empty: {video_path}", file=sys.stderr)
        return 1

    ffprobe_bin = find_media_tool("ffprobe")
    proc = subprocess.run(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(video_path),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(f"FAIL: ffprobe error:\n{proc.stderr}", file=sys.stderr)
        return 1

    info = json.loads(proc.stdout)
    streams = info.get("streams", [])
    video_streams = [s for s in streams if s.get("codec_type") == "video"]
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
    duration = float(info.get("format", {}).get("duration", 0) or 0)

    if not video_streams or duration <= 0:
        print("FAIL: Video stream missing or duration is 0.", file=sys.stderr)
        return 1
    if not audio_streams:
        print("FAIL: Audio stream missing.", file=sys.stderr)
        return 1

    v0 = video_streams[0]
    size_mb = video_path.stat().st_size / (1024 * 1024)
    print(
        f"PASS: {video_path} | {v0.get('width')}x{v0.get('height')} | "
        f"{duration:.2f}s | video={v0.get('codec_name')} | "
        f"audio={audio_streams[0].get('codec_name')} | {size_mb:.2f} MB"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
