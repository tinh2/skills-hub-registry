# wedding-video: asset-manifest

## Asset Manifest

Each asset (photo or video) gets a manifest entry in the config. This tells the skill what the asset contains, how important it is, and where it should appear. Instead of manually placing every photo into acts and scenes, annotate your assets and let the skill auto-place them based on tags, emotion, people, and weight.

```typescript
interface AssetEntry {
  path: string;                    // relative path to file
  type: 'photo' | 'video';
  description: string;             // what's in this asset — Claude uses this for placement
  tags: string[];                  // searchable tags: ['childhood', 'maya', 'portland']
  people: string[];                // who's in it: ['maya', 'sam', 'biscuit']
  weight: 1 | 2 | 3 | 4 | 5;     // importance: 1=filler, 3=good, 5=hero moment
  emotion: string;                 // emotional tone: 'nostalgic', 'joyful', 'intimate', 'triumphant'
  act?: string;                    // force into specific act: 'two-worlds', 'adventure', etc.
  duration?: number;               // suggested screen time in seconds (higher weight = longer)
  kenBurns?: 'zoom-in' | 'zoom-out' | 'pan-left' | 'pan-right' | 'drift';
  notes?: string;                  // special instructions: "this is THE proposal moment"
}

interface AssetManifest {
  assets: AssetEntry[];
  defaults: {
    weight: number;                // default weight for unweighted assets
    durationByWeight: {            // screen time mapping
      1: number; // 2s — filler
      2: number; // 3s — supporting
      3: number; // 4s — standard
      4: number; // 5s — featured
      5: number; // 7s — hero moment
    };
  };
}
```

### How Weights Work

| Weight | Role | Screen Time | Position | Effects |
|--------|------|-------------|----------|---------|
| 5 — Hero | The defining moment | 6-8s | Beat drop, act climax, or finale | Slow zoom, full frame, extra glow |
| 4 — Featured | Key memory | 4-6s | Act transitions, emotional peaks | Ken Burns with gentle effects |
| 3 — Standard | Good photo | 3-4s | Regular sequence | Standard Ken Burns |
| 2 — Supporting | Context/filler | 2-3s | Montage sequences, fast cuts | Quick cuts in beat-synced sections |
| 1 — Background | Nice but not essential | 1-2s | Only if needed to fill time | Flash in montage or mosaic grid |

### Smart Placement Rules

The skill uses tags, emotion, people, and description to auto-place assets:
- Assets tagged `childhood` + person → Act 1 (Two Worlds), placed on the correct side of split-screen
- Assets tagged `relationship` + `early` → Act 2 (Denver/Meeting)
- Assets tagged `trip` or `adventure` → Act 3 (Adventure), beat-synced montage
- Assets tagged `proposal` or emotion `intimate` → Act 4 (The Question)
- Assets tagged `family` or `group` → Act 5 (Tomorrow)
- `weight: 5` assets get placed at the emotional peak of their assigned act
- `weight: 1-2` assets fill the beat-synced montage in Act 3

### Example Manifest

```typescript
const assets: AssetManifest = {
  assets: [
    {
      path: 'photos/maya-childhood-01.jpg',
      type: 'photo',
      description: 'Maya as a toddler in Portland backyard',
      tags: ['childhood', 'portland'],
      people: ['maya'],
      weight: 3,
      emotion: 'nostalgic',
      act: 'two-worlds',
    },
    {
      path: 'photos/proposal-moment.jpg',
      type: 'photo',
      description: 'The exact moment Sam proposed — Maya crying happy tears',
      tags: ['proposal'],
      people: ['maya', 'sam'],
      weight: 5,
      emotion: 'intimate',
      act: 'the-question',
      kenBurns: 'zoom-in',
      notes: 'THE hero shot. Hold this for 7+ seconds at the act climax.',
    },
    {
      path: 'photos/biscuit-hiking.jpg',
      type: 'photo',
      description: 'Biscuit on the hiking trail with mountains behind',
      tags: ['adventure', 'biscuit', 'outdoors'],
      people: ['biscuit'],
      weight: 2,
      emotion: 'joyful',
    },
    {
      path: 'videos/first-dance-clip.mp4',
      type: 'video',
      description: '8 second clip of first dance practice in living room',
      tags: ['relationship', 'dancing'],
      people: ['maya', 'sam'],
      weight: 4,
      emotion: 'intimate',
      duration: 5,
    },
  ],
  defaults: {
    weight: 3,
    durationByWeight: { 1: 2, 2: 3, 3: 4, 4: 5, 5: 7 },
  },
};
```

### Quick Asset Annotation

For users who don't want to write full manifest entries, support a shorthand CSV:

```
path,weight,tags,act,notes
photos/maya-kid-01.jpg,3,childhood;maya,two-worlds,
photos/proposal.jpg,5,proposal,the-question,THE moment
photos/denver-cafe.jpg,4,relationship;early,denver,where they met
videos/biscuit-park.mp4,2,adventure;biscuit,,
```

Generate a starter manifest from existing photos using EXIF data and basic image analysis:

```bash
cd $TOOLKIT
python3 tools/generate_manifest.py --dir photos/ --output manifest.csv
```
