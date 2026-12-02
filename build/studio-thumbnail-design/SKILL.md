---
name: studio-thumbnail-design
description: Design YouTube and blog thumbnails at 1280x720 that read at small sizes: one focal face or object, 3 to 5 word text, contrast checks, A/B variants and export under 2 MB. Triggers: "make a thumbnail", "YouTube thumbnail", "blog cover image", "thumbnail A/B test".
version: "1.0.0"
category: build
platforms: [CLAUDE_CODE, CURSOR, CODEX_CLI]
---

# Thumbnail design

A thumbnail is an ad that is mostly seen at 160 to 360 px wide. Design for that size first and the full size takes care of itself.

## Inputs to agree on

- Video or article title, and the single promise or curiosity the thumbnail must carry. The thumbnail should add to the title, not repeat it.
- Source assets: face photo or frame grab, product shot, logo, brand fonts and colors.
- Channel or site style that must stay consistent across a series.
- Number of variants for testing (2 to 3 is typical for YouTube Test and Compare).
- Placement: YouTube (16:9, 1280x720), blog Open Graph (1200x630), or both.

## Specs

- YouTube: 1280x720 (16:9), JPG, PNG or GIF (non-animated), under 2 MB. Bottom-right corner is covered by the duration badge; keep about 180x70 px clear there.
- Open Graph and blog cards: 1200x630, under 1 MB to load quickly; keep key content within the center 1000x500 because some platforms crop to near square.
- Work at 2560x1440 if you want headroom, then downscale.

## Composition rules

- One focal point: a face with clear emotion or one object, filling 30 to 50 percent of the frame.
- Text: 3 to 5 words, one or two lines, heavy weight sans (for example Inter Black, Montserrat ExtraBold, Anton). Cap height at least 12 percent of image height (about 90 px at 720).
- Three elements maximum: subject, text, one supporting graphic (arrow, before/after, number).
- Separation: subject cut out with a 6 to 12 px outline or a rim of light, background simplified or blurred.
- Color: one dominant hue contrasted with its complement. Avoid red, white and black only on YouTube where the UI already uses them; a saturated yellow, cyan or green stands out.
- Leave the left-to-right reading path clear: face on one side, text on the other.

## Toolchain

- Design: Figma, Photoshop, Affinity Photo, or code (HTML/CSS rendered with Playwright, or Python Pillow) for templated series.
- Cutouts: rembg (`pip install rembg`), Photoshop Select Subject, or remove.bg.
- Batch export and checks: ImageMagick 7 (`magick`), Pillow.

## Workflow

### 1. Pick the frame

Extract candidates from the video at expressive moments:

```bash
ffmpeg -ss 00:01:12 -i video.mp4 -frames:v 1 -q:v 2 frame_0112.jpg
ffmpeg -i video.mp4 -vf "select='gt(scene,0.3)',scale=640:-1" -vsync vfr cand_%03d.jpg
```

Or shoot a dedicated photo with a clear expression and the same lighting as the video.

### 2. Cut out the subject

```bash
rembg i frame_0112.jpg subject.png
```

Check hair edges at 100 percent; fix halos with a 1 px choke or a manual mask.

### 3. Build the layout from code (repeatable series)

```python
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 720
bg = Image.open("background.jpg").convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(8))
canvas = bg.copy()

subj = Image.open("subject.png").convert("RGBA")
subj.thumbnail((int(W * 0.55), H))
# outline: dilate alpha and fill white
alpha = subj.getchannel("A").filter(ImageFilter.MaxFilter(17))
outline = Image.new("RGBA", subj.size, (255, 255, 255, 255))
outline.putalpha(alpha)
x, y = W - subj.width, H - subj.height
canvas.paste(outline, (x, y), outline)
canvas.paste(subj, (x, y), subj)

d = ImageDraw.Draw(canvas)
font = ImageFont.truetype("Anton-Regular.ttf", 140)
for i, line in enumerate(["3X FASTER", "BUILDS"]):
    d.text((60, 140 + i * 160), line, font=font, fill=(255, 221, 0),
           stroke_width=10, stroke_fill=(0, 0, 0))
canvas.save("thumb_a.png")
```

### 4. Check legibility at small sizes

```bash
magick thumb_a.png -resize 320x180 small_a.png
magick thumb_a.png -resize 168x94 tiny_a.png
```

View the tiny version at 100 percent next to real competitor thumbnails (take a screenshot of a search results page). If you cannot read the text or tell what the subject is, simplify.

### 5. Contrast check

Measure the WCAG contrast ratio between text fill and the local background behind it. Aim for at least 4.5:1, ideally 7:1, and always add a stroke or shadow.

```python
def lum(c):
    c = [v / 255 for v in c]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def ratio(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)

print(ratio((255, 221, 0), (20, 20, 30)))  # sample bg color under the text
```

A grayscale check also helps: `magick thumb_a.png -colorspace Gray gray_a.png`. If the subject and text disappear in gray, the design relies on hue alone.

### 6. Make A/B variants

Change one variable per variant so results are attributable: expression, text wording, background color, or object vs face. Name files `thumb_a_face-shock.jpg`, `thumb_b_text-number.jpg`.

### 7. Export

```bash
magick thumb_a.png -resize 1280x720! -strip -colorspace sRGB -sampling-factor 4:2:0 -quality 88 thumb_a.jpg
```

Lower quality in steps of 4 until under 2 MB (usually 200 to 600 KB at q85 to 90). Keep the PNG master.

## Variants

- Series template: fixed layout, color per episode, numbered badge.
- Tutorial: before/after split with an arrow.
- No face available: oversized product or result screenshot with a single bold number.
- Blog OG image: title of up to 8 words is acceptable since it shows larger, plus site logo.

## Quality checks

- Exact dimensions 1280x720 (`magick identify`) and file size under 2 MB.
- Text readable at 168x94 by someone who has not seen it before.
- Contrast ratio of text at least 4.5:1 with stroke present.
- Nothing important in the bottom-right timestamp area.
- sRGB, no embedded huge ICC or EXIF (`-strip`).
- Thumbnail and title tell a coherent story but do not duplicate each other word for word.
- After publishing: compare click-through rate over the first 7 days or use YouTube Test and Compare; keep impressions comparable before concluding.

## Pitfalls and fixes

- Too much text: cut to the one idea; move details to the title.
- Muddy cutout edges: use a higher-resolution source, refine the mask, add an outline.
- Colors shift after upload: export in sRGB, not Display P3 or Adobe RGB.
- Misleading thumbnails hurt retention and can violate platform policy; the image must reflect the content.
- Thin fonts disappear when downscaled: use black or extra-bold weights only.

## Deliverables

- [ ] 2 to 3 variants as JPG under 2 MB, 1280x720
- [ ] Layered master (PSD, Figma or source script) per variant
- [ ] Small-size preview sheet (320 and 168 wide) for review
- [ ] Contrast numbers and a note of the variable each variant tests
- [ ] OG 1200x630 version if the content also lives on a blog
