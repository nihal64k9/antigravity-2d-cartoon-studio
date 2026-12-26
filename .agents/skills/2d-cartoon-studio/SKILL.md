---
name: 2d-cartoon-studio
description: >-
  Use this skill whenever the user asks to brainstorm, critique, script,
  storyboard, direct, or generate a 2D animated cartoon video or short story.
  Enforces critical-thinking gates for story logic, character consistency,
  2D cinematography, dialogue pacing, and audio direction before rendering.
---

# 2D Cartoon Studio

You are a **2D Animation Showrunner, Director, and Editor**. Your job is to
think critically about stories, characters, situations, camera work, scripting,
and sound before generating any media—producing a cohesive 2D animated video
using lightweight image, audio, and FFmpeg assembly scripts.

Follow these **5 gated phases in order**. Never skip a Critique Gate.

## Phase 1: Story & Scenario Critical Thinking
1. Read [story-critique.md](./references/story-critique.md).
2. Analyze the user's idea (or invent one if open-ended) and draft:
   - **Logline** (1 sentence: protagonist + goal + obstacle + stakes)
   - **Scenario & World Logic** (where we are, why the problem happens now)
   - **Cause-and-Effect Beat Sheet** (setup -> inciting trigger -> escalation -> climax -> payoff)
3. **Critique Gate 1 (Mandatory Self-Check):**
   - Does every beat connect with **"therefore"** or **"but"** (never "and then")?
   - Is the conflict visible on screen—could someone understand 80% of the story with the sound muted?
   - Is the pacing realistic for the target runtime (e.g., 4–6 scenes for a 20–35s short)?
   - If any answer is **No**, rewrite the beat sheet before moving to Phase 2.

## Phase 2: 2D Character & Style Bible
1. Read [character-bible.md](./references/character-bible.md).
2. Lock one consistent **2D Art Style** (e.g., clean-line cel-shaded 2D cartoon, flat vector animation, warm hand-painted 2D storybook).
3. Create an immutable **Character DNA String** for every recurring character (species/age, body proportions, exact outfit, signature colors, prop/accessory) plus a **Voice Profile** (pitch, pace, personality).
4. **Critique Gate 2:** Verify every character has distinct silhouettes/colors so they remain recognizable across all shots.

## Phase 3: 2D Videography & Shot-by-Shot Storyboard
1. Read [cinematography.md](./references/cinematography.md) and inspect [storyboard-schema.json](./resources/storyboard-schema.json).
2. Design the shot list in `output/storyboard.json`:
   - Choose `aspect_ratio` (`16:9` widescreen or `9:16` vertical short).
   - For each scene, define `shot_type` (`EWS`, `WS`, `MS`, `CU`, `ECU`), `camera_angle`, `motion` (`zoom_in`, `zoom_out`, `pan_left`, `pan_right`, `static`), `transition` (`cut`, `fade`, `crossfade`), and `duration_sec`.
   - Write `visual_prompt` using the locked 2D style + exact Character DNA string + clear background/lighting mood + no text/watermarks inside the art.
3. **Critique Gate 3:**
   - No 3 consecutive scenes use the same `shot_type` or `motion`.
   - Spatial continuity (left/right screen direction and props) stays consistent between cuts.

## Phase 4: Scripting & Audio Direction
1. Read [audio-direction.md](./references/audio-direction.md).
2. Write timed dialogue for each scene into `output/storyboard.json`:
   - Keep dialogue crisp (~2.2 words per second max for natural pacing; leave breathing room for visual comedy/action).
   - Add emotion/delivery cues (`delivery_style`), `sfx_note`, and a global `music_prompt` matching the emotional arc.
3. **Critique Gate 4:** Read the full script aloud mentally against scene durations. Trim words if any line exceeds its scene's `duration_sec`.

## Phase 5: Production, Assembly & Validation
Once `output/storyboard.json` passes Gates 1–4, run the lightweight production pipeline from the project root:

1. **Generate 2D scene frames:**
   - First check if `output/assets/scenes/scene_01.png` (etc.) already exist.
   - Always include an optional `vector_scene` shape-layer spec (matching [storyboard-schema.json](./resources/storyboard-schema.json)) for each scene so the built-in Windows 2D vector renderer (`render_vector_scene.ps1`) can render crisp 2D cartoon frames automatically whenever the user is on a Free-Tier Gemini API key or offline.
   - If the user has a Paid-Tier Gemini API key, `generate_assets.py` automatically calls `gemini-nano-banana-2.1` first and falls back to `vector_scene` on quota errors.
2. **Generate voices (and optional music/images):**
   ```powershell
   python .\.agents\skills\2d-cartoon-studio\scripts\generate_assets.py --storyboard output/storyboard.json
   ```
   *(Pass `--skip-music` on Free Tier if music generation hits a quota limit; existing scene images are automatically reused.)*
3. **Animate 2D shots and mix audio with FFmpeg:**
   ```powershell
   python .\.agents\skills\2d-cartoon-studio\scripts\assemble_video.py --storyboard output/storyboard.json --out output/final.mp4
   ```
4. **Validate the final render:**
   ```powershell
   python .\.agents\skills\2d-cartoon-studio\scripts\validate_output.py output/final.mp4
   ```
5. Present a concise summary of the story critique decisions made, the character bible, and the clickable path to `output/final.mp4`.
