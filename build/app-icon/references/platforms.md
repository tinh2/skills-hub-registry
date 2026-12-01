# app-icon: per-platform icon application (Phase 3B-3H)

### 3B -- React Native

1. Generate required sizes. Android needs mipmap densities, iOS needs asset catalog sizes.
2. **Android:** Generate and place PNGs in `android/app/src/main/res/`:
   - `mipmap-mdpi/ic_launcher.png` (48x48)
   - `mipmap-hdpi/ic_launcher.png` (72x72)
   - `mipmap-xhdpi/ic_launcher.png` (96x96)
   - `mipmap-xxhdpi/ic_launcher.png` (144x144)
   - `mipmap-xxxhdpi/ic_launcher.png` (192x192)
   For adaptive icons, also generate `ic_launcher_foreground.png` at each density and create `mipmap-anydpi-v26/ic_launcher.xml`.
3. **iOS:** Generate and place PNGs in `ios/<AppName>/Images.xcassets/AppIcon.appiconset/`:
   - 1024x1024 (App Store), 180x180 (60pt@3x), 120x120 (60pt@2x, 40pt@3x), 87x87 (29pt@3x), 80x80 (40pt@2x), 76x76 (76pt@1x), 152x152 (76pt@2x), 167x167 (83.5pt@2x), 58x58 (29pt@2x), 40x40 (20pt@2x), 60x60 (20pt@3x)
   Update `Contents.json` to reference the new files.
4. Alternatively, use `react-native-bootsplash` or `@bam.tech/react-native-make` if already in the project.

### 3C -- Native iOS (Xcode Asset Catalog)

1. Locate the `.xcassets/AppIcon.appiconset/` directory.
2. Generate all required icon sizes (see iOS sizes above).
3. Update `Contents.json` with the correct filenames and size specs.
4. For iOS 18+ dark mode support, add dark and tinted variants to the asset catalog:
   ```json
   {
     "appearances": [{ "appearance": "luminosity", "value": "dark" }],
     "filename": "icon_dark_1024.png",
     "idiom": "universal",
     "platform": "ios",
     "size": "1024x1024"
   }
   ```

### 3D -- Native Android (Mipmap Resources)

1. Generate PNGs at all densities (see sizes in 3B).
2. Place in `app/src/main/res/mipmap-*/`.
3. For adaptive icons (API 26+), create:
   - `mipmap-anydpi-v26/ic_launcher.xml`:
     ```xml
     <?xml version="1.0" encoding="utf-8"?>
     <adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
       <background android:drawable="@color/ic_launcher_background"/>
       <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
     </adaptive-icon>
     ```
   - `values/ic_launcher_background.xml` with the background color.
   - Foreground PNGs at each density in `mipmap-*/ic_launcher_foreground.png`.

### 3E -- Web App (Favicon + PWA)

1. Generate from the 1024x1024 source:
   - `favicon.ico` (multi-size: 16x16, 32x32, 48x48) -- use ImageMagick:
     ```bash
     magick app_icon.png -resize 16x16 icon-16.png
     magick app_icon.png -resize 32x32 icon-32.png
     magick app_icon.png -resize 48x48 icon-48.png
     magick icon-16.png icon-32.png icon-48.png favicon.ico
     ```
   - `icon-192.png` (192x192, for PWA manifest)
   - `icon-512.png` (512x512, for PWA manifest)
   - `apple-touch-icon.png` (180x180)
2. Place in `public/` (or project web root).
3. Update `index.html` `<head>`:
   ```html
   <link rel="icon" href="/favicon.ico" sizes="48x48">
   <link rel="icon" href="/icon-192.png" sizes="192x192" type="image/png">
   <link rel="apple-touch-icon" href="/apple-touch-icon.png">
   ```
4. Update `manifest.json` / `site.webmanifest` if it exists:
   ```json
   {
     "icons": [
       { "src": "/icon-192.png", "sizes": "192x192", "type": "image/png" },
       { "src": "/icon-512.png", "sizes": "512x512", "type": "image/png" }
     ]
   }
   ```

### 3F -- Electron

1. Generate platform-specific icon files:
   - **macOS:** `icon.icns` (use `iconutil` on macOS or `png2icns`):
     ```bash
     mkdir icon.iconset
     sips -z 16 16 app_icon.png --out icon.iconset/icon_16x16.png
     sips -z 32 32 app_icon.png --out icon.iconset/icon_16x16@2x.png
     sips -z 32 32 app_icon.png --out icon.iconset/icon_32x32.png
     sips -z 64 64 app_icon.png --out icon.iconset/icon_32x32@2x.png
     sips -z 128 128 app_icon.png --out icon.iconset/icon_128x128.png
     sips -z 256 256 app_icon.png --out icon.iconset/icon_128x128@2x.png
     sips -z 256 256 app_icon.png --out icon.iconset/icon_256x256.png
     sips -z 512 512 app_icon.png --out icon.iconset/icon_256x256@2x.png
     sips -z 512 512 app_icon.png --out icon.iconset/icon_512x512.png
     sips -z 1024 1024 app_icon.png --out icon.iconset/icon_512x512@2x.png
     iconutil -c icns icon.iconset -o build/icon.icns
     ```
   - **Windows:** `icon.ico` (multi-resolution, 256x256 max):
     ```bash
     magick app_icon.png -resize 256x256 -define icon:auto-resize=256,128,64,48,32,16 build/icon.ico
     ```
   - **Linux:** `icon.png` (512x512)
2. Place in `build/` directory.
3. Reference in Electron's `main.js` / `electron-builder` config:
   ```json
   {
     "build": {
       "icon": "build/icon"
     }
   }
   ```
4. Alternatively, use `electron-icon-builder` if available:
   ```bash
   npx electron-icon-builder --input=app_icon.png --output=build/
   ```

### 3G -- Tauri

1. Use the Tauri icon command:
   ```bash
   npx tauri icon app_icon.png
   ```
   This generates all platform icons automatically in `src-tauri/icons/`.

### 3H -- Windows (.NET / Generic)

1. Generate `icon.ico` with multiple sizes (see Electron Windows section).
2. Place in project root or resources directory.
3. Reference in `.csproj` or resource file as appropriate.
