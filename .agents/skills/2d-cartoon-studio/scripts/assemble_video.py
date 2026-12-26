"""Animate 2D scene images with smooth camera motion and mix audio using FFmpeg."""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

from ffmpeg_utils import find_media_tool


FPS = 30
SAMPLE_RATE = 44100


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    """Run a subprocess and raise a descriptive error on failure."""
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr.strip()}"
        )
    return proc


def get_media_duration(ffprobe_bin: str, media_path: Path) -> float:
    """Measure the duration in seconds of an audio or video file."""
    proc = run_cmd(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ]
    )
    return float(proc.stdout.strip() or 0.0)


def target_resolution(aspect_ratio: str) -> tuple[int, int]:
    """Return output width and height for 16:9 or 9:16."""
    if aspect_ratio == "9:16":
        return (720, 1280)
    return (1280, 720)


def build_motion_filter(
    motion: str,
    width: int,
    height: int,
    frames: int,
    fade_in: bool,
    fade_out: bool,
    duration: float,
) -> str:
    """Build an FFmpeg video filter for smooth 2D pan/zoom animation."""
    # Scale image slightly oversized first so zoompan/crop stays sharp and jitter-free.
    up_w, up_h = width * 2, height * 2
    prep = (
        f"scale={up_w}:{up_h}:force_original_aspect_ratio=increase,"
        f"crop={up_w}:{up_h},setsar=1"
    )

    if motion == "zoom_in":
        anim = (
            f"zoompan=z='min(zoom+0.0012,1.15)':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={width}x{height}:fps={FPS}"
        )
    elif motion == "zoom_out":
        anim = (
            f"zoompan=z='if(lte(on,1),1.15,max(1.0,zoom-0.0012))':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={width}x{height}:fps={FPS}"
        )
    elif motion == "pan_right":
        anim = (
            f"zoompan=z='1.12':"
            f"x='(iw-iw/zoom)*on/{max(frames - 1, 1)}':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={width}x{height}:fps={FPS}"
        )
    elif motion == "pan_left":
        anim = (
            f"zoompan=z='1.12':"
            f"x='(iw-iw/zoom)*(1-on/{max(frames - 1, 1)})':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={width}x{height}:fps={FPS}"
        )
    else:  # static
        anim = (
            f"zoompan=z='1.0':x='0':y='0':"
            f"d={frames}:s={width}x{height}:fps={FPS}"
        )

    filters = [prep, anim, "format=yuv420p"]
    if fade_in:
        filters.append("fade=t=in:st=0:d=0.35")
    if fade_out:
        fade_start = max(0.0, duration - 0.4)
        filters.append(f"fade=t=out:st={fade_start:.2f}:d=0.4")
    return ",".join(filters)


def build_scene_audio(
    ffmpeg_bin: str,
    ffprobe_bin: str,
    dialogue_paths: list[Path],
    target_duration: float,
    out_wav: Path,
) -> float:
    """Create a padded stereo WAV matching the scene duration."""
    if not dialogue_paths:
        run_cmd(
            [
                ffmpeg_bin,
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"anullsrc=r={SAMPLE_RATE}:cl=stereo",
                "-t",
                f"{target_duration:.3f}",
                "-c:a",
                "pcm_s16le",
                str(out_wav),
            ]
        )
        return target_duration

    line_durations = [get_media_duration(ffprobe_bin, p) for p in dialogue_paths]
    total_speech = sum(line_durations) + 0.35 + max(0, len(dialogue_paths) - 1) * 0.25 + 0.35
    final_duration = max(target_duration, total_speech)

    cmd = [ffmpeg_bin, "-y"]
    # Base silence bed for the exact final duration
    cmd.extend(["-f", "lavfi", "-t", f"{final_duration:.3f}", "-i", f"anullsrc=r={SAMPLE_RATE}:cl=stereo"])
    for p in dialogue_paths:
        cmd.extend(["-i", str(p)])

    filter_parts: list[str] = ["[0:a]aformat=sample_rates=44100:channel_layouts=stereo[base]"]
    mix_inputs = ["[base]"]
    cursor_ms = 350

    for idx, dur in enumerate(line_durations, start=1):
        label = f"d{idx}"
        filter_parts.append(
            f"[{idx}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
            f"adelay={cursor_ms}|{cursor_ms}[{label}]"
        )
        mix_inputs.append(f"[{label}]")
        cursor_ms += int((dur + 0.25) * 1000)

    filter_parts.append(
        f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:duration=first:normalize=0,"
        f"atrim=0:{final_duration:.3f}[aout]"
    )

    cmd.extend(
        [
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[aout]",
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ]
    )
    run_cmd(cmd)
    return final_duration


def render_scene_clip(
    ffmpeg_bin: str,
    image_path: Path,
    audio_wav: Path,
    duration: float,
    motion: str,
    width: int,
    height: int,
    fade_in: bool,
    fade_out: bool,
    out_clip: Path,
) -> None:
    """Render one animated 2D scene clip with synced audio."""
    frames = max(1, int(math.ceil(duration * FPS)))
    vf = build_motion_filter(
        motion=motion,
        width=width,
        height=height,
        frames=frames,
        fade_in=fade_in,
        fade_out=fade_out,
        duration=duration,
    )
    run_cmd(
        [
            ffmpeg_bin,
            "-y",
            "-loop",
            "1",
            "-i",
            str(image_path),
            "-i",
            str(audio_wav),
            "-vf",
            vf,
            "-t",
            f"{duration:.3f}",
            "-r",
            str(FPS),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(out_clip),
        ]
    )


def concat_and_mix_music(
    ffmpeg_bin: str,
    ffprobe_bin: str,
    scene_clips: list[Path],
    music_path: Path | None,
    out_mp4: Path,
    work_dir: Path,
) -> None:
    """Concatenate scene clips and optionally duck/mix background music."""
    concat_list = work_dir / "concat.txt"
    lines = [f"file '{p.resolve().as_posix()}'" for p in scene_clips]
    concat_list.write_text("\n".join(lines), encoding="utf-8")

    stitched_mp4 = work_dir / "stitched_no_music.mp4" if music_path else out_mp4
    run_cmd(
        [
            ffmpeg_bin,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(stitched_mp4),
        ]
    )

    if not music_path or not music_path.exists():
        return

    total_duration = get_media_duration(ffprobe_bin, stitched_mp4)
    fade_out_start = max(0.0, total_duration - 1.2)
    run_cmd(
        [
            ffmpeg_bin,
            "-y",
            "-i",
            str(stitched_mp4),
            "-stream_loop",
            "-1",
            "-i",
            str(music_path),
            "-filter_complex",
            (
                f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,"
                f"volume=0.16,afade=t=out:st={fade_out_start:.2f}:d=1.2[bg];"
                f"[0:a]asplit=2[voice][sc];"
                f"[bg][sc]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=300[ducked];"
                f"[voice][ducked]amix=inputs=2:duration=first:normalize=0[aout]"
            ),
            "-map",
            "0:v",
            "-map",
            "[aout]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(out_mp4),
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Assemble animated 2D scenes and audio into a final MP4."
    )
    parser.add_argument("--storyboard", default="output/storyboard.json")
    parser.add_argument("--manifest", default="output/assets/manifest.json")
    parser.add_argument("--out", default="output/final.mp4")
    args = parser.parse_args()

    ffmpeg_bin = find_media_tool("ffmpeg")
    ffprobe_bin = find_media_tool("ffprobe")

    storyboard_path = Path(args.storyboard)
    manifest_path = Path(args.manifest)
    if not storyboard_path.exists() or not manifest_path.exists():
        print("ERROR: Both storyboard.json and assets/manifest.json are required.", file=sys.stderr)
        return 1

    storyboard: dict[str, Any] = json.loads(storyboard_path.read_text(encoding="utf-8"))
    manifest: dict[str, Any] = json.loads(manifest_path.read_text(encoding="utf-8"))

    out_mp4 = Path(args.out)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    work_dir = out_mp4.parent / "_build"
    work_dir.mkdir(parents=True, exist_ok=True)

    width, height = target_resolution(storyboard.get("aspect_ratio", "16:9"))
    scenes = storyboard.get("scenes", [])
    scene_clips: list[Path] = []

    for idx, scene in enumerate(scenes):
        sid = int(scene["scene_id"])
        assets = manifest["scenes"].get(str(sid))
        if not assets:
            print(f"ERROR: Missing manifest entry for scene {sid}", file=sys.stderr)
            return 1

        img_path = Path(assets["image"])
        dialogue_paths = [Path(p) for p in assets.get("dialogue", [])]
        scene_wav = work_dir / f"scene_{sid:02d}_audio.wav"
        actual_duration = build_scene_audio(
            ffmpeg_bin=ffmpeg_bin,
            ffprobe_bin=ffprobe_bin,
            dialogue_paths=dialogue_paths,
            target_duration=float(scene.get("duration_sec", 4.0)),
            out_wav=scene_wav,
        )

        clip_path = work_dir / f"scene_{sid:02d}_clip.mp4"
        is_first = idx == 0
        is_last = idx == len(scenes) - 1
        transition = scene.get("transition", "cut")
        print(f"[RENDER] Scene {sid:02d} ({actual_duration:.2f}s, {scene.get('motion', 'static')})...")
        render_scene_clip(
            ffmpeg_bin=ffmpeg_bin,
            image_path=img_path,
            audio_wav=scene_wav,
            duration=actual_duration,
            motion=scene.get("motion", "static"),
            width=width,
            height=height,
            fade_in=is_first or transition in ("fade", "crossfade"),
            fade_out=is_last or transition == "crossfade",
            out_clip=clip_path,
        )
        scene_clips.append(clip_path)

    music_file = Path(manifest["music"]) if manifest.get("music") else None
    print(f"[MIX] Combining {len(scene_clips)} scene(s) into {out_mp4}...")
    concat_and_mix_music(
        ffmpeg_bin=ffmpeg_bin,
        ffprobe_bin=ffprobe_bin,
        scene_clips=scene_clips,
        music_path=music_file,
        out_mp4=out_mp4,
        work_dir=work_dir,
    )
    print(f"[DONE] Rendered final video: {out_mp4}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
