# 2D Cartoon Studio (Antigravity Skill)

An end-to-end **Antigravity Skill** that plans, critiques, scripts, storyboards, voices, animates, and renders **2D cartoon short videos** (`.mp4`) using lightweight resources.

Instead of jumping straight into random visuals, the skill enforces **5 critical-thinking gates** so every cartoon has a coherent plot, consistent characters, intentional 2D camera work, timed dialogue, and clean audio mixing.

---

## How It Works (5 Gated Phases)

1. **Story & Scenario Critique (`references/story-critique.md`)** — Enforces *"Therefore / But"* cause-and-effect plotting, visual storytelling, and runtime pacing budgets.
2. **2D Character & Style Bible (`references/character-bible.md`)** — Locks one 2D art style and immutable Character DNA strings so characters never morph across shots.
3. **2D Videography & Storyboard (`references/cinematography.md`)** — Plans shot framing (`EWS`, `WS`, `MS`, `CU`, `ECU`), angles, smooth 2D camera motions (`zoom_in`, `zoom_out`, `pan_left`, `pan_right`, `static`), and transitions.
4. **Script & Audio Direction (`references/audio-direction.md`)** — Balances dialogue word count against scene duration, assigns distinct Gemini TTS voice presets (`Puck`, `Kore`, `Aoede`, `Charon`, `Fenrir`), and defines music/SFX cues.
5. **Lightweight Production & Validation (`scripts/`)** —
   - `generate_assets.py`: Generates 2D frames via Gemini API (`gemini-nano-banana-2.1` on paid tiers, or built-in `render_vector_scene.ps1` 2D vector renderer on Free Tier/offline), character voices via `gemini-3.8-flash-lite-tts`, and background music via `lyria-3-clip-preview` (with a synthesized cartoon underscore fallback).
   - `assemble_video.py`: Animates 2D frames with FFmpeg pan/zoom motion, syncs dialogue WAVs, ducks background music automatically when characters speak, and exports `output/final.mp4` (`H.264` + `AAC`).
   - `validate_output.py`: Verifies resolution, duration, and video/audio streams with `ffprobe`.

---

## Prerequisites

- **Python 3.10+**
- **FFmpeg** (on Windows: `winget install Gyan.FFmpeg`)
- **Gemini API Key** from [Google AI Studio](https://aistudio.google.com/apikey)

---

## Installation

### 1. Clone the repository
```powershell
git clone https://github.com/<your-username>/antigravity-2d-cartoon-studio.git
cd antigravity-2d-cartoon-studio
```

### 2. Install Python dependencies
```powershell
pip install -r requirements.txt
```

### 3. Configure your API key
Copy `.env.example` to `.env` and add your Gemini API key:
```powershell
Copy-Item .env.example .env
# Edit .env and set GEMINI_API_KEY="your_key_here"
```

### 4. Activate the Skill in Antigravity
- **Project-local (automatic):** Open this cloned folder as your Workspace in Antigravity—skills inside `.agents/skills/` are discovered automatically.
- **Global (use in any project):**
  ```powershell
  Copy-Item -Path ".\.agents\skills\2d-cartoon-studio" -Destination "$env:USERPROFILE\.gemini\config\skills\2d-cartoon-studio" -Recurse -Force
  ```

---

## Quick Test (Run the Included Example)

```powershell
python .\.agents\skills\2d-cartoon-studio\scripts\generate_assets.py --storyboard .\.agents\skills\2d-cartoon-studio\examples\sample-storyboard.json
python .\.agents\skills\2d-cartoon-studio\scripts\assemble_video.py --storyboard .\.agents\skills\2d-cartoon-studio\examples\sample-storyboard.json --out output/final.mp4
python .\.agents\skills\2d-cartoon-studio\scripts\validate_output.py output/final.mp4
```

Or simply open Antigravity and ask:
> *"Create a 25-second 2D cartoon about a clumsy robot trying to bake a birthday cake."*

---

## Repository Layout

```text
├── .agents/skills/2d-cartoon-studio/
│   ├── SKILL.md                        # Core workflow & 5 critical-thinking gates
│   ├── references/                     # Story, character, camera & audio guides
│   ├── resources/storyboard-schema.json# Standard storyboard JSON schema
│   ├── examples/sample-storyboard.json # Complete sample cartoon storyboard
│   └── scripts/                        # Asset generator, FFmpeg assembler & validator
├── .env.example                        # Template for GEMINI_API_KEY
├── .gitignore                          # Excludes .env, temp builds & rendered outputs
├── requirements.txt                    # Python dependencies
└── README.md
```
