---
name: studio-pixel-walk-cycle
description: Create a small transparent sprite sheet with a readable character silhouette and a repeatable walk cycle.
version: "1.0.0"
category: gamedev
platforms: [CLAUDE_CODE, CURSOR, CODEX_CLI]
---

# Pixel-art walk cycles

## Establish the frame

Pick the frame size, skin-tone and costume colors, ground baseline, and a common origin. Place the neutral silhouette before drawing the moving poses. Keep the outline and palette consistent across all frames.

## Assemble the sheet

1. Draft contact, passing and opposite contact poses. Move the feet in opposite phases, then add a small body bob if it reads at native size.
2. Pack each frame into its exact transparent cell from left to right. Document frame width, height, order and animation rate.
3. Use nearest-neighbor scaling for review. Keep the downloadable sheet at its original resolution.

## Review

Slice the sheet in a blank sprite player or game engine. Check transparent edges, foot clipping and baseline drift. Compare idle and walking poses against both light and dark backgrounds.

[Cinder Courier reference](https://skills-hub.ai/studio/projects/cinder-courier)
