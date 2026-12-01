# design-tokens: Flutter and Tailwind token structures

## PHASE 3: FLUTTER TOKEN ARCHITECTURE (if applicable)

### 3.1 ThemeData Token Structure
```dart
// tokens/colors.dart
class AppColors {
  // Reference tokens
  static const primaryHue = 250.0;

  // Generate scale programmatically
  static Color primary(int shade) => Color.fromOKLCH(
    lightness: _lightnessScale[shade]!,
    chroma: _chromaScale[shade]!,
    hue: primaryHue,
  );

  // System tokens
  static ColorScheme lightScheme = ColorScheme(
    primary: primary(500),
    onPrimary: Colors.white,
    primaryContainer: primary(100),
    surface: neutral(50),
    onSurface: neutral(900),
    // ...
  );
}

// tokens/spacing.dart
class AppSpacing {
  static const double xs = 4;
  static const double sm = 8;
  static const double md = 16;
  static const double lg = 24;
  static const double xl = 32;
  static const double xxl = 48;

  // Semantic spacing
  static const double cardPadding = md;
  static const double pagePadding = lg;
  static const double sectionGap = xl;
}

// tokens/typography.dart
class AppTypography {
  static TextTheme textTheme = TextTheme(
    displayLarge: TextStyle(fontSize: 57, fontWeight: FontWeight.w400, height: 1.12),
    headlineLarge: TextStyle(fontSize: 32, fontWeight: FontWeight.w600, height: 1.25),
    titleLarge: TextStyle(fontSize: 22, fontWeight: FontWeight.w500, height: 1.27),
    bodyLarge: TextStyle(fontSize: 16, fontWeight: FontWeight.w400, height: 1.5),
    labelLarge: TextStyle(fontSize: 14, fontWeight: FontWeight.w500, height: 1.43, letterSpacing: 0.1),
  );
}
```

### 3.2 Extension Methods for Token Access
```dart
extension ThemeExtensions on BuildContext {
  AppColors get colors => Theme.of(this).extension<AppColors>()!;
  AppSpacing get spacing => Theme.of(this).extension<AppSpacing>()!;
}
```

## PHASE 4: TAILWIND TOKEN MAPPING (if applicable)

### 4.1 tailwind.config Tokens
```javascript
// tailwind.config.js
export default {
  theme: {
    colors: {
      primary: {
        50:  'oklch(0.97 0.02 250)',
        100: 'oklch(0.93 0.04 250)',
        // ... full scale
        DEFAULT: 'oklch(0.58 0.21 250)',
      },
      surface: {
        DEFAULT: 'light-dark(oklch(0.99 0 0), oklch(0.15 0 0))',
        raised: 'light-dark(oklch(1 0 0), oklch(0.18 0 0))',
      },
    },
    spacing: {
      // Map to 4px grid
      '0.5': '0.125rem', // 2px
      '1': '0.25rem',    // 4px
      '2': '0.5rem',     // 8px
      '3': '0.75rem',    // 12px
      '4': '1rem',       // 16px
      '6': '1.5rem',     // 24px
      '8': '2rem',       // 32px
      '12': '3rem',      // 48px
      '16': '4rem',      // 64px
    },
    fontSize: {
      xs: ['0.75rem', { lineHeight: '1rem' }],
      sm: ['0.875rem', { lineHeight: '1.25rem' }],
      base: ['1rem', { lineHeight: '1.5rem' }],
      lg: ['1.125rem', { lineHeight: '1.75rem' }],
      xl: ['1.25rem', { lineHeight: '1.75rem' }],
      '2xl': ['clamp(1.5rem, 1.25rem + 1.5vw, 2.25rem)', { lineHeight: '1.3' }],
      '3xl': ['clamp(2rem, 1.5rem + 2vw, 3rem)', { lineHeight: '1.2' }],
    },
    boxShadow: {
      sm: '0 1px 2px oklch(0 0 0 / 0.05)',
      DEFAULT: '0 1px 3px oklch(0 0 0 / 0.1), 0 1px 2px oklch(0 0 0 / 0.06)',
      lg: '0 4px 6px oklch(0 0 0 / 0.07), 0 2px 4px oklch(0 0 0 / 0.06)',
    },
    transitionDuration: {
      fast: '100ms',
      DEFAULT: '200ms',
      slow: '300ms',
      deliberate: '500ms',
    },
    transitionTimingFunction: {
      DEFAULT: 'cubic-bezier(0.4, 0, 0.2, 1)',
      'ease-out': 'cubic-bezier(0, 0, 0.2, 1)',
      bounce: 'cubic-bezier(0.34, 1.56, 0.64, 1)',
    },
  },
};
```

