# Frontend Stack Conventions

**Frontend — React / Next.js:**
- TypeScript strict, Next.js App Router (or Pages if specified)
- State: Zustand, TanStack Query, or React Context
- Styling: Tailwind CSS or CSS Modules
- Structure: `src/app/` (routes), `src/components/`, `src/lib/`, `src/hooks/`, `src/types/`

**Frontend — Vue / Nuxt:**
- TypeScript, Nuxt 3 with Composition API
- State: Pinia, data fetching via useFetch/useAsyncData
- Structure: `pages/`, `components/`, `composables/`, `stores/`, `types/`

**Frontend — React Native:**
- TypeScript, Expo (managed or bare), React Navigation
- State: Zustand or TanStack Query
- Structure: `src/screens/`, `src/components/`, `src/navigation/`, `src/hooks/`, `src/services/`

**Frontend — Flutter:**
- Follow `/flutter` skill conventions exactly (Riverpod, GoRouter, Dio, Material 3)
