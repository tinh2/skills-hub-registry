---
name: studio-kinetic-captions
description: Design time-aligned, readable animated captions for short videos and keep a separate editable subtitle track.
version: "1.0.0"
category: build
platforms: [CLAUDE_CODE, CURSOR, CODEX_CLI]
---

# Kinetic video captions

## Prepare the timing

Use the actual transcript or supplied editorial timing. Divide it into short phrases, mark phrase boundaries, and choose a safe caption area for the target aspect ratio. Use line breaks at phrase boundaries rather than making a single long line smaller.

## Render the captions

1. Keep a plain-text timing file such as SRT alongside the animation. Distinguish the editorial words from any dialogue or spoken transcript.
2. Give the phrase a stable position. Animate entry, emphasis or a tracking bar without shifting the baseline while readers scan the line.
3. Review a still at the highest overlap between art and text. Use a solid backplate or sufficiently quiet area where contrast is uncertain.

## Review

Watch on a phone at normal speed. Verify that timestamps increase monotonically, cues fit the delivery duration, and every caption can be read before it leaves. Export a captioned preview and the separately editable timing file.

[Tide Lines reference](https://skills-hub.ai/studio/projects/tide-lines)
