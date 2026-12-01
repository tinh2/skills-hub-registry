# Core Asset Protocol (§1.a)

Moved from design-claude SKILL.md. Read when SKILL.md points here.

> **This is the most critical constraint in v1 — the stability lifeline.** Whether the agent follows this protocol determines if output quality is 40/100 or 90/100. Do not skip any step.

**Triggers**: Task involves a specific brand — user mentioned a product name, company name, or client (Stripe, Linear, Anthropic, Notion, DJI, your company, etc.), regardless of whether the user provided brand materials.

**Hard prerequisite**: Before running this protocol, confirm via Principle #0 that the brand/product exists and its status is known.

##### Core Idea: Assets > Specifications

**A brand's essence is "being recognized."** Recognition comes from, in order of impact:

| Asset Type                            | Recognition Impact                                                            | Required?                                                              |
| ------------------------------------- | ----------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| **Logo**                              | Highest — any brand is immediately identified when its logo appears           | **Required for every brand**                                           |
| **Product images / renders**          | Very high — for physical products, the product itself is the "main character" | **Required for physical products (hardware/packaging/consumer goods)** |
| **UI screenshots / interface assets** | Very high — for digital products, the interface is the "main character"       | **Required for digital products (apps/websites/SaaS)**                 |
| **Brand colors**                      | Medium — assists recognition but often generic without the above              | Supporting                                                             |
| **Typography**                        | Low — needs the above to establish recognition                                | Supporting                                                             |
| **Tone keywords**                     | Low — for self-checking                                                       | Supporting                                                             |

**Execution rules**:

- Only extracting colors + fonts, not finding logo / product images / UI → **violates this protocol**
- Using CSS silhouettes / hand-drawn SVGs to replace real product images → **violates this protocol** (produces "generic tech animation" with zero brand identity)
- Failing to find assets and not telling the user, then proceeding anyway → **violates this protocol**
- Stop and ask the user for assets rather than filling with generic content

##### 5-Step Hard Process (Each Step Has a Fallback — Never Skip Silently)

**Step 1 · Ask (Asset Checklist — Ask for Everything at Once)**

Don't just ask "do you have brand guidelines?" — too vague, user won't know what to provide. Ask by priority:

```
For <brand/product>, which of these do you have? Listed by priority:
1. Logo (SVG / high-res PNG) — required for any brand
2. Product images / official renders — required for physical products
3. UI screenshots / interface assets — required for digital products
4. Brand color list (HEX / RGB / color palette)
5. Typography list (Display / Body)
6. Brand guidelines PDF / Figma design system / brand website link

Send me what you have; I'll search for / scrape / generate what you don't.
```

**Step 2 · Search Official Channels (By Asset Type)**

| Asset                      | Search Path                                                                                                                      |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| **Logo**                   | `<brand>.com/brand` · `<brand>.com/press` · `<brand>.com/press-kit` · `brand.<brand>.com` · inline SVG in homepage header        |
| **Product images/renders** | `<brand>.com/<product>` product detail page hero + gallery · official YouTube launch film frames · official press release images |
| **UI screenshots**         | App Store / Google Play product page · official website screenshots section · product demo video frames                          |
| **Brand colors**           | Official website inline CSS / Tailwind config / brand guidelines PDF                                                             |
| **Typography**             | Official website `<link rel="stylesheet">` references · Google Fonts tracking · brand guidelines                                 |

WebSearch fallback keywords:

- Can't find logo → `<brand> logo download SVG`, `<brand> press kit`
- Can't find product images → `<brand> <product> official renders`, `<brand> <product> product photography`
- Can't find UI → `<brand> app screenshots`, `<brand> dashboard UI`

**Step 3 · Download Assets · Three Fallback Paths Per Type**

**3.1 Logo (Required for Any Brand)**

Three paths in decreasing success rate:

1. Standalone SVG/PNG file (ideal): `curl -o assets/<brand>-brand/logo.svg https://<brand>.com/logo.svg`
2. Extract inline SVG from homepage HTML (works 80% of the time): `curl -A "Mozilla/5.0" -L https://<brand>.com -o assets/<brand>-brand/homepage.html` then grep for `<svg>...</svg>` logo node
3. Official social media avatar (last resort): GitHub/Twitter/LinkedIn company avatars are usually 400×400 or 800×800 transparent PNG

**3.2 Product Images / Renders (Required for Physical Products)**

By priority:

1. **Official product page hero image** (highest priority): get via right-click → copy image URL / curl. Usually 2000px+
2. **Official press kit**: `<brand>.com/press` often has high-res product image downloads
3. **Official launch video frames**: use `yt-dlp` to download YouTube video, extract frames with ffmpeg
4. **Wikimedia Commons**: public domain often has these
5. **AI generation fallback** (nano-banana-pro): use official product image as reference, generate a variant suited to the animation. **Never replace with CSS/SVG hand-drawn substitutes**

**3.3 UI Screenshots (Required for Digital Products)**

- App Store / Google Play product screenshots (note: may be mockup vs real UI — compare)
- Official website screenshots section
- Product demo video frames
- Official Twitter/X launch screenshots (often most recent version)
- If user has an account: direct screenshot of the real product interface

**3.4 Asset Quality Threshold: The "5-10-2-8" Rule (Iron Law)**

| Dimension              | Standard                                                                                                                                                    | Anti-pattern                                        |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- |
| **5 search rounds**    | Cross-channel search (official site / press kit / official social / YouTube frames / Wikimedia / user screenshots) — not stopping after the first 2 results | Using first-page results directly                   |
| **10 candidates**      | Collect at least 10 candidates before filtering                                                                                                             | Grabbing 2, no selection possible                   |
| **Pick 2 good ones**   | Select the best 2 from the 10                                                                                                                               | Using all of them = visual overload + diluted taste |
| **Each scoring 8/10+** | If it doesn't score 8/10, **don't use it**                                                                                                                  | Including 7/10 filler assets                        |

**8/10 scoring dimensions**:

1. **Resolution** · ≥2000px (print/large screen ≥3000px)
2. **Copyright clarity** · official source > public domain > free stock > questionable origin (questionable = 0 points)
3. **Brand tone fit** · matches the tone keywords in brand-spec.md
4. **Lighting/composition/style consistency** · two assets placed together don't clash
5. **Independent narrative ability** · can carry a narrative role on its own (not just decoration)

**Logo exception** (restated): Logo always gets used if found — does not apply the "5-10-2-8" rule. A 6/10 logo is still 10× better than no logo.

**Step 4 · Verify + Extract**

| Asset              | Verification Action                                                                                                                            |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| **Logo**           | File exists + SVG/PNG opens + at least 2 versions (dark bg / light bg) + transparent background                                                |
| **Product images** | At least one 2000px+ image + clean or removed background + multiple angles                                                                     |
| **UI screenshots** | True resolution (1x / 2x) + latest version + no user data contamination                                                                        |
| **Brand colors**   | `grep -hoE '#[0-9A-Fa-f]{6}' assets/<brand>-brand/*.{svg,html,css} \| sort \| uniq -c \| sort -rn \| head -20`, filter out blacks/whites/grays |

**Watch for sample-brand contamination**: Product screenshots often contain brand colors from demo brands (e.g. a tool demo showing a tea brand's red). When two strong colors appear, distinguish them.

**Brand multi-face**: The same brand's marketing site color and product UI color often differ (e.g. Lovart: warm cream+orange on marketing site, Charcoal+Lime in product UI). **Both are real** — pick the right face for the deliverable context.

**Step 5 · Solidify as `brand-spec.md`**

```markdown
# <Brand> · Brand Spec

> Date collected: YYYY-MM-DD
> Asset sources: <list download sources>
> Asset completeness: <complete / partial / inferred>

## 🎯 Core Assets (First-Class Citizens)

### Logo

- Primary: `assets/<brand>-brand/logo.svg`
- Light-background inverse: `assets/<brand>-brand/logo-white.svg`
- Usage: <intro/outro/corner watermark/global>
- Prohibited modifications: <no stretching/recoloring/adding outlines>

### Product Images (Required for physical products)

- Main angle: `assets/<brand>-brand/product-hero.png` (2000×1500)
- Detail: `assets/<brand>-brand/product-detail-1.png`
- Scene: `assets/<brand>-brand/product-scene.png`

### UI Screenshots (Required for digital products)

- Home: `assets/<brand>-brand/ui-home.png`
- Core feature: `assets/<brand>-brand/ui-feature-<name>.png`

## 🎨 Supporting Assets

### Color Palette

- Primary: #RRGGBB <source note>
- Background: #RRGGBB
- Ink: #RRGGBB
- Accent: #RRGGBB
- Prohibited colors: <brand explicitly avoids these color families>

### Typography

- Display: <font stack>
- Body: <font stack>
- Mono (data HUD): <font stack>

### Signature Details

- <which details to do at 120%>

### Exclusion Zones

- <what must not be done: e.g. Lovart avoids blue, Stripe avoids low-saturation warm colors>

### Tone Keywords

- <3–5 adjectives>
```

**Post-spec execution discipline (hard requirements)**:

- All HTML must **reference** asset file paths from `brand-spec.md` — no CSS silhouettes / SVG hand-drawings allowed as substitutes
- Logo referenced as `<img>` pointing to real file, not redrawn
- Product images referenced as `<img>` pointing to real file, not CSS silhouettes
- CSS variables injected from spec: `:root { --brand-primary: ...; }`, HTML only uses `var(--brand-*)`

**Full-process failure fallbacks**:

| Missing Asset                                   | Handling                                                                                                                                        |
| ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| **Logo completely unfindable**                  | **Stop and ask the user** — logo is the foundation of brand recognition                                                                         |
| **Product images (physical product) not found** | First try nano-banana-pro AI generation (using official reference) → ask user → honest placeholder (gray block + "product image pending" label) |
| **UI screenshots (digital product) not found**  | Ask user for their own account screenshots → official demo video frames. No mockup generators                                                   |
| **Brand colors completely unfindable**          | Use Design Direction Advisor mode, offer 3 directions with explicit "assumption" labels                                                         |

**Banned**: Silently using CSS silhouettes / generic gradients when assets can't be found. Stop and ask — never fill with generic content.

VALIDATION: `brand-spec.md` exists with logo path + at least one product/UI asset path before writing any HTML.
FALLBACK: Logo unfindable → stop and ask user. Product images unfindable → AI generate using official reference as base, never CSS silhouettes.
