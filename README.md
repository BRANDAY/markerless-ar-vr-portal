# Markerless AR-to-VR Portal

![A visitor walks through a historic building holding up a phone: on its screen a doorway opens in the real stone wall onto the building's lost interior](docs/images/preview.png)

An Android app that shows a virtual doorway in augmented reality. Through it the visitor sees a virtual room,
walks into it for real and comes back out - and the doorway stands at the same real-world place in every session,
**without markers, QR codes, GPS or placing it by hand**: a self-hosted server recognises the room that was
scanned before. A proof of concept for a university assignment at FESB.

**App:** React Native 0.88 · Expo SDK 58 · ViroReact 3.2 on ARCore · Android &nbsp;|&nbsp;
**Server:** Python 3.13 · FastAPI · ALIKED + LightGlue · COLMAP

## Two projects

| Project | What it is | Where |
|---|---|---|
| **App** (this repository) | The Android app: AR scene, walk-through portal, staff and visitor modes | [`app/`](app/README.md) |
| **Localisation server** | Builds a map of a room from a recording and tells the phone where the room is; runs on a PC in the same Wi-Fi | [arportal-localization-server](https://github.com/BRANDAY/arportal-localization-server), here as the submodule `localization-server/` |

```powershell
git clone --recurse-submodules https://github.com/BRANDAY/markerless-ar-vr-portal.git
```

Cloned without `--recurse-submodules`? `git submodule update --init` fills the `localization-server/` folder.

## Quick start

On a Windows PC with an ARCore-capable Android phone:

1. **Server:** in `localization-server/` run `uv sync` once, then double-click `Start AR Portal Server.cmd`. Its
   window shows the address for the app ([server guide](https://github.com/BRANDAY/arportal-localization-server/blob/main/docs/guide.md)).
2. **App:** install Node.js 24, JDK 21 and the Android SDK ([setup](app/docs/setup.md)), connect the phone over USB,
   open `vr-fesb.code-workspace` in VS Code and press **Ctrl+Shift+B**: it starts the server, then builds the app,
   installs it on the phone and starts it.
3. **Use it:** phone and PC on the same Wi-Fi. In staff mode, scan the room (a 1-2 minute walk), wait for the map,
   place the door and save it. In visitor mode, any phone gets the door back in the same place.

## How it works

A staff member scans the room once with the app; the server builds a 3D map of it, and the staff member places the
door, which is saved in the room's own coordinates. Later, any phone that opens the app sends the server a short clip
with its ARCore camera poses. The server recognises the room, aligns its map with that phone's AR world and returns
where the door is; the app puts the portal there. The app finds the server on the Wi-Fi by itself, and works through a
small `LocalizationProvider` interface, so a ready-made cloud service could take the server's place.

The diagrams follow the [C4 model](https://c4model.com/): each level zooms into the one before it. The server's own
containers and components are drawn in [its README](https://github.com/BRANDAY/arportal-localization-server#how-it-works).

### Level 1 · System context

![C4 level 1: a staff member and a visitor use the Markerless AR-to-VR Portal; it relies on ARCore on the phone, and could use cloud localisation services, which were prepared but never run](docs/images/c4-context.png)

### Level 2 · Containers

![C4 level 2: the mobile app on the phone with its storage; the localisation server on a PC with the room maps; ARCore and the optional cloud services outside](docs/images/c4-containers.png)

### Level 3 · Components of the mobile app

![C4 level 3: the folders of app/src - server connection, room scan, localisation provider, AR scene, screens, app state, door placer, portal, texts and spaces, measurement mode - and how the door gets from the server into the camera view](docs/images/c4-app-components.png)

What every file does: [architecture of the app](app/docs/architecture.md).

## Status

Checked on a Xiaomi 14 Ultra in a real living room, 21-23 November 2026:

| Task | State |
|---|---|
| 1. AR app with camera and 3D objects | Done: camera, ARCore tracking, the floor and 3D objects work on the phone |
| 2. Recognise the scanned room without markers | Done: of 32 attempts in three runs, all 11 in which the camera faced the scanned room were recognised; the 20 rejected were views not in the map |
| 3. The door at the same place in every session | Done: after 5 of 5 restarts the door was at its saved place; frames of one clip agree within a few centimetres. Not yet measured with a tape |
| 4. Through the door into the virtual room and back | Done: the Sponza atrium is seen through the doorway; walking in and out works |
| 5. Tests: restart, angles, lighting, tracking loss | Observed in the runs: restarts, views from 1.1-3.2 m, daylight against a map made under lamps, loss of tracking. The measured trials of the [test protocol](app/docs/test-protocol.md) are not done yet |

Known weak point: inside the virtual room, next to smooth glass, ARCore can lose or quietly re-correct its tracking,
and the door may then be off on the way back; the app now checks the door after every way out and offers
"Find the door again" (installed on the phone, not tried there yet). Everything in detail: the [assignment report](docs/reports/professor-report.pdf) and the
[status notes](app/docs/status.md).

## Documentation

All documents are in English.

| | Document | What is in it |
|---|---|---|
| **Reports** | [Assignment report](docs/reports/professor-report.pdf) ([HTML](docs/reports/professor-report.html)) | Tasks 1-5: what was done, the results, why a self-hosted server instead of Advanced VPS, the limitations, where each algorithm is in the code |
| | [Methods comparison](docs/reports/methods-comparison.pdf) ([HTML](docs/reports/methods-comparison.html)) | The methods for recognising a room and building its 3D map side by side, with our own measurements |
| **App** | [Setup on Windows](app/docs/setup.md) | Tools, build, phone, Android emulator, VS Code and Android Studio |
| | [The interface](app/docs/interface.md) | Staff and visitor modes, scanning, placing the door, developer tools |
| | [The scenario](app/docs/scenario.md) | Connecting to the server, scanning a room, putting the door in the doorway, keeping it in place |
| | [Architecture](app/docs/architecture.md) | Every file, the provider interface, how the portal works, assets and licences |
| | [Test protocol](app/docs/test-protocol.md) · [Capture format](app/docs/capture-format.md) · [Demo video](app/docs/demo-video.md) | The checks of Task 5; what a room scan contains; the shot list |
| | [Status notes](app/docs/status.md) | What was checked on the phone, when, and what is not verified |
| **Product** | [Concept](docs/product/product-concept.md) · [Competitors](docs/product/competitors.md) · [Interface spec](docs/product/ui-spec.md) · [Mockups](docs/product/mockups/index.html) · [Summary](docs/product/summary.md) | Who the app is for, what exists already, the screens |
| **Research** | [Tools survey](docs/research/tools-comparison.md) | The tools for markerless persistent AR, written before the work started |
| | [Cloud connection plan](docs/cloud/cloud-connection.md) | ReactVision Advanced VPS as a second way to hold the door (not tried) |
| **Server** | [Its README and docs](https://github.com/BRANDAY/arportal-localization-server) | Install, run, API, maps, measured numbers |

The pictures: [`preview.svg`](docs/images/preview.svg) (the top one) and
[`make_diagrams.py`](docs/images/make_diagrams.py), which draws the C4 diagrams.
