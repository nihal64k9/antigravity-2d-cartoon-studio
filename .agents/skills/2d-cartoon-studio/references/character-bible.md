# 2D Character & Style Bible Guide

Use this guide during **Phase 2** to prevent characters and art styles from morphing between generated 2D scenes.

## 1. Lock One 2D Art Style
Pick **one** unified style keyword block and reuse it verbatim at the start of every `visual_prompt`:
- **Clean Modern 2D Cartoon:** `"2D digital cartoon animation frame, clean bold dark-brown outlines, flat cel shading with soft warm highlights, expressive stylized proportions, vibrant cozy colors, no text, no watermark"`
- **Storybook Gouache 2D:** `"2D hand-painted storybook cartoon illustration, soft textured brush strokes, warm pastel lighting, charming rounded character shapes, clean composition, no text, no watermark"`
- **Crisp Vector Short:** `"Flat 2D vector cartoon animation style, geometric shapes, crisp edges, high-contrast playful color palette, Saturday morning cartoon aesthetic, no text, no watermark"`

## 2. Build Each Character's Immutable DNA String
Never describe a character differently from one scene to the next. Write one reusable **Character DNA** string per character containing:
1. **Identity & Age/Species:** e.g., `"chubby orange tabby cat"` or `"curious 10-year-old girl"`
2. **Silhouette & Proportions:** e.g., `"large round head, expressive oversized amber eyes, short stubby paws"`
3. **Fixed Wardrobe / Accessories:** e.g., `"wearing a tiny teal scarf with a brass bell"`
4. **Fixed Palette:** e.g., `"warm tangerine fur with cream belly and dark-orange stripes"`

> **Rule:** Every scene featuring that character **must** paste this exact Character DNA string into `visual_prompt`, only changing **pose**, **facial expression**, and **action**.

## 3. World & Color Contrast
- Keep backgrounds slightly softer and less saturated than characters so characters always pop off the 2D plane.
- Lock time-of-day and lighting across continuous scenes (e.g., `"golden afternoon sunlight"`, `"cozy lamp-lit night room"`) unless time explicitly passes.

## 4. Critique Gate 2 Checklist
1. [ ] Every character has a fixed Character DNA string (shape, colors, outfit).
2. [ ] Character colors contrast clearly against the chosen background palette.
3. [ ] Voice personality matches the character's visual energy.
