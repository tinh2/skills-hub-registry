---
name: studio-pixel-tilemaps
description: Create a small reusable tile atlas and verify its seams by composing a finished pixel-art environment.
version: "1.0.0"
category: gamedev
platforms: [CLAUDE_CODE, CURSOR, CODEX_CLI]
---

# Pixel-art tilemaps

## Set the tile contract

Choose tile size, atlas ordering and palette. Decide which tiles must connect cleanly, including edge transitions, corners and any transparent overlays. Use shared edge pixels for repeating terrain.

## Compose and export

1. Start with a base tile and a small variation. Use variation within the same neighboring edge colors so repeating edges stay invisible.
2. Compose a test map using integer coordinates. Include straight runs, corners and a dense repeated region to expose seams or distracting repetition.
3. Export the atlas at native resolution, with no interpolation or unintended padding. Recreate the map with a documented row-major tile order.

## Review

Inspect seams at 100% and at integer zoom. Confirm that exported dimensions are an exact multiple of the tile size. Test importing the atlas with filtering disabled in the target engine.

[Moonlit Tiles reference](https://skills-hub.ai/studio/projects/moonlit-tiles)
