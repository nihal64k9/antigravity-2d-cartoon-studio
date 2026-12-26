# 2D Cinematography & Storyboard Guide

Use this guide during **Phase 3** to direct shots like an animation director rather than generating flat, repetitive slides.

## 1. Shot Framing Vocabulary (`shot_type`)
- **`EWS` (Extreme Wide Shot):** Establishes the world/location and makes the character feel small or sets the mood.
- **`WS` (Wide Shot):** Shows the full character(s) and their surrounding props/action space.
- **`MS` (Medium Shot):** Waist-up (or full small creature) framing—ideal for dialogue, gestures, and prop interaction.
- **`CU` (Close-Up):** Face or key object—essential for emotion, surprise, determination, or comedic reactions.
- **`ECU` (Extreme Close-Up):** Eyes widening, finger pressing a button, glowing object—high tension or punchline beat.

## 2. Camera Angles (`camera_angle`)
- **`eye-level`:** Neutral, relatable storytelling.
- **`low-angle`:** Makes a character or obstacle feel heroic, huge, or intimidating.
- **`high-angle`:** Makes a character feel vulnerable, lost, or observed.
- **`over-the-shoulder`:** Connects two characters in conversation or facing an obstacle.

## 3. 2D Camera Motion (`motion`)
Our FFmpeg assembly script animates 2D frames smoothly using these exact motion keywords:
- **`zoom_in`:** Slowly pushes closer—builds curiosity, focus, or tension.
- **`zoom_out`:** Slowly pulls back—reveals context, loneliness, or a surprise in the room.
- **`pan_left` / `pan_right`:** Sweeps horizontally—great for travel, chasing, or scanning a setting.
- **`static`:** Steady hold—use briefly (2–3s) for crisp comedic deadpan beats or rapid cuts.

## 4. Visual Rhythm & Continuity Rules
1. **The Rule of Variety:** Never use the exact same `shot_type` + `motion` for 3 consecutive scenes. Alternate `WS -> MS -> CU` to create energy.
2. **180-Degree Screen Direction:** If Character A faces right and Character B faces left in Scene 2, keep that left/right orientation consistent in Scene 3 unless a clear transition occurs.
3. **Transition Choice (`transition`):**
   - `cut`: Standard energetic cartoon pacing (default).
   - `crossfade`: Smooth time passage or gentle emotional shift.
   - `fade`: Opening scene fade-in or ending fade-out.
4. **Action Staging:** In `visual_prompt`, specify *where* the character is in the frame (e.g., `"positioned on the left third looking right toward..."`) so consecutive shots cut cleanly.
