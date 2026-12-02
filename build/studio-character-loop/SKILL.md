---
name: studio-character-loop
description: Design and verify a looping character animation using independent motion channels and a shared phase.
version: "1.0.0"
category: build
platforms: [CLAUDE_CODE, CURSOR, CODEX_CLI]
---

# Character animation loops

## Choose the loop

Write down the duration and number of beats. Identify the pivot and default pose. For mirrored shapes, author one side and mirror the local coordinates about the pivot.

## Animate

1. Assign periodic functions to the major channels independently, such as wing spread, body movement and orbit angle.
2. Tie every channel to the same normalized phase. Avoid duplicating the endpoint frame.
3. Verify poses as contact sheets before rendering video. Make the static poster readable on its own, and attach motion only when a visitor chooses to play it.

## Review

Scrub the boundary in both directions and play the loop twice. Check that the silhouette stays legible, the rhythm matches the brief, and the preview communicates the motion without sound.

[Moth Signal reference](https://skills-hub.ai/studio/projects/moth-signal)
