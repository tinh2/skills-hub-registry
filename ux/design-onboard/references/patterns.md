# design-onboard pattern code

## Signup flow (Flutter)

**Flutter example:**

```dart
class OnboardingFlow extends StatefulWidget {
  @override
  State<OnboardingFlow> createState() => _OnboardingFlowState();
}

class _OnboardingFlowState extends State<OnboardingFlow> {
  final _controller = PageController();
  int _currentPage = 0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            LinearProgressIndicator(value: (_currentPage + 1) / 3),
            Expanded(
              child: PageView(
                controller: _controller,
                physics: NeverScrollableScrollPhysics(),
                onPageChanged: (i) => setState(() => _currentPage = i),
                children: [
                  _WelcomeStep(onNext: _nextPage),
                  _PersonalizeStep(onNext: _nextPage, onSkip: _finish),
                  _ReadyStep(onStart: _finish),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _nextPage() => _controller.nextPage(
    duration: Duration(milliseconds: 300),
    curve: Curves.easeInOut,
  );

  void _finish() => Navigator.pushReplacementNamed(context, '/home');
}
```

## Contextual empty state (Flutter)

**Contextual empty state (Flutter):**

```dart
Widget _buildEmptyState() {
  return Center(
    child: Padding(
      padding: EdgeInsets.all(32),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(Icons.search_off_rounded, size: 80, color: colorScheme.outline),
          SizedBox(height: 24),
          Text(
            'No results for "$query"',
            style: textTheme.titleMedium,
            textAlign: TextAlign.center,
          ),
          SizedBox(height: 8),
          Text(
            'Try a different search term or check the spelling.',
            style: textTheme.bodyMedium?.copyWith(color: colorScheme.outline),
            textAlign: TextAlign.center,
          ),
          SizedBox(height: 24),
          OutlinedButton(
            onPressed: _clearSearch,
            child: Text('Clear search'),
          ),
        ],
      ),
    ),
  );
}
```

## Skeleton screens (CSS and Flutter)

**Web (CSS-only skeleton):**

```css
.skeleton {
  background: linear-gradient(
    90deg,
    oklch(95% 0 0) 25%,
    oklch(90% 0 0) 50%,
    oklch(95% 0 0) 75%
  );
  background-size: 200% 100%;
  animation: skeleton-pulse 1.5s ease-in-out infinite;
  border-radius: 4px;
}

@keyframes skeleton-pulse {
  from {
    background-position: 200% 0;
  }
  to {
    background-position: -200% 0;
  }
}

.skeleton-text {
  height: 16px;
  margin-bottom: 8px;
}
.skeleton-heading {
  height: 24px;
  width: 60%;
  margin-bottom: 16px;
}
.skeleton-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
}
```

**Flutter skeleton:**

```dart
class SkeletonCard extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            SkeletonBox(width: 200, height: 20),
            SizedBox(height: 12),
            SkeletonBox(width: double.infinity, height: 14),
            SizedBox(height: 8),
            SkeletonBox(width: 150, height: 14),
          ],
        ),
      ),
    );
  }
}
```

## Swipe hint (Flutter)

**Swipe hint (Flutter):**

```dart
class SwipeHint extends StatefulWidget {
  final Widget child;
  final String hintKey;

  @override
  State<SwipeHint> createState() => _SwipeHintState();
}

class _SwipeHintState extends State<SwipeHint> with SingleTickerProviderStateMixin {
  late final _controller = AnimationController(
    vsync: this,
    duration: Duration(milliseconds: 800),
  );

  @override
  void initState() {
    super.initState();
    _checkAndShow();
  }

  Future<void> _checkAndShow() async {
    final seen = await OnboardingPrefs.hasSeen(widget.hintKey);
    if (!seen) {
      await Future.delayed(Duration(seconds: 1));
      _controller.forward().then((_) => _controller.reverse());
      OnboardingPrefs.markSeen(widget.hintKey);
    }
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _controller,
      builder: (_, child) => Transform.translate(
        offset: Offset(-40 * _controller.value, 0),
        child: child,
      ),
      child: widget.child,
    );
  }
}
```

## Onboarding state tracking (web and Flutter)

**Web:**

```typescript
interface OnboardingState {
  completedSteps: string[];
  dismissedTips: string[];
  firstSeenAt: string;
  activationComplete: boolean;
}

const ONBOARDING_KEY = "onboarding_state";

function getOnboardingState(): OnboardingState {
  const raw = localStorage.getItem(ONBOARDING_KEY);
  return raw
    ? JSON.parse(raw)
    : {
        completedSteps: [],
        dismissedTips: [],
        firstSeenAt: new Date().toISOString(),
        activationComplete: false,
      };
}

function completeStep(step: string) {
  const state = getOnboardingState();
  if (!state.completedSteps.includes(step)) {
    state.completedSteps.push(step);
    localStorage.setItem(ONBOARDING_KEY, JSON.stringify(state));
  }
}
```

**Flutter:**

```dart
class OnboardingState extends ChangeNotifier {
  static const _prefsKey = 'onboarding_state';
  Set<String> _completedSteps = {};
  Set<String> _dismissedTips = {};

  Future<void> load() async {
    final prefs = await SharedPreferences.getInstance();
    _completedSteps = (prefs.getStringList('${_prefsKey}_steps') ?? []).toSet();
    _dismissedTips = (prefs.getStringList('${_prefsKey}_tips') ?? []).toSet();
    notifyListeners();
  }

  bool hasCompleted(String step) => _completedSteps.contains(step);
  bool hasDismissed(String tip) => _dismissedTips.contains(tip);

  Future<void> completeStep(String step) async {
    _completedSteps.add(step);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setStringList('${_prefsKey}_steps', _completedSteps.toList());
    notifyListeners();
  }
}
```
