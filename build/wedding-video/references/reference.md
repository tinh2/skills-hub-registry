# wedding-video: reference

## Component Architecture

```
WeddingMontage (top-level composition)
  TitleCard
  WeddingAct (per act)
    ColorGrade (wraps entire act)
    WeddingScene (per scene)
      KenBurnsPhoto | SplitScreen | PhotoMosaic | BeatSyncedMontage | VideoClip | TextOnly
      TextOverlay (optional, per scene)
    FilmGrain | Vignette | Letterbox | Particles | DepthBlur (effects layer)
  ActTransition (between acts: fade-to-black, crossfade, title-card, whoosh-cut, @remotion/light-leaks, GL Transitions)
  AudioTrack (multi-song with beat data)
  EndCard
```

All components use Remotion primitives: `useCurrentFrame()`, `useVideoConfig()`, `interpolate()`, `spring()`, `staticFile()`, `<Sequence>`, `<Audio>`, `<Img>`. Never CSS animations, `setTimeout`, or `requestAnimationFrame`.

## Remotion Ecosystem Packages

Install the official Remotion skills for best results: `npx skills i remotion-dev/skills/skills/remotion`. This provides 35 production rules covering animations, audio, transitions, text, 3D, and more.

### Core Packages

| Package | What it does |
|---------|-------------|
| `@remotion/transitions` | fade, slide, wipe, flip, clockWipe, iris |
| `@remotion/captions` | TikTok-style word-by-word captions |
| `@remotion/media-utils` | `visualizeAudio()`, `getAudioData()`, `getAudioDurationInSeconds()` |
| `@remotion/layout-utils` | `measureText()`, `fitText()`, `fillTextBox()` |
| `@remotion/light-leaks` | WebGL light leak overlays — use for act transitions instead of fade-to-black |
| `@remotion/motion-blur` | `<Trail>` and `<CameraMotionBlur>` — use for slow-mo proposal moments |
| `@remotion/noise` | Procedural noise — use `noise2D()`/`noise3D()` for film grain instead of CSS overlay |
| `@remotion/google-fonts` | Google Fonts loading |
| `@remotion/shapes` | Geometric shape components |
| `@remotion/paths` | SVG path animation |
| `remotion-animated` | Declarative `<Animated>` with `Move()`, `Scale()`, `Fade()` |

### Community Packages

| Package | What it does |
|---------|-------------|
| **Remotion Bits** (`npx remotion-bits find/fetch`) | ParticleSystem (confetti, golden rain, starfields), AnimatedText (char/word/line stagger), StaggeredMotion — use ParticleSystem instead of custom CSS particles |
| **GL Transitions** (`remotion-gl-transitions`) | Hundreds of GLSL shader transitions from gl-transitions.com — use for cinematic dissolves between acts |
| **remotion-confetti** | Canvas-based confetti with physics |

### AI Services

| Service | What it does | Cost |
|---------|-------------|------|
| **fal.ai** | Single API for video gen (Veo 3.1, Kling 3, Wan 2.2). One key, all models | $0.05-0.50/sec |
| **whisper.cpp** | LOCAL speech-to-text, zero cost. Use for caption generation | Free |
| **Suno** (via KIE) | AI music with vocals — custom wedding songs with lyrics | $0.03/song |

### Producer Intelligence

**Audio ducking:** Auto-lower music volume when voiceover speaks. Use Remotion's `interpolate()` on volume based on voiceover audio presence. Essential for wedding videos with narration over music.

**Loudness normalization:** Target LUFS per platform: YouTube -14, TikTok -14, Instagram -14, Podcast -16. Post-process:
```bash
ffmpeg -i input.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 output.mp4
```

**Film grain via `@remotion/noise`:** Use `noise2D()` or `noise3D()` for procedural film grain instead of CSS overlay. Renders consistently across frames with deterministic seeds.

**Light leaks via `@remotion/light-leaks`:** WebGL overlays for transitions between acts/scenes. Use instead of fade-to-black between upbeat acts.

## Remotion Rules

These rules apply to ALL Remotion code in this project:

1. **Always use `staticFile()`** for assets in `public/`. Never relative paths.
2. **Always use `<Img>`** from `remotion`, never `<img>`.
3. **Always use `<OffthreadVideo>`** for video clips, never `<video>`.
4. **Never use CSS animations or transitions.** Use `interpolate()` and `spring()` only.
5. **Never use `useEffect` for animation.** Derive everything from `useCurrentFrame()`.
6. **Never use `Math.random()`.** Use deterministic seeded random for render consistency.
7. **Import transitions from specific paths**, not barrel exports: `import { fade } from '@remotion/transitions/fade'`.

## Scene Types

| Type | Description |
|------|-------------|
| `photo` | Single photo with Ken Burns animation |
| `split-screen` | 2, 3, or 4 photos side by side |
| `mosaic` | Grid of photos with staggered entrance |
| `video-clip` | Short video clip (use `<OffthreadVideo>`) |
| `text-only` | Full-screen text card (no photo) |
| `blank` | Empty scene for spacing or manual composition |

## Cost Estimate

| Item | Cost | Notes |
|------|------|-------|
| Local Remotion render | $0 | 10-20 min for a 5-min video on M1 Mac |
| Beat detection (local) | $0 | librosa runs locally, ~5s per song |
| Photo import (local) | $0 | All local processing |
| **Total (local pipeline)** | **$0** | All processing is local |
