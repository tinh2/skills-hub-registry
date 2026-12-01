# Flutter Adaptive Patterns

### 4.1 Adaptive Layout Pattern

```dart
class AdaptiveLayout extends StatelessWidget {
  final Widget mobile;
  final Widget? tablet;
  final Widget? desktop;

  const AdaptiveLayout({
    required this.mobile,
    this.tablet,
    this.desktop,
  });

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        if (constraints.maxWidth >= Breakpoints.expanded && desktop != null) {
          return desktop!;
        }
        if (constraints.maxWidth >= Breakpoints.medium && tablet != null) {
          return tablet!;
        }
        return mobile;
      },
    );
  }
}
```

### 4.2 Adaptive Navigation (Flutter)

```dart
class AdaptiveShell extends StatelessWidget {
  final int selectedIndex;
  final ValueChanged<int> onDestinationSelected;
  final List<NavigationDestination> destinations;
  final Widget body;

  const AdaptiveShell({
    required this.selectedIndex,
    required this.onDestinationSelected,
    required this.destinations,
    required this.body,
  });

  @override
  Widget build(BuildContext context) {
    final width = MediaQuery.sizeOf(context).width;

    // Desktop: NavigationDrawer
    if (width >= Breakpoints.expanded) {
      return Row(
        children: [
          NavigationDrawer(
            selectedIndex: selectedIndex,
            onDestinationSelected: onDestinationSelected,
            children: [
              const SizedBox(height: 16),
              ...destinations.map((d) => NavigationDrawerDestination(
                icon: d.icon,
                selectedIcon: d.selectedIcon,
                label: Text(d.label),
              )),
            ],
          ),
          Expanded(child: body),
        ],
      );
    }

    // Tablet: NavigationRail
    if (width >= Breakpoints.medium) {
      return Row(
        children: [
          NavigationRail(
            selectedIndex: selectedIndex,
            onDestinationSelected: onDestinationSelected,
            labelType: NavigationRailLabelType.selected,
            destinations: destinations.map((d) => NavigationRailDestination(
              icon: d.icon,
              selectedIcon: d.selectedIcon ?? d.icon,
              label: Text(d.label),
            )).toList(),
          ),
          const VerticalDivider(width: 1),
          Expanded(child: body),
        ],
      );
    }

    // Mobile: BottomNavigationBar
    return Scaffold(
      body: body,
      bottomNavigationBar: NavigationBar(
        selectedIndex: selectedIndex,
        onDestinationSelected: onDestinationSelected,
        destinations: destinations,
      ),
    );
  }
}
```

### 4.3 Adaptive Grid (Flutter)

```dart
class AdaptiveGrid extends StatelessWidget {
  final List<Widget> children;
  final double minItemWidth;
  final double spacing;

  const AdaptiveGrid({
    required this.children,
    this.minItemWidth = 300,
    this.spacing = 16,
  });

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        final crossAxisCount = (constraints.maxWidth / minItemWidth).floor().clamp(1, 6);

        return GridView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: crossAxisCount,
            mainAxisSpacing: spacing,
            crossAxisSpacing: spacing,
            childAspectRatio: 1.2,
          ),
          itemCount: children.length,
          itemBuilder: (context, index) => children[index],
        );
      },
    );
  }
}
```

### 4.4 Adaptive Detail View (Master-Detail)

```dart
class MasterDetailLayout extends StatelessWidget {
  final Widget masterList;
  final Widget? detailView;
  final VoidCallback? onBackPressed;

  const MasterDetailLayout({
    required this.masterList,
    this.detailView,
    this.onBackPressed,
  });

  @override
  Widget build(BuildContext context) {
    final width = MediaQuery.sizeOf(context).width;

    // Wide: side-by-side
    if (width >= Breakpoints.medium) {
      return Row(
        children: [
          SizedBox(
            width: 360,
            child: masterList,
          ),
          const VerticalDivider(width: 1),
          Expanded(
            child: detailView ?? const Center(
              child: Text('Select an item'),
            ),
          ),
        ],
      );
    }

    // Narrow: stack with navigation
    if (detailView != null) {
      return WillPopScope(
        onWillPop: () async {
          onBackPressed?.call();
          return false;
        },
        child: detailView!,
      );
    }

    return masterList;
  }
}
```

### 4.5 Responsive Padding and Spacing (Flutter)

```dart
extension ResponsiveContext on BuildContext {
  double get screenWidth => MediaQuery.sizeOf(this).width;

  EdgeInsets get adaptivePadding {
    if (screenWidth >= Breakpoints.expanded) {
      return const EdgeInsets.symmetric(horizontal: 48, vertical: 24);
    }
    if (screenWidth >= Breakpoints.medium) {
      return const EdgeInsets.symmetric(horizontal: 32, vertical: 20);
    }
    return const EdgeInsets.symmetric(horizontal: 16, vertical: 16);
  }

  double get adaptiveMaxWidth {
    if (screenWidth >= Breakpoints.large) return 1200;
    if (screenWidth >= Breakpoints.expanded) return 960;
    return double.infinity;
  }
}

// Usage:
Padding(
  padding: context.adaptivePadding,
  child: ConstrainedBox(
    constraints: BoxConstraints(maxWidth: context.adaptiveMaxWidth),
    child: content,
  ),
)
```
