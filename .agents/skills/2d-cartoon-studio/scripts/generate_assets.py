"""Generate 2D cartoon images, TTS dialogue audio, and music from a storyboard."""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import struct
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors


def log(msg: str) -> None:
    """Print unbuffered progress logs immediately."""
    print(msg, flush=True)


IMAGE_MODEL = "gemini-nano-banana-2.1"
TTS_MODEL = "gemini-3.8-flash-lite-tts"
MUSIC_MODEL = "lyria-3-clip-preview"

MIME_EXTENSIONS = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "audio/wav": ".wav",
    "audio/mpeg": ".mp3",
    "audio/mp3": ".mp3",
}


def find_existing_scene_image(scenes_dir: Path, scene_id: int) -> Path | None:
    """Return an existing generated scene image if present."""
    for ext in (".png", ".jpg", ".webp"):
        candidate = scenes_dir / f"scene_{scene_id:02d}{ext}"
        if candidate.exists() and candidate.stat().st_size > 0:
            return candidate
    return None


def build_character_lookup(storyboard: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Map character IDs to their storyboard voice and style metadata."""
    lookup: dict[str, dict[str, Any]] = {}
    for char in storyboard.get("characters", []):
        lookup[char["id"]] = char
    return lookup


def generate_scene_image(
    client: genai.Client,
    prompt: str,
    aspect_ratio: str,
    image_size: str,
    out_stem: Path,
) -> Path:
    """Generate a single 2D cartoon frame via Gemini Interactions API."""
    interaction = client.interactions.create(
        model=IMAGE_MODEL,
        input=prompt,
        response_format={
            "type": "image",
            "aspect_ratio": aspect_ratio,
            "image_size": image_size,
        },
    )
    img = interaction.output_image
    if not img or not img.data:
        raise RuntimeError(f"Image generation returned no image for: {out_stem.name}")

    ext = MIME_EXTENSIONS.get(img.mime_type or "image/png", ".png")
    out_path = out_stem.with_suffix(ext)
    out_path.write_bytes(base64.b64decode(img.data))
    return out_path


def generate_dialogue_wav(
    client: genai.Client,
    text: str,
    voice_name: str,
    delivery_style: str,
    out_path: Path,
) -> Path:
    """Synthesize a single spoken dialogue line to a WAV file."""
    interaction = client.interactions.create(
        model=TTS_MODEL,
        input=[
            {
                "type": "user_input",
                "content": [
                    {
                        "type": "text",
                        "text": text,
                        "annotations": [
                            {
                                "type": "speech_metadata",
                                "style": delivery_style,
                            }
                        ],
                    }
                ],
            }
        ],
        response_format={"type": "audio"},
        generation_config={"speech_config": [{"voice": voice_name}]},
    )
    audio = interaction.output_audio
    if not audio or not audio.data:
        raise RuntimeError(f"TTS returned no audio for line: {text!r}")

    out_path.write_bytes(base64.b64decode(audio.data))
    return out_path


def generate_music_track(
    client: genai.Client,
    music_prompt: str,
    out_stem: Path,
) -> Path:
    """Generate an instrumental background music track."""
    interaction = client.interactions.create(
        model=MUSIC_MODEL,
        input=music_prompt,
    )
    audio = interaction.output_audio
    if not audio or not audio.data:
        raise RuntimeError("Music generation returned no audio.")

    ext = MIME_EXTENSIONS.get(audio.mime_type or "audio/mpeg", ".mp3")
    out_path = out_stem.with_suffix(ext)
    out_path.write_bytes(base64.b64decode(audio.data))
    return out_path


def render_vector_scene_png(
    vector_scene: dict[str, Any],
    aspect_ratio: str,
    out_path: Path,
) -> Path:
    """Render a declarative 2D cartoon vector scene via PowerShell System.Drawing."""
    width, height = (720, 1280) if aspect_ratio == "9:16" else (1280, 720)
    payload = {
        "width": width,
        "height": height,
        "background": vector_scene.get("background", "#18243E"),
        "shapes": vector_scene.get("shapes", []),
    }
    spec_path = out_path.with_suffix(".vector.json")
    spec_path.write_text(json.dumps(payload), encoding="utf-8")
    ps_script = Path(__file__).resolve().parent / "render_vector_scene.ps1"
    proc = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ps_script),
            "-SceneJsonPath",
            str(spec_path),
            "-OutPngPath",
            str(out_path),
        ],
        capture_output=True,
        text=True,
    )
    spec_path.unlink(missing_ok=True)
    if proc.returncode != 0 or not out_path.exists():
        raise RuntimeError(
            f"Vector 2D fallback failed for {out_path.name}: {proc.stderr.strip()}"
        )
    return out_path


def synthesize_cartoon_music_wav(out_path: Path, duration_sec: float = 24.0) -> Path:
    """Create a light playful pizzicato/marimba instrumental loop in pure Python."""
    sample_rate = 22050
    total_samples = int(sample_rate * duration_sec)
    # Playful C-major/A-minor sneaky cartoon pattern (frequencies in Hz)
    melody = [
        261.63, 329.63, 392.00, 329.63,
        293.66, 349.23, 440.00, 349.23,
        261.63, 329.63, 392.00, 523.25,
        493.88, 392.00, 329.63, 293.66,
    ]
    step_sec = 0.375
    step_samples = int(sample_rate * step_sec)
    frames = bytearray()

    for i in range(total_samples):
        step_idx = (i // step_samples) % len(melody)
        t_note = (i % step_samples) / sample_rate
        freq = melody[step_idx]
        # Plucked marimba-like envelope (quick attack, gentle decay)
        env = math.exp(-7.5 * t_note) * min(1.0, t_note / 0.012)
        val = (
            0.65 * math.sin(2.0 * math.pi * freq * t_note)
            + 0.25 * math.sin(2.0 * math.pi * (freq * 2.0) * t_note)
            + 0.15 * math.sin(2.0 * math.pi * (freq * 0.5) * (i / sample_rate))
        )
        sample = max(-32767, min(32767, int(val * env * 12000)))
        frames.extend(struct.pack("<h", sample))

    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(frames))
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate 2D cartoon images, dialogue TTS, and background music."
    )
    parser.add_argument(
        "--storyboard",
        default="output/storyboard.json",
        help="Path to storyboard JSON file.",
    )
    parser.add_argument(
        "--out-dir",
        default="output/assets",
        help="Directory where generated assets and manifest.json are saved.",
    )
    parser.add_argument(
        "--image-size",
        default="1K",
        choices=["1K", "2K", "4K"],
        help="Output resolution preset for scene images (default: 1K).",
    )
    parser.add_argument(
        "--skip-music",
        action="store_true",
        help="Skip generating background music.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate assets even if output files already exist.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned API calls without executing them.",
    )
    args = parser.parse_args()

    load_dotenv()
    storyboard_path = Path(args.storyboard)
    if not storyboard_path.exists():
        print(f"ERROR: Storyboard not found: {storyboard_path}", file=sys.stderr)
        return 1

    storyboard = json.loads(storyboard_path.read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir)
    scenes_dir = out_dir / "scenes"
    audio_dir = out_dir / "audio"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    audio_dir.mkdir(parents=True, exist_ok=True)

    aspect_ratio = storyboard.get("aspect_ratio", "16:9")
    characters = build_character_lookup(storyboard)
    scenes = storyboard.get("scenes", [])

    if args.dry_run:
        print(f"[DRY RUN] Title: {storyboard.get('title')} ({aspect_ratio})")
        for scene in scenes:
            sid = scene["scene_id"]
            print(f"  - Scene {sid:02d}: image ({args.image_size}), {len(scene.get('dialogue', []))} dialogue line(s)")
        if not args.skip_music and storyboard.get("music_prompt"):
            print("  - Background music track")
        return 0

    if not os.environ.get("GEMINI_API_KEY"):
        print(
            "ERROR: GEMINI_API_KEY is not set. Add it to .env or your environment.",
            file=sys.stderr,
        )
        return 1

    client = genai.Client(
        http_options={
            "api_version": "v1beta",
            "timeout": 45_000,
            "retry_options": {"attempts": 1},
        }
    )
    image_api_available = True
    manifest: dict[str, Any] = {
        "storyboard": str(storyboard_path),
        "music": None,
        "scenes": {},
    }

    for scene in scenes:
        sid = int(scene["scene_id"])
        scene_key = str(sid)
        existing_img = None if args.force else find_existing_scene_image(scenes_dir, sid)
        if existing_img:
            img_path = existing_img
            log(f"[SKIP] Scene {sid:02d} image exists: {img_path}")
        else:
            img_path = None
            if image_api_available:
                try:
                    log(f"[GEN] Scene {sid:02d} 2D frame via Gemini API...")
                    img_path = generate_scene_image(
                        client=client,
                        prompt=scene["visual_prompt"],
                        aspect_ratio=aspect_ratio,
                        image_size=args.image_size,
                        out_stem=scenes_dir / f"scene_{sid:02d}",
                    )
                    log(f"[OK]  Saved {img_path}")
                except Exception as exc:
                    if scene.get("vector_scene"):
                        image_api_available = False
                        log(
                            f"[FALLBACK] Image API unavailable ({type(exc).__name__}); "
                            f"using built-in 2D vector renderer for remaining scenes..."
                        )
                    else:
                        raise
            if img_path is None:
                img_path = render_vector_scene_png(
                    vector_scene=scene["vector_scene"],
                    aspect_ratio=aspect_ratio,
                    out_path=scenes_dir / f"scene_{sid:02d}.png",
                )
                log(f"[OK]  Rendered 2D vector frame: {img_path}")

        dialogue_files: list[str] = []
        for idx, line in enumerate(scene.get("dialogue", []), start=1):
            wav_path = audio_dir / f"scene_{sid:02d}_line_{idx:02d}.wav"
            if wav_path.exists() and wav_path.stat().st_size > 0 and not args.force:
                log(f"[SKIP] Dialogue exists: {wav_path}")
            else:
                speaker_id = line.get("speaker", "")
                char_info = characters.get(speaker_id, {})
                voice_name = char_info.get("voice_name", "Kore")
                style = line.get("delivery_style") or char_info.get("voice_style", "expressive cartoon")
                log(f"[GEN] Scene {sid:02d} line {idx:02d} ({voice_name})...")
                generate_dialogue_wav(
                    client=client,
                    text=line["text"],
                    voice_name=voice_name,
                    delivery_style=style,
                    out_path=wav_path,
                )
                log(f"[OK]  Saved {wav_path}")
            dialogue_files.append(str(wav_path))

        manifest["scenes"][scene_key] = {
            "image": str(img_path),
            "dialogue": dialogue_files,
        }

    music_prompt = storyboard.get("music_prompt", "").strip()
    if not args.skip_music and music_prompt:
        existing_music = next(
            (p for p in (audio_dir / "music.mp3", audio_dir / "music.wav") if p.exists() and p.stat().st_size > 0),
            None,
        )
        if existing_music and not args.force:
            manifest["music"] = str(existing_music)
            log(f"[SKIP] Background music exists: {existing_music}")
        else:
            try:
                log("[GEN] Background music track...")
                music_path = generate_music_track(
                    client=client,
                    music_prompt=music_prompt,
                    out_stem=audio_dir / "music",
                )
                manifest["music"] = str(music_path)
                log(f"[OK]  Saved {music_path}")
            except Exception as exc:
                log(f"[FALLBACK] Music API unavailable ({type(exc).__name__}); synthesizing 2D cartoon underscore...")
                total_sec = sum(float(s.get("duration_sec", 4.0)) for s in scenes) + 4.0
                music_path = synthesize_cartoon_music_wav(
                    out_path=audio_dir / "music.wav",
                    duration_sec=max(20.0, total_sec),
                )
                manifest["music"] = str(music_path)
                log(f"[OK]  Synthesized background music: {music_path}")

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    log(f"[DONE] Wrote asset manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
