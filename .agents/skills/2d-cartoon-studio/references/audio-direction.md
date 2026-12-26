# Script & Multi-Track Audio Direction Guide

Use this guide during **Phase 4** so voices, pacing, subtitles, and music feel natural and never collide.

## 1. Dialogue Pacing & Timing Rule
- Average spoken cartoon dialogue runs **2.0 to 2.5 words per second**.
- Leave **0.5–1.0 seconds of breathing room** per scene for visual reactions, pause comedy, or camera movement.
- **Formula:** `max_words_in_scene ≈ (duration_sec - 0.8) * 2.2`
  - Example: A `4` second scene should have at most **~7 words** of dialogue.
  - A `5` second scene should have at most **~9 words** of dialogue.
- Silent visual beats (`dialogue: []`) are powerful—use them for physical comedy, reveals, or emotional pauses!

## 2. Voice Acting & Delivery Cues
For each dialogue entry, specify:
- **`speaker`:** Character ID (or `"narrator"` if used sparingly).
- **`text`:** Short, speakable, punchy lines (avoid tongue-twisters or essay sentences).
- **`delivery_style`:** Emotional direction for TTS/voice synthesis (e.g., `"whispering excitedly"`, `"sleepy yawn"`, `"dramatic gasp"`, `"warm cheerful"`).

### Recommended Gemini TTS Voice Presets (`voice_name`)
Choose distinct voices per character so listeners can tell speakers apart immediately:
- `Kore` — Clear, warm, balanced (great for narrators or friendly leads)
- `Puck` — Playful, energetic, youthful (great for mischievous or upbeat characters)
- `Charon` — Deep, calm, dramatic (great for wise mentors, villains, or grumpy characters)
- `Aoede` — Bright, expressive, melodic (great for cheerful or whimsical characters)
- `Fenrir` — Bold, gravelly, intense (great for tough or excitable characters)

## 3. Sound Effects (`sfx_note`) & Music (`music_prompt`)
- Note specific moments in `sfx_note` (e.g., `"soft paw steps, tiny bell jingle, gentle whoosh"`) to guide pacing and future sound layering.
- Write one cohesive `music_prompt` describing tempo, instruments, and mood (e.g., `"playful light pizzicato strings and marimba, cozy whimsical cartoon underscore, instrumental only, no vocals"`).
- Our assembly script automatically ducks (lowers) background music whenever dialogue plays so speech stays crisp and intelligible.
