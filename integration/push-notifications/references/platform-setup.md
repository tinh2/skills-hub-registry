# Push notifications: SDK install and credential setup

## PHASE 2: CLIENT SDK INSTALLATION

Step 2.1 — Install Client SDK

Based on platform and provider:

**Flutter + FCM:**
```
flutter pub add firebase_messaging firebase_core
flutter pub add flutter_local_notifications  # for foreground display
```
Ensure firebase_core is initialized in main.dart.
Run `flutterfire configure` if Firebase is not yet configured.

**React Native + FCM:**
```
npm install @react-native-firebase/app @react-native-firebase/messaging
cd ios && pod install
```

**Expo + Expo Notifications:**
```
npx expo install expo-notifications expo-device expo-constants
```

**Web + FCM:**
```
npm install firebase
```
Create `public/firebase-messaging-sw.js` service worker.

**Native iOS + APNs:**
- Enable Push Notifications capability in Xcode
- Enable Background Modes > Remote notifications
- No SDK install needed — uses UserNotifications framework

**OneSignal (any platform):**
- Flutter: `flutter pub add onesignal_flutter`
- React Native: `npm install react-native-onesignal`
- Web: Include OneSignal SDK script

Step 2.2 — Install Server SDK

On the backend (for sending notifications):

**FCM (via firebase-admin):**
- Node.js: `npm install firebase-admin`
- Python: `pip install firebase-admin`

**APNs (direct):**
- Node.js: `npm install apn` or `npm install @parse/node-apn`
- Python: `pip install apns2`

**OneSignal:**
- Node.js: `npm install @onesignal/node-onesignal`
- Python: `pip install onesignal-sdk`

## PHASE 3: CREDENTIAL CONFIGURATION

Step 3.1 — Configure Provider Credentials

**FCM:**
- Download the Firebase service account key JSON from Firebase Console
- Store the path in GOOGLE_APPLICATION_CREDENTIALS env var
- OR embed the key fields as individual env vars:
  ```
  FIREBASE_PROJECT_ID=
  FIREBASE_PRIVATE_KEY=
  FIREBASE_CLIENT_EMAIL=
  ```
- For web: Add VAPID key for web push
  ```
  NEXT_PUBLIC_FIREBASE_VAPID_KEY=
  ```

**APNs:**
- Generate APNs Auth Key (.p8) from Apple Developer Console
- Store credentials:
  ```
  APNS_KEY_ID=
  APNS_TEAM_ID=
  APNS_KEY_PATH=./certs/AuthKey.p8
  APNS_BUNDLE_ID=com.yourapp.id
  ```

**OneSignal:**
- Create app in OneSignal dashboard
- Store credentials:
  ```
  ONESIGNAL_APP_ID=
  ONESIGNAL_API_KEY=
  ```

Add all variables to .env.example with descriptions.

Step 3.2 — Platform-Specific Configuration

**Flutter / Android:**
- Verify google-services.json exists in android/app/
- Verify AndroidManifest.xml has notification permissions and default channel
- Add to AndroidManifest.xml:
  ```xml
  <uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
  <meta-data android:name="com.google.firebase.messaging.default_notification_channel_id"
             android:value="default_channel"/>
  ```

**Flutter / iOS:**
- Verify GoogleService-Info.plist exists in ios/Runner/
- Verify push notification capability is enabled in Xcode signing
- Add APNs capability in the Runner.entitlements file

**React Native / Android:**
- Verify google-services.json in android/app/
- Verify build.gradle applies google-services plugin

**React Native / iOS:**
- Verify GoogleService-Info.plist in ios/ project
- Verify push notification capability in Xcode

**Web:**
- Create firebase-messaging-sw.js in public/ directory:
  ```js
  importScripts('https://www.gstatic.com/firebasejs/10.x/firebase-app-compat.js');
  importScripts('https://www.gstatic.com/firebasejs/10.x/firebase-messaging-compat.js');
  firebase.initializeApp({ /* config */ });
  const messaging = firebase.messaging();
  messaging.onBackgroundMessage((payload) => {
    self.registration.showNotification(payload.notification.title, {
      body: payload.notification.body,
      icon: '/icon-192x192.png',
    });
  });
  ```


## Permission request code (Step 5.1)

**Flutter:**
```dart
final messaging = FirebaseMessaging.instance;
final settings = await messaging.requestPermission(
  alert: true, badge: true, sound: true,
  provisional: false,  // set true for quiet notifications on iOS
);
if (settings.authorizationStatus == AuthorizationStatus.authorized) {
  final token = await messaging.getToken();
  // Send token to backend
}
```

**React Native:**
```javascript
const authStatus = await messaging().requestPermission();
if (authStatus === messaging.AuthorizationStatus.AUTHORIZED) {
  const token = await messaging().getToken();
  // Send token to backend
}
```

**Web:**
```javascript
const permission = await Notification.requestPermission();
if (permission === 'granted') {
  const token = await getToken(messaging, { vapidKey: VAPID_KEY });
  // Send token to backend
}
```

