# Mobile reference patterns (React Native, Swift/iOS, Kotlin/Android)

Used by the broken-links skill when mobile stacks are detected.

## Extraction patterns

**React Native-specific references:**
- `require('./image.png')` — bundled asset imports (Metro resolver)
- `source={{ uri: '...' }}` — Image component URI references
- `<Image source={require('...')}` — static image requires
- Native module links: `NativeModules.ModuleName` — verify native module exists
- Navigation route names: `navigation.navigate('ScreenName')` — verify screen is registered
- Deep link paths in `linking` config — verify routes match registered screens
- `react-native.config.js` asset paths and dependency references

**Swift/iOS-specific references:**
- `UIImage(named: "asset-name")` — verify asset exists in .xcassets
- `Bundle.main.path(forResource:)` — verify bundled resource exists
- `#imageLiteral(resourceName:)` — verify image literal references
- Storyboard/XIB references: `instantiateViewController(withIdentifier:)` — verify ID exists
- `NSLocalizedString("key", ...)` — verify key exists in .strings files
- `@IBOutlet` / `@IBAction` — verify Interface Builder connections (check storyboard XML)
- Info.plist URL scheme and deep link references
- Swift Package Manager dependencies in `Package.swift` — verify targets/products exist
- CocoaPods: verify `Podfile` references resolve to valid pods

**Kotlin/Android-specific references:**
- `R.drawable.name`, `R.string.name`, `R.layout.name` — verify resource exists in res/
- `getString(R.string.key)` — verify string resource key
- `setContentView(R.layout.name)` — verify layout XML exists
- `Intent(this, ActivityName::class.java)` — verify Activity is declared in AndroidManifest.xml
- Navigation component: `R.id.nav_graph`, `findNavController().navigate(R.id.action_name)` — verify nav graph actions
- `@DrawableRes`, `@StringRes` — trace annotated params to verify resources
- Gradle module references: `implementation project(':module')` — verify module exists
- `BuildConfig.FIELD_NAME` — verify field in build.gradle buildConfigField

## Fix strategies

**Fix Strategy 6: React Native Resolution**
For BROKEN_RESOURCE, BROKEN_ROUTE in React Native projects:
- Missing image require: search for the asset in all asset directories, check metro.config.js asset resolution
- Broken navigation route: grep for screen registration (e.g., `Screen name="X"`) and suggest the correct name
- Broken native module: check if the module is linked in react-native.config.js or Podfile/build.gradle
- Broken deep link: cross-reference linking config with registered navigator routes

**Fix Strategy 7: iOS/Swift Resolution**
For BROKEN_RESOURCE, BROKEN_IB in Swift projects:
- Missing `UIImage(named:)`: search all .xcassets for the image set name, suggest closest match
- Broken storyboard ID: parse storyboard XML for all `storyboardIdentifier` values, find closest match
- Missing localization key: search all .strings/.stringsdict files for the key
- Broken IBOutlet/IBAction: parse storyboard/XIB XML connections, identify orphaned references
- Missing SPM dependency: check Package.swift resolved packages

**Fix Strategy 8: Android/Kotlin Resolution**
For BROKEN_RESOURCE, BROKEN_MANIFEST in Kotlin projects:
- Missing `R.drawable.*`: search res/drawable*/ directories for matching filename
- Missing `R.string.*`: search res/values*/strings.xml for the key
- Missing `R.layout.*`: search res/layout*/ for matching XML file
- Undeclared Activity: check AndroidManifest.xml for activity declaration, suggest adding it
- Broken nav graph action: parse navigation XML, find matching action IDs
- Missing Gradle module: check settings.gradle(.kts) for included modules
