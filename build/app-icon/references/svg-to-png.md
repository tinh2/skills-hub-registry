# app-icon: SVG to PNG conversion options (Step 2.3)

Try in order of preference.

**Option A -- rsvg-convert (best quality):**
```bash
rsvg-convert -w 1024 -h 1024 app_icon.svg -o app_icon.png
```

**Option B -- ImageMagick:**
```bash
magick -background none -size 1024x1024 app_icon.svg app_icon.png
# or older ImageMagick:
convert -background none -size 1024x1024 app_icon.svg app_icon.png
```

**Option C -- Inkscape CLI:**
```bash
inkscape --export-type=png --export-width=1024 --export-height=1024 app_icon.svg -o app_icon.png
```

**Option D -- Python cairosvg:**
```bash
python3 -c "import cairosvg; cairosvg.svg2png(url='app_icon.svg', write_to='app_icon.png', output_width=1024, output_height=1024)"
```

**Option E -- Chrome/Chromium headless:**
Create a minimal HTML wrapper and screenshot at 1024x1024.

**Option F -- sips (macOS only, limited SVG support):**
```bash
sips -s format png --resampleWidth 1024 app_icon.svg --out app_icon.png
```
