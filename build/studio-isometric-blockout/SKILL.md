---
name: studio-isometric-blockout
description: Block out a low-poly scene with isometric composition and clean geometry for import into Blender.
version: "1.0.0"
category: build
platforms: [CLAUDE_CODE, CURSOR, CODEX_CLI]
---

# Isometric scene blockout

## Block out the composition

Choose the scale, up axis, camera direction and three main masses. Draw a silhouette thumbnail before adding windows, roof details or props. For isometric thumbnails, use a single world-to-screen projection with consistent elevation.

## Model the scene

1. Name the terrain, building and roof separately. Keep vertex positions in a common unit and center the scene near the origin.
2. Use flat facets for intentional edges. Inspect normals and remove unused or duplicate geometry before export.
3. Export a simple OBJ with a documented unit and up axis. If materials are omitted, state that in the handoff rather than implying the preview can be reconstructed from geometry alone.

## Review

Reimport into an empty Blender scene. Confirm scale, orientation and silhouette. Include a still, the blockout and a list of visual details represented only in the illustration.

[Cloudbreak Outpost reference](https://skills-hub.ai/studio/projects/cloudbreak-outpost)
