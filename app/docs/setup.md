# Setup on Windows: build the app and run it on a phone

The stack, the tools, the build, the phone, the Android emulator, and opening the project in VS Code and Android Studio. Back to the [app README](../README.md).

## Stack

| Component | Version | Note |
| --- | --- | --- |
| Expo SDK | 58 (`expo` 58.0.26) | prebuild / "bare" workflow, no Expo Go, no EAS |
| React Native | 0.88.1 | New Architecture (the only mode in this version) |
| React | 19.3.0 | |
| ViroReact | `@reactvision/react-viro` 3.2.2 | AR renderer on top of ARCore |
| Expo modules | `expo-file-system` 58.0.14, `expo-build-properties` 58.0.12 | saved server address; cleartext HTTP switch |
| Own native module | `modules/wifi-route` (Kotlin, Android) | keeps the app's connections on Wi-Fi, reports the phone's Wi-Fi address |
| TypeScript | 6.0.x | |
| Android | compileSdk 37, targetSdk 36, minSdk 24 | build-tools 37.0.0, NDK 27.1.12297006 |
| Gradle / AGP | 9.4.1 / 9.2.1 | downloaded by the wrapper |
| JDK | 21 | |

All npm dependencies are pinned to exact versions in `package.json` and locked in
`package-lock.json`. ViroReact 3.2.x requires exactly React Native 0.88 / Expo SDK 58;
the 3.1.x line (React Native 0.86 / Expo SDK 57) was the fallback and was not needed.

Android only: the development machine is Windows. **The AR part needs a real ARCore-capable
phone** in the scanned room. The Android emulator on the PC runs the app's screens and its
connection to the server; whether AR works there was not tried (see
[Android emulator](#android-emulator)).

## Setup on Windows

This folder is one part of the repository; the localization server it talks to is a
separate repository ([BRANDAY/arportal-localization-server](https://github.com/BRANDAY/arportal-localization-server)), linked into this
one as the git submodule `localization-server/`. Clone both with `--recurse-submodules`,
as the [README of the repository](../README.md) shows. The app builds without the
server's folder; it needs a running server only when it is used.

### 1. Tools

- Node.js 24 (npm 11), Git.
- JDK 21, with `JAVA_HOME` pointing at it.
- Android SDK with `ANDROID_HOME` set and `platform-tools` on `PATH` (Android Studio is
  not needed, the command-line tools are enough; it can be used, see
  [Open in VS Code and Android Studio](#open-in-vs-code-and-android-studio)). Required packages:

  ```powershell
  sdkmanager "platform-tools" "platforms;android-37.0" "build-tools;37.0.0" "ndk;27.1.12297006"
  ```

  (about 4 GB; `sdkmanager` asks to accept the SDK licences on a fresh installation).

### 2. Keep the path short

Clone into a short path such as `C:\dev\app`. React Native's native build creates deep
directory trees and fails with "filename too long" errors under long paths. If the
project must live in a long path, enable Win32 long paths once (administrator
PowerShell, then reboot) — this is a system setting and is **not** done by any script
here:

```powershell
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

### 3. Optional: caches on another drive

The Gradle user home grows to several GB. To keep it (and the npm cache) off the system
drive for the current PowerShell session, dot-source `scripts/env.ps1` with a folder of
your choice before the commands below:

```powershell
. .\scripts\env.ps1 -CacheRoot D:\build-caches
```

It only sets `GRADLE_USER_HOME` and `npm_config_cache` for that shell; nothing permanent.

### 4. Install, generate the native project, build

```powershell
npm ci
```

```powershell
npx expo prebuild --platform android --no-install
```

```powershell
cd android; .\gradlew.bat assembleDebug --console=plain; cd ..
```

The APK is written to `android\app\build\outputs\apk\debug\app-debug.apk`.

- `android/` is **generated** by `expo prebuild` from `app.json` and the config plugins
  and is git-ignored. Do not edit it; change `app.json` or `plugins/` and run prebuild
  again (`npm run prebuild:clean` regenerates it from scratch).
- Measured on the development laptop (i7-8750H, 16 GB RAM, another CPU-heavy job running
  at the same time): the first build took **23 min** (downloads the Gradle distribution
  and all dependencies, compiles the native modules); a rebuild after a JavaScript change
  took 2–3 min. The debug APK is about **93 MB** (`arm64-v8a` only, unstripped debug
  libraries, the atrium model 21 MB, Hermes bytecode bundle 2 MB).
- Disk used on that machine, measured after the build: Gradle user home 3.8 GB, npm
  cache 0.5 GB, the three SDK packages 2.6 GB (the NDK alone is 2.3 GB), `node_modules`
  0.8 GB (including the native build output of the modules), the generated `android/`
  folder with its build output 0.9 GB. Have roughly 10 GB free before the first build.
- The debug APK is **self-contained**: the JavaScript bundle is embedded, so the app
  starts without a development server (see `plugins/withAndroidBuildTuning.js`).
- Build limits written by that plugin into `android/gradle.properties`: Gradle heap
  3 GB, 4 workers, native code for `arm64-v8a` only. Change them in `app.json`.
- Gradle keeps a daemon alive after the build (up to 3 GB RAM); stop it with
  `cd android; .\gradlew.bat --stop`.

### 5. Phone

1. An Android phone from Google's [ARCore supported devices](https://developers.google.com/ar/devices)
   list with **Google Play Services for AR** installed/updated from the Play Store.
2. Enable developer mode (Settings → About phone → tap *Build number* 7 times), then
   Settings → Developer options → **USB debugging**. On Xiaomi/Redmi/POCO also enable
   *Install via USB*.
3. Connect by USB, accept the "Allow USB debugging" prompt, check that `adb devices`
   lists the phone as `device`.
4. Install and start:

   ```powershell
   adb install -r android\app\build\outputs\apk\debug\app-debug.apk
   ```

   ```powershell
   adb shell monkey -p hr.fesb.arportal -c android.intent.category.LAUNCHER 1
   ```

5. Grant the camera permission when the app asks. (If the app was started while the
   screen was locked, the dialog appears once the phone is unlocked and the app is in
   front; a *Grant camera access* button is shown as well.)
6. Logs of the app (the on-screen event log is mirrored to logcat with the `[portal]`
   prefix):

   ```powershell
   adb logcat -s ReactNativeJS:V AndroidRuntime:E
   ```

   or everything the app process prints (native renderer included):

   ```powershell
   adb logcat --pid=$(adb shell pidof hr.fesb.arportal)
   ```

   The log names every screen the user opens (`screen: scan (after scanPrepare)`), the
   mode the app started in, the camera permission, how a scan ended, the upload by
   quarters and the sheets shown over the camera, besides what the server connection,
   the search for the room and the door report. While the phone is connected to a
   server, the same lines go to it (`work/device-logs/<device id>.jsonl` on the server
   PC and its panel at `/ui`), so a session can be read without a cable.
7. After a test, everything the app keeps on the phone is copied to the PC with one
   command, in Git Bash (PowerShell damages binary output of `adb`):

   ```
   bash scripts/pull-device-data.sh <output folder> [--captures]
   ```

   It saves the app's lines from logcat, a list of the app's files, its settings and
   the measurement records (`files/measurements`), and with `--captures` the room
   scans themselves (`files/captures`, 100-300 MB each; the app never deletes a
   finished scan). It changes nothing on the phone. Written on 2026-11-21, **not yet
   run against a phone**.

### Development loop (optional)

With the phone on USB, start Metro and forward its port; the debug build loads the
bundle from Metro when it is reachable and falls back to the embedded one otherwise
(starting from the embedded bundle is confirmed on a device; Metro taking priority is
standard React Native behaviour and has not been tried here):

```powershell
adb reverse tcp:8081 tcp:8081
```

```powershell
npx expo start
```

Other scripts: `npm run typecheck` (TypeScript), `npm test` (212 unit tests of the pure
modules, run in Node), `npm run build:android` (the Gradle build above),
`npm run e2e:server` (the app's client against a real server,
[without a phone](scenario.md#end-to-end-check-without-a-phone)), `npm run measure:report` (summary of the
[door measurements](scenario.md#measuring-where-the-door-stands)), `npm run assets` (regenerate
textures and the simple door model).

### Open in VS Code and Android Studio

**Visual Studio Code** — for the app's code (TypeScript, React Native, ViroReact).

1. Open the file `vr-fesb.code-workspace` in the repository root (the app and the server in
   one window), or *File → Open Folder…* → this `app` folder.
2. Run `npm ci` once in `app`; type checking and completion work after that.
3. VS Code offers the recommended extension *React Native Tools* (optional).
4. Work loop: edit, then `npm run typecheck` and `npm test` in the terminal of VS Code, then
   build and install as in steps 4–5 above, or use the development loop with Metro.
5. One key in the workspace: **Ctrl+Shift+B** starts the server (with its panel), waits until it
   answers, then builds the debug APK, installs it on the phone connected over USB and starts the
   app. *Run and Debug* (F5) has the same as *Demo: server, then the app on the phone*, and the app
   alone as *App: build, install and start on the phone*. Both run
   [`scripts/run-on-phone.ps1`](../scripts/run-on-phone.ps1), which checks the phone before it builds.

**Android Studio** — for the native side: Gradle build, installing on the phone, Logcat,
debugging native code.

1. Run once in `app`: `npm ci` and `npx expo prebuild --platform android --no-install`. The
   `android` folder is generated by that command and is not in git.
2. Android Studio → *Open* → choose **`app\android`** (not `app`).
3. *Settings → Build, Execution, Deployment → Build Tools → Gradle → Gradle JDK*: JDK 21
   (the same as `JAVA_HOME`). Android Studio 2026.2 brings its own Java 25; the command-line
   build uses 21, so pick 21 to share one build. If the command-line builds used
   `scripts/env.ps1 -CacheRoot <folder>`, set *Gradle user home* on the same page to
   `<folder>\gradle-home`; otherwise Android Studio downloads all dependencies again into
   `%USERPROFILE%\.gradle` (about 4 GB). A user environment variable `GRADLE_USER_HOME` with
   that folder does the same for Android Studio, VS Code and every terminal at once.
4. Wait for the Gradle sync; the first one downloads a lot (see the build times above). The
   React Native Gradle plugin calls Node.js. If the sync says that `node` is not found, start
   Android Studio from a terminal in which `node -v` works.
5. Pick the phone in the device list and press *Run 'app'*. Android Studio builds the same
   debug APK as `gradlew assembleDebug` and installs it. The JavaScript bundle is embedded,
   so Metro is not needed. When Metro runs (development loop above), the app takes the
   JavaScript from it.
6. *Logcat*: filter `package:hr.fesb.arportal`, or the tag `ReactNativeJS` for the app's own
   lines.

Do not edit files under `android/` in Android Studio: `expo prebuild` writes them again. Change
`app.json` or `plugins/` instead. The *SDK Manager* of Android Studio can install the SDK
packages listed in step 1.

### Android emulator

For trying the screens without a phone. The AR scene is not the point here: the emulator's
camera shows a built-in virtual room, which the server does not know. The emulator is x86_64;
the app is built for `arm64-v8a` only, and the Android 16 image runs it by translating ARM
code (`ro.dalvik.vm.native.bridge=libndk_translation.so` in its `build.prop`). ViroReact has
no x86_64 renderer, so this translation is also the only way its scenes can start there.

1. **Hardware virtualization.** The emulator runs only with Intel VT-x (AMD-V) switched on in
   the BIOS/UEFI. Check: `systeminfo` → *Virtualization Enabled In Firmware: Yes*. On the
   development laptop it is *No* and stays so (its power settings are managed with Intel XTU),
   so there the app runs only on the phone; the emulator packages were installed and removed
   again on 24 November. On another PC: BIOS → *Advanced* → *CPU Configuration* → *Intel
   Virtualization Technology* → *Enabled*.
2. **A hypervisor for the emulator**, after step 1: run, as administrator,
   `%LOCALAPPDATA%\Android\Sdk\extras\google\Android_Emulator_Hypervisor_Driver\silent_install.bat`
   (or turn on *Windows Hypervisor Platform* in *Turn Windows features on or off*). Check:
   `& "$env:ANDROID_HOME\emulator\emulator.exe" -accel-check`.
3. **SDK packages**: `emulator`,
   `system-images;android-36;google_apis_playstore;x86_64`,
   `extras;google;Android_Emulator_Hypervisor_Driver`.
4. **The virtual phone** `AR_Portal_API_36` (Pixel 10, Android 16 with Google Play, 2 GB RAM,
   back camera = virtual scene) — made with
   `avdmanager create avd -n AR_Portal_API_36 -k "system-images;android-36;google_apis_playstore;x86_64" -d pixel_10`,
   then `hw.camera.back=virtualscene` and `hw.ramSize=2048` in its `config.ini`; or in Android
   Studio, *Device Manager* → *+*.
5. **Start it**: `& "$env:ANDROID_HOME\emulator\emulator.exe" -avd AR_Portal_API_36`, or
   *Device Manager* → ▶ in Android Studio. **Run the app**: Ctrl+Shift+B in VS Code
   (`scripts/run-on-phone.ps1` takes the emulator when no phone is connected; `-Emulator`
   prefers it), or *Run 'app'* in Android Studio with the emulator chosen.
6. **The server** on the same PC is `http://10.0.2.2:8077` from inside the emulator (the
   emulator's name for the PC); type it in if *Find automatically* does not find it.
7. **ARCore** in the emulator needs *Google Play Services for AR* from the Play Store in the
   emulator (after signing in). Its emulator build is x86, the app's AR code is translated ARM
   code, so AR may well not start there; the app itself starts without ARCore (optional in the
   manifest) and shows its screens. Not tried yet.

## Both projects in one VS Code window

The file [`vr-fesb.code-workspace`](../../vr-fesb.code-workspace) opens both projects in one
**Visual Studio Code** window: double-click it, or *File → Open Workspace from File…*. VS Code
then offers the recommended extensions (Python, React Native Tools). **Ctrl+Shift+B** (or F5,
*Demo: server, then the app on the phone*) starts the server with its panel and then builds, installs
and starts the app on the phone connected over USB. *Terminal → Run Task…* lists the separate
commands: type check and unit tests of the app, build the debug APK, install it on the phone
and start it, Metro, the phone's log, start the server with its panel, the server's tests and its
connection check. How to work on each project:

- **App** — edit the TypeScript in VS Code; build and run with the commands of
  [Setup on Windows](#setup-on-windows), or open the generated native project in
  **Android Studio** as described in
  [Open in VS Code and Android Studio](#open-in-vs-code-and-android-studio).
- **Server** — VS Code with the Python extension, interpreter from the server's environment; see
  [Open in VS Code](https://github.com/BRANDAY/arportal-localization-server/blob/main/docs/guide.md#open-in-vs-code) in the
  server's user guide.
