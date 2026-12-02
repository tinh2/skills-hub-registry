---
name: studio-title-sequence
description: Design a short title sequence with a readable title, layered scenery and a clean video export.
version: "1.0.0"
category: build
platforms: [CLAUDE_CODE, CURSOR, CODEX_CLI]
---

# Title sequence design

## Plan the sequence

Agree on aspect ratio, duration, frame rate, copy and delivery codec. Make a single readable still first. Establish text bounds and keep the title clear of both the brightest area and the frame edges.

## Build and render

1. Separate sky, foreground, text and moving detail into layers. Move background layers more slowly than foreground layers to establish depth.
2. Drive motion from frame index divided by total frames. For a loop, sample the interval from zero up to but excluding one. Keep the title stationary unless the brief calls for a reveal.
3. Render a small local preview before the full export. For a silent web MP4, explicitly select H.264, yuv420p and fast-start metadata.

## Review

Inspect first, middle and last frames. Check readable title contrast at phone size, duration and dimensions with ffprobe, and the first-to-last transition by playing twice. Deliver the source, poster and clip.

[After Hours reference](https://skills-hub.ai/studio/projects/after-hours)
