# AR Portal app (Android)

The Android app of the [Markerless AR-to-VR Portal](../README.md). It shows a doorway in augmented reality; through
it the visitor sees a virtual world - the atrium of the Sponza Palace in Dubrovnik - and can walk in and back out.
A staff member scans a room once and places the door; the [localisation server](https://github.com/BRANDAY/arportal-localization-server)
recognises the room later, so every phone gets the door at the same real place.

**React Native 0.88 · Expo SDK 58 · ViroReact 3.2 on ARCore · TypeScript · Android (an ARCore phone for the AR part)**

How the app is built - the C4 diagrams - is in the [main README](../README.md#how-it-works).

## Build and run

Tools: Node.js 24, JDK 21, the Android SDK with `platform-tools`, `platforms;android-37.0`, `build-tools;37.0.0` and
`ndk;27.1.12297006`; keep the project in a short path such as `C:\dev\` (details in [setup](docs/setup.md)). Then, in
this folder:

```powershell
npm ci
npx expo prebuild --platform android --no-install
cd android; .\gradlew.bat assembleDebug --console=plain; cd ..
adb install -r android\app\build\outputs\apk\debug\app-debug.apk
```

The first build takes about 20 minutes and needs about 10 GB of free disk. `scripts\run-on-phone.ps1`, or
**Ctrl+Shift+B** in the VS Code workspace, does the build, the install and the start in one go, and says what is
missing when the phone is not ready. Unit tests: `npm test`.

## Using the app

1. Start the [server](https://github.com/BRANDAY/arportal-localization-server#quick-start) on a PC in the same Wi-Fi.
   The app finds it by itself, or takes the address shown in the server's window.
2. **Staff mode:** scan the room - a slow 1-2 minute walk with the door opening in view - and upload it. When the
   map is built, place the door where it should stand and save it.
3. **Visitor mode:** open the app in the room and look around; the door appears where it was saved. Walk through
   it into the atrium and back.

## Documentation

| Document | What is in it |
|---|---|
| [Setup on Windows](docs/setup.md) | The stack, the tools, the build, the phone, the Android emulator, VS Code and Android Studio |
| [The interface](docs/interface.md) | The two modes, scanning, placing the door, the ReactVision connection, developer options and tools |
| [The scenario](docs/scenario.md) | Connecting to the server, scanning a room, the door in the real doorway, keeping it in place, a check without a phone |
| [Architecture](docs/architecture.md) | Every file, the localisation provider interface, how the portal works, assets and licences |
| [Test protocol](docs/test-protocol.md) | The five checks of Task 5, step by step |
| [Capture format](docs/capture-format.md) | What a room scan records and sends to the server |
| [Demo video](docs/demo-video.md) | The shot list of the demo video |
| [Status notes](docs/status.md) | The state on 23 November 2026, and the history of what was checked on the phone |
