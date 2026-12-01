---
name: studio-motion-graphics
description: Animate an orbital or radial motion graphic with consistent phase offsets and an inspectable loop boundary.
version: "1.0.0"
category: build
platforms: [CLAUDE_CODE, CURSOR, CODEX_CLI]
---

# Orbital motion graphics

## Define the motion

Choose the center, ring geometry and period. Place each marker from its angle and radius rather than moving it by accumulated pixel offsets. Use a stable relative phase to preserve spacing at every frame.

## Build the loop

1. Use sine and cosine for the orbit, and a separate periodic curve for marker size or emphasis.
2. Keep center labels stationary while the orbit moves. Ensure text and small markers still read at thumbnail scale.
3. Render a static fallback frame and keep playback under user control. Avoid flashes and large motion where a simple pulse communicates enough.

## Review

Compare the first frame with the mathematically expected endpoint. Confirm no label intersects a marker, that neighboring markers remain distinguishable and that motion is readable without audio.

[Orbit Relay reference](https://skills-hub.ai/studio/projects/orbit-relay)
