# App Builder Templates

## Project layouts (Phase 3)

### Next.js
```
my-app/
  src/
    app/
      layout.tsx          # The wrapper around every page (navigation, footer)
      page.tsx            # Home page
      globals.css         # Global styles
      [feature]/
        page.tsx          # One file per page -- keeps things organized
    components/
      ui/                 # Reusable pieces (buttons, cards, inputs)
      layout/             # Header, footer, sidebar
      [feature]/          # Components specific to a feature
    lib/
      supabase.ts         # Database connection (if needed)
      utils.ts            # Helper functions
      constants.ts        # App name, descriptions, default values
    types/
      index.ts            # Data shape definitions
  public/
    images/               # Logos, icons, photos
  .env.local              # Secret keys (never shared publicly)
  tailwind.config.ts
  package.json
```

### Flutter
```
my_app/
  lib/
    main.dart
    app.dart
    config/
      theme.dart
      routes.dart
      constants.dart
    models/
    services/
    screens/
      [feature]/
        [feature]_screen.dart
        widgets/
    shared/
      widgets/
  test/
  pubspec.yaml
```

### Node.js API
```
my-api/
  src/
    index.ts
    routes/
    services/
    models/
    middleware/
    config/
  test/
  package.json
  .env
```

## What's Next guide (Phase 7)

> ## Your App is Live! Here's What to Do Next
>
> ### Right Now
>
> - [ ] Test everything yourself -- click every button, fill out every form
> - [ ] Share the link with 3-5 friends and ask for honest feedback
> - [ ] Check it on your phone to make sure it looks right
>
> ### This Week
>
> - [ ] Set up Google Analytics (I'll show you how) to see how many people visit
> - [ ] Create social media accounts for your app/business
> - [ ] Write a simple description for sharing: "Check out [App Name] -- it helps you [core value]"
>
> ### When You're Ready to Grow
>
> Here are features you might want to add next (in order of impact):
>
> 1. **[Most impactful feature]** -- [why it matters]
> 2. **[Second feature]** -- [why it matters]
> 3. **[Third feature]** -- [why it matters]
>
> ### How to Make Changes
>
> - To update text or images: [specific instructions]
> - To add a new page: [specific instructions]
> - To change colors or styling: [specific instructions]
> - If something breaks: [what to check first]
>
> ### Getting Users
>
> - Share on social media with a link to your site
> - Ask happy users to spread the word
> - Consider a simple blog or content page for search engine traffic
> - If you want to run ads, Google Ads and Facebook Ads both let you start with $5/day
