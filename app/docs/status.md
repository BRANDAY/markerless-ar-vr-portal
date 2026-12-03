# Status notes and verification history

> These notes were written while the work went on, from 20 to 23 November 2026, and the older ones are kept as they were: a part that is "not yet seen on a phone" here may have been checked later. The current state is the status table in the [main README](../../README.md#status) and the course reports in [`docs/reports`](../../docs/reports). Back to the [app README](../README.md).

## Status on 23 November 2026 (the latest)

"On the phone" means a Xiaomi 14 Ultra (Android 16, ARCore 1.57); the room is a living room
with an open kitchen, scanned on 22 November.

| Part | State |
|---|---|
| AR scene with camera feed and 3D objects | Done, checked on the phone |
| Walk-through portal, AR ↔ VR switching | Done, checked on the phone: the virtual space is seen through the doorway before entering, the user walks in and back out |
| Virtual space behind the door: atrium of the Sponza Palace (Dubrovnik) with a wooden door casing | Done, seen on the phone |
| Phone ↔ server connection over Wi-Fi | Done, checked on the phone: a visitor's camera opens only after the saved server answered and the link is good (1.6–2.4 s) |
| Localisation server: map building, `/localize`, room plan, coloured 3D model of the room, door editing in the monitoring panel | Done (server 0.8.0); used with the real room on 22–23 November |
| Room scan in the app (guided walk around the room, depth mesh, recording, upload with progress) | Done, checked on the phone: a 2-minute walk was rated "good" by the server (3.9 × 3.4 m covered, looked from −67° to +52°); the map took 21 minutes to build |
| Two modes: staff (scan the room, place and save the door) and visitor (open the app, the door comes from the server) | Done, checked on the phone |
| Door stored once per room on the server and restored by recognition | Checked on the phone: after reopening the app in another room, the door stood in place 11 s after the visitor entered the room; one recognition attempt takes about 3.5 s. The door positions given by the frames of one clip agree within about 2 cm; the real position has not been measured with a tape |
| 3D model and plan of the room | Done: 113 000 vertices, median distance to the map's triangulated points 1.7 cm; 4 walls at right angles. At the frosted sliding doors the suggested opening lies about 0.5 m in front of the real surface, so the door should be checked in the 3D view of the panel before it is saved |
| Keeping the doorway in place | Seen on the phone: inside the virtual space, close to smooth glass, ARCore may lose or silently re-correct its tracking, and the door was then off after the way back. Now the door's place is checked after every way out; a correction larger than 0.5 m / 15° without an announced loss of tracking is not applied, and the visitor has a "Find the door again" button that starts a new AR session (`f36fd5d`, installed on the phone, not yet tried there) |
| Server monitoring panel and phone simulator | Done |
| Ready-made localisation services (ReactVision Advanced VPS, ARCore Cloud Anchors) | Studied from the documentation and the library code; provider code is written but was never run against the services (no paid account), and is not part of the main path |
| Full pass on a real phone in a real room (scan → map → door → restart → door in place) | Done on 22 November |
| Persistence tests (restart, angles, lighting, tracking loss) | Protocol written ([`test-protocol.md`](test-protocol.md)); restart, other positions and tracking loss were observed during the passes, but the measured trials of the protocol and the lighting change have not been run |

## Earlier notes

A mobile app that shows a doorway in augmented reality. Through the doorway the user sees
a virtual world - the atrium of the Sponza Palace in Dubrovnik -, can physically walk
through it into VR and walk back out into AR. The goal of the assignment is that the
doorway appears at the same real-world place in every app session, found without
markers, QR codes or GPS: a staff member scans the room once and a self-hosted server
builds a map and a plan of the room from the recording; the staff member then puts the
door where it should stand and saves it to the server. From then on every phone that
opens the app in that room gets the door from the server, in the same place.

**Where this stands (2026-11-20).** Everything is written and unit-tested. On a phone
(Xiaomi 14 Ultra) these parts have been seen working: the AR scene and the walk-through
portal (with the first, simple room), the connection to the server, the room mesh, the
recording, and the upload with its progress. **Not yet seen on a phone:** a map built
from a real room recording, the doorway in the real opening, finding the room again
after a restart, the atrium and the wooden door casing by eye, and everything about
tracking loss. The details are in [Verified on a device](#verified-on-a-device) and
[Not verified yet](#not-verified-yet); read them before relying on anything.
The product screens added on 2026-11-21 ([The interface](interface.md#the-interface)) have not been
on a phone at all.

**First full pass on a phone, 2026-11-21 (build `5e28ed7`).** The owner scanned a room,
the server built its map (12 min), the door was saved, and after a restart the visitor's
phone put the door back in 48.5 s (8.7 s at best). What did not work, and what was
changed for it, is in [After the first pass on a phone](#after-the-first-pass-on-a-phone);
none of those changes has been on a phone yet.

New here? Go through [Setup on Windows](setup.md#setup-on-windows), then
[The scenario, step by step](scenario.md#the-scenario-step-by-step).

## Status against the assignment

| Task | State |
| --- | --- |
| 1. Camera feed and basic 3D objects in AR | Implemented (`src/ar/PortalARScene.tsx`); camera feed and tracking confirmed on a device |
| 2. Recognise a previously scanned room without markers | **Written; half of it seen on a device.** The app scans the room (planes, room mesh, video with camera poses) and sends the recording to the localization server, which builds the map and the room plan; in a later session a short clip sent to `/localize` finds the room again. Seen on the phone: mesh, recording, upload, build progress, the server's refusal of a one-second recording shown in words. Not seen: a successful build from a phone recording, and finding the room again ([the scenario](scenario.md#the-scenario-step-by-step)) |
| 3. Doorway at the same real-world pose in every session | **Written, not yet run on a device.** A staff member places the door in the scanned room and saves it to the server ([Placing the door](interface.md#placing-the-door)); every later session, on any phone, finds the room through the server and gets the door at that place, with its size (`self-hosted` provider). Against the server on the PC, with a test recording that lies there, the app's client code saves a door and gets it back from `/localize` at the same place, and a door set in a test map comes back 2.3 cm from where it should be ([End-to-end check without a phone](scenario.md#end-to-end-check-without-a-phone)) |
| 4. See a virtual world through the doorway, walk in and back out | Implemented (`src/ar/DoorPortal.tsx`); the walk-through was confirmed on a device with the stage-1 test room, one visual defect at the crossing (see below). The world behind the door is now the atrium of the Sponza Palace with a wooden door casing (`src/environments/`): both load on the phone without an error, **nobody has looked at them yet** |
| 5. Tests: restart, angles, lighting, tracking loss | **Tools and procedure written, tests on a device not started.** What the app does when tracking is lost and comes back, how often it asks the server again and what it does with weak answers is implemented and unit-tested ([Keeping the doorway in place](scenario.md#keeping-the-doorway-in-place)). A measurement mode records every localisation and compares the door with the marked corners of the real opening, in centimetres and degrees ([Measuring where the door stands](scenario.md#measuring-where-the-door-stands)); the procedure for the five checks is in [`docs/test-protocol.md`](test-protocol.md). **No trial has been run on a phone** |

## After the first pass on a phone

On 2026-11-21 the owner went through the whole path on the phone with build `5e28ed7`
(scan, map, door, restart, visitor). The analysis is in the shared notes of the project
(`debrief_first_pass.md`); this is what the app changed for it. **None of it has been seen
on a phone yet.**

| What happened | What the app does now | Where |
| --- | --- | --- |
| Through the doorway only the wood was seen, no world; the space appeared after walking in | The portal's only child is one flat window that samples the transparent texels of `door_frame.png` - the arrangement seen working on build `9cb8a8b`. The wood of the casing is drawn beside the portal as plain objects. Seen from inside the space, the wood shows only through the opening. If the world is still missing: developer option **Door frame** → `simple` | `src/ar/DoorPortal.tsx`, `src/ar/CasingWood.tsx`, `scripts/generate-assets.mjs` |
| A visitor looked around with the camera while the server was not reached; every launch searched the network for 17 s although the address was saved | Visitor mode checks the server **before the camera opens**: the saved address first (the network is searched only when it does not answer), then the quality of the connection, then that the server has a room with a saved door. A failed check is a panel with **Try again**; no look for the room is made. The 17 s were a search started before the saved address had been read | `src/server/visitorCheck.ts`, `src/server/core/linkQuality.ts`, `src/ui/VisitorScreen.tsx` |
| A look was with the busy server for 39 s; after 33 s the app said the server was gone and left the screen | While a clip is with the server no health check is made, so none can be missed; the request itself is given 60 s. After 6 s of waiting the screen says "The server is busy. Waiting for its answer…" | `ServerConnection.hold`, `src/room/roomServer.ts`, `SelfHostedServerProvider.ts` |
| Refusals: the phone looked at the floor, a table top, another room; the screen said "hold still"; after a refusal the app waited 1.5-10 s and stopped after five | One advice at every attempt: "Lift the phone and look around the room slowly" / "Furniture and walls, not the floor." with what the look is doing (looking, sending, the server is checking). While no door is on screen the next look follows at once and the search does not stop; after five answered refusals the session counts against the room. A check of a door that already stands keeps its limits | `SelfHostedServerProvider.ts`, `src/ui/core/arView.ts` |
| A look took about 9 s at best | The clip is 1.2 s instead of 2.5 s | `src/room/roomServer.ts` |
| After walking through the door the place of the door was "checked" from a corridor the map does not know: two refusals, 45 s, the door called doubtful | No check from inside the space or within 6 s after the way out; the door is kept, and its place is checked once, 6 s after the user is back in the room | `SelfHostedServerProvider.ts` |
| Second pass (2026-11-22): ARCore corrected its map while the owner stood inside the atrium, without announcing a loss of tracking; the door stayed on the old numbers and stood off after the way out | The place of the door is checked **after every way out** (6 s later), not only after an announced loss: up to two looks (`MAX_ATTEMPTS.exit`); only a `good` answer moves the door, and only when it is off by more than 15 cm or 6° (`SAME_POSE_*`, the rule of every check); a weak answer or a refusal leaves the door and shows nothing. After an announced loss it is a `recovery` as before. Log: `back in the room - checking the doorway position (after every way out of the space)`, then `back in the room, look n: the doorway was N cm off (...) - moved` / `in place (...) - not moved` / `no good answer ... - not moved` | `src/localization/core/relocalization.ts`, `SelfHostedServerProvider.ts` |
| Fourth video (2026-11-23): after ARCore had dropped all its planes twice inside the atrium, the check after the way out got a good answer (639 inliers) that asked for 1.52 m and 53°, and the door, which had been right, was moved across the room. The server was right about the images; the ARCore numbers attached to the clip were not (3.7 m of camera travel against 0.6-0.75 m by the map) | **Jump limit**: a door that is trusted (no announced loss of tracking since) is not moved by an unrequested look further than **0.5 m or 15°** (`MAX_JUMP_M`, `MAX_JUMP_DEG`), even on a good answer; the screen shows "The door may have moved · Find again". Corrections between 15 cm / 6° and 0.5 m / 15° are made as before; after an announced loss the old rule stands. **Find the door again**: a button on the visitor's camera screen (outside the space) takes the AR view down for 0.7 s and puts it up again - a new ARCore session and a new search, as closing and opening the screen did (7.6 s to the right door). ARCore dropping all its planes is logged as `ARCore rebuilt its map`. The clip's poses are written by ViroReact's recorder from ARCore's camera pose frame by frame; our code passes them on untouched, and the door is a plain node in the same ARCore world - no fault of ours was found | `src/localization/core/relocalization.ts`, `src/door/DoorPlacer.ts`, `src/state/appStore.ts`, `App.tsx`, `src/ui/VisitorScreen.tsx`, `src/ar/PortalARScene.tsx` |
| The upload counted up to 175 % | The size of the files is the floor of the total; never above 100 % | `src/room/roomServer.ts` |
| The scan was made turning on the spot (1.0 x 1.0 m in 100 s), the phone held level; the guidance counted metres walked, which turning also gives | The guidance counts the **area walked over** (smallest rectangle round the phone's positions) and **time at three tilts** (down, level, up). Coach: walk in a circle along the walls; after 20 s on one spot "turning on the spot is not enough"; one round level, corners floor to ceiling, one round tilted down; "don't stand in one place" after 8 s standing. Finishing a scan made from one spot asks first ("Send anyway" / "Keep scanning") | `src/ui/core/scanFlow.ts`, `src/ui/ScanScreen.tsx` |
| Nothing told how good the scan was | "The map is ready" shows the server's verdict on the scan (server 0.8.0, `result.scan_quality`): good / limited / rescan in the app's words, up to two issues worded by the app per code (`one_spot`, `never_looked_down`, `never_looked_up`, `repeated_views`, `not_all_around`, `walls_poorly_seen`, `frames_lost`; an unknown code shows the server's English), and **Scan again** next to "See the room" for `rescan`. The log gets the verdict, codes, footprint, highest pitch and share of repeated views. An older server says nothing and nothing is shown | `src/server/core/roomPlan.ts`, `src/ui/core/buildView.ts`, `src/ui/BuildScreen.tsx` |
| Server 0.8.0 refuses a door from weak frames only | `alignment.status: failed`, `reason_code: weak_only` is an ordinary refusal (next look at once); the reason and `load.stopped_early` are in the `localize:` log line | `src/server/core/roomPlan.ts`, `src/room/roomServer.ts` |
| The world mesh was saved as `world_mesh.bin (0 kB)` and then not found | The copy of the engine's file was not awaited (`File.copy` returns a promise in expo-file-system 58); the source was deleted before it was copied. All writes are awaited now; the mesh goes to the server as `world_mesh.ply` again. A missing mesh is a quiet `not saved: ...` line and does not stop the upload | `src/room/scanController.ts` |

**The connection check, in numbers** (`src/server/core/linkQuality.ts`, our choice): five
health requests 250 ms apart, each given 1.5 s. The connection is **bad** when two or more
stay unanswered or when the median answer takes longer than 500 ms (a server on the same
Wi-Fi answers in 5-40 ms). The log has the line `visitor check: link good|BAD: median N ms,
k of 5 unanswered`.

**The scan, in numbers** (`SCAN` in `src/ui/core/scanFlow.ts`, our choice, from the
first pass: the bad scan covered 1.0 x 1.0 m and was held at -15°): the walked area must be
at least **1.5 m** long and **0.5 m** wide; below that the scan counts as made from one spot.
Tilt bands: down from -25° to -60° (steeper is the floor under the feet and does not
count), up from +20°, level in between; needed: level 15 s, down 8 s, up 3 s. Standing
within 0.6 m for 8 s (15 s while showing the door) brings the "don't stand" advice. The
time limits are unchanged (60 s minimum, finish offered at 150 s, automatic finish at 180 s;
the automatic finish sends a one-spot scan without asking and logs it). The log line at
the end: `scan: finishing after N s, area A x B m, tilt a..b deg (down/level/up seconds), ...`.

## Verified on a device

One test session of the first build (commit `9cb8a8b`, APK unchanged), judged from a
52-second screen recording and the on-screen debug overlay.

Device: Xiaomi 14 Ultra (model 24031PN0DC), Android 16 (SDK 36), `arm64-v8a`,
Google Play Services for AR 1.57.262640293. Installed with `adb install -r`.

Confirmed:

- the embedded JavaScript bundle loads without Metro; no crash;
- camera feed renders, tracking reaches NORMAL, a floor plane is found (floor y −0.58 m,
  later re-detected at −0.67 m);
- the door frame renders opaque, the virtual room is visible only through the doorway,
  the real world is visible around the frame;
- the AR/VR indicator flips at the door plane and matches the geometry (computed from
  camera position against door position and yaw: about 11 cm before the plane = AR,
  about 17 cm past it = VR);
- from inside, the real room is visible back through the doorway, and walking out
  forwards gives EXIT → AR;
- *Re-place door* works; attach modes `direct` and `parent` both render the door
  correctly; the three stub providers report "not implemented".

Defects found in that session and what was done about them:

| Defect | State |
| --- | --- |
| Started while the screen was locked, the app logged `Tried to use permissions API while not attached to an Activity` and never got the camera permission | Fixed in code: the dialog is requested only while the app is active, failed attempts are retried, and the state is re-checked whenever the app becomes active. Not re-tested on the phone |
| The event log panel was one entry behind (the newest line appeared only with the next one) | Fixed in code: scrolling now happens after layout (`onContentSizeChange`). Not re-tested on the phone |
| One-frame flash at the AR → VR crossing (top ~45 % of the screen showed the camera image) | Mitigation in the door model, see [How the portal works](architecture.md#how-the-portal-works). Not re-tested on the phone |

### Server connection on a device

Second session, same phone (Xiaomi 14 Ultra, Android 16), build of commit "Stage 2a",
real localization server 0.2.0 running on the development PC (wired to the same router),
phone on Wi-Fi. The screen was read with `uiautomator dump` and a screenshot. Taps could
not be sent over adb (the phone refuses injected input without an extra MIUI developer
option), so nothing that needs a tap was driven from the PC.

| Point | Observed |
| --- | --- |
| Status chip, plain HTTP from the phone over Wi-Fi | **Works.** Green "Server: connected · <PC name> · 37 ms"; later readings 21–189 ms |
| Saved address used at start | **Works.** With the address file present, the log shows "trying the saved address", "connecting", and "connected" 0.1 s after start. The file was put there with `adb run-as` for the test, not written by the app |
| Server stopped | **Works.** Chip red "Server: unreachable" about 6 s after the server process was killed (two missed checks); log line "no answer within 1500 ms" |
| Server started again | **Works.** Chip green again at the first check after the server answered |
| Automatic search, first version (24 at a time) | **Did not find the server**, three searches out of three (253 addresses in 5.7 s each, "No server answered"). During one of them Android reported the Wi-Fi as lost and reconnected; the server's log shows that one request of a search did arrive and was answered, later than the 500 ms the app waited. Cause and measurements: [Why the search is slow](scenario.md#why-the-search-is-slow) |
| "Find automatically" while the phone preferred mobile data | **Wrong message** in the first version: "The phone is not connected to Wi-Fi", although Wi-Fi was connected (the app looked only at the phone's default network). Fixed; the fixed behaviour in this situation was not observed, because the situation did not come up again |
| Event-log fix from the first session | **Confirmed**: the newest line is the last visible one at the moment the chip changes |
| Camera-permission fix, doorway flash mitigation | Not judged in this session (permission already granted; nobody walked through the door) |

Third session, same phone and server, build with the paced search and the Wi-Fi binding
(`modules/wifi-route`), taps made by the owner:

| Point | Observed |
| --- | --- |
| Wi-Fi binding at start | logcat: "Wi-Fi network 945 available, process bound: true"; Android lists the app's request for the Wi-Fi transport |
| "Forget" | **Works**: chip "Server: not set up", the saved-address file is gone |
| Automatic search, paced | **Found the server** in 17 s: "Found <PC name> at <address>:8077 after 73 of 253 addresses", chip green. Mobile data was switched on, Wi-Fi was the phone's default network. During the search the phone looked the computer's hardware address up afresh without trouble, the router stayed reachable and the Wi-Fi connection was not dropped |
| Saved address | **Written by the app** after the search: `{"version":1,"address":"<address>:8077"}` |
| Typing an address, "Test connection" | Not exercised |
| Search or connection while the phone prefers mobile data | Not exercised with the fixed build |

### Room scan, upload and the atrium on a device

Fourth session (2026-11-20, evening), same phone, build of commit `546697d`, real server
0.2.0 on the development PC with a GTX 1050 Ti. The owner used the app freely for about
five minutes; observations come from the app's log, two screenshots and the files pulled
from the phone afterwards. Nobody followed a test plan, so this is what happened to be
exercised:

| Point | Observed |
| --- | --- |
| Saved address at start | **Works**: connected 0.3 s after start |
| Manual provider, atrium, door casing | The door was placed when tracking became NORMAL; the log shows "door casing loaded (0.90 x 2.00 m)" and "Sponza atrium loaded" 0.7 s after the loading started, no error. **Whether they look right was not judged** - the screenshots were taken while the phone looked elsewhere |
| Room mesh | **Works**: source `depth`, accumulated, 104 060 triangles after ten seconds of looking around |
| Planes | Horizontal planes found, classified `Floor`. **No vertical plane (wall) was found** in this session; nobody scanned the walls on purpose |
| Switching the scan mode | Each switch made tracking UNAVAILABLE for about half a second and **dropped the planes found so far** |
| Mesh snapshot | **Works** with an identity transform: 239 kB and 1.86 MB files in the engine's own format |
| Recording | **Works**: two captures of about one second (18 and 15 frames) with `video.mp4`, `session.jsonl`, `planes.json`. Their format settled five of the six open points of [`docs/capture-format.md`](capture-format.md) |
| Upload and build progress | **Works**: a 0.9 s capture (1 MB) was sent, the server accepted it, the app showed "step 1/7 frames", "2/7 features", "4/7 sfm" and then the server's reason for failing, in words. A map cannot be built from one second of video, so **a successful build from a phone recording has not been seen** |
| Self-hosted provider without a map | Says "the server has no map "room" yet - scan the room first" |
| Typing a server address | **Not confirmed** (asked for, not done) |

The unit tests (85 at that time), the client against `scripts/mock-server.mjs` and against the real
server on `localhost`, and `usesCleartextTraffic="true"` in the merged manifests of the
debug and release variants were checked on the development PC.

## Not verified yet

Everything in this list is written but has not been seen working on a phone. The build
on the phone at the time of writing is `546697d`; what was added later (device log, mesh
as PLY, tracking loss, status banner, the reduced provider switch, the measurement mode)
has never been installed.

- **a map built from a real room recording**: a one-to-two-minute recording, its upload
  (size, time, progress), the build, the server's room plan drawn in the session, the
  door casing in the real door opening at the opening's size;
- **finding the room again**: the 1.2 s clip recorded while the portal is shown,
  `/localize`, the door in the same opening after a restart, the banner texts,
  **Re-localize**;
- **tracking loss**: that a loss longer than 1.5 s is noticed, that the door stays, that
  the room is looked for again and the door confirmed or corrected; that switching the
  scan mode does not count as a loss;
- **every product screen** (welcome, permission, Find the server, Home, the AR screen
  with its coach card, pills, banner, menu and sheets, Settings, problem screens), in
  light and dark, with the largest system font; that leaving and re-entering the AR
  screen starts a new AR session cleanly; the plan drawing against the real room; the
  amber outline of an unconfirmed doorway; the AR-support query;
- **ReactVision Advanced VPS**: everything - the build with `provider: "reactvision"`
  (does AR, the recording and the room mesh still work?), "Not set up in this build" in a
  build without keys, finding a place, linking a room to its place (both ways in one AR
  session) and the error the server reports for the bridge, the door through the bridge
  against the door through the server in the same room, the door staying put while
  somebody walks through it, the fall-back to the other way, the Connection page;
- **the photo**: that it shows the scene without the buttons, that it reaches the
  gallery (or at least the app's storage) and the preview shows it, on the staff and on
  the visitor screen, at the door and inside the space;
- **placing the door**: the whole pass "staff scan the room, place and save the door,
  the app is closed, a visitor opens it, the door stands where it was saved" - the
  assignment's main question; that the door being placed is drawn (the portal with
  `passable` off, moved with every tap), the outline and the arrow on the floor (lines
  lying flat on the floor have not been seen), whether the cross is the middle of the
  camera picture and **Put it here** lands where it points, the step buttons and their
  repeat, the turn icons against the direction the door turns, the size steps redrawing
  the casing, **Use the found doorway**, saving in a fresh AR session right after a
  build, **Move the door** and **Remove the door**, the room result screen with a real
  plan;
- **the two modes**: a fresh install opening the visitor screen; **Start** and Android's
  camera dialog; the search for the server behind "One moment…"; every visitor sheet
  (server off, no Wi-Fi, no saved door, room not recognised, camera refused); the help
  button; the lock and the PIN pad (create, enter, wrong, locked for 30 s, change); the
  mode surviving a restart; a later visitor launch going straight to the camera;
- **the guided scan**: that the recording starts by itself, the counters (floor, walls,
  metres) against a real walk, whether a minute and six metres are sensible thresholds,
  the corner brackets, the scan paint and the engine's mesh lines (look and frame rate),
  closing and discarding, the automatic finish at three minutes, saving (how long "Saving
  the scan…" stays), the upload percentage of a real 100-300 MB recording, every problem
  screen, **Send again**, leaving and coming back during a build;
- **inside the space**: whether the wall grid can be seen at all (it is drawn inside the
  portal's inner scene, which has not been tried), whether it stands on the real wall,
  the distances 0.6 m and 0.3 m, "Door is behind you" against what is really in view;
- **the measurement mode**: whether the crosshair is the middle of the camera image,
  how repeatable a mark is (the protocol starts with that check), the posts staying on
  the marked corners, the records and their file, the lines reaching the server; and
  every one of the five checks themselves ([`docs/test-protocol.md`](test-protocol.md));
- **walls in the scan**: whether the phone finds vertical planes in a normal room, the
  orientation of their highlights, the corner markers, the direction of wall normals
  (the last open point of the capture format), highlights staying in place when turning;
- **the Sponza atrium by eye**: frame rate, whether the hall is visible through the
  doorway from outside (see `src/environments/README.md`);
- **the door casing by eye**: seven models under one `ViroPortal`, the inner world
  visible through its transparent part, walking through it (its "tunnel" is 5.5 cm deep,
  the simple frame's 14 cm), the open door leaf (see `src/environments/README.md`);
- **the device log from a phone**, and the phone showing up in the server's panel;
- **the mesh as PLY**: the conversion on the phone and the upload of the file;
- **parts of the server connection** (stage 2a), see
  [Server connection on a device](#server-connection-on-a-device): typing an address
  into the settings screen, the app reaching the server while the phone prefers mobile
  data (the reason for `modules/wifi-route`), a search on a network other than the one
  it was measured on, and the heartbeat pausing in the background;
- the three fixes above, and the look of the deeper door frame that came with the
  mitigation;
- long-term drift of the doorway while the app keeps running;
- behaviour when the parent node of the portal is actually *moved* by a provider (the
  attach-mode switch was only tried with a static pose), and whether auto-anchoring
  moves the portal;
- phones other than the one above;
- Metro taking priority over the embedded bundle in the development loop;
- details nobody looked at specifically: separation of AR and room lights by bit masks,
  3D text sizes, texture orientation;
- a clean clone built end to end with the documented commands (the steps were run
  individually on the development machine).

## Known issues and limitations

- With the `manual` provider the doorway position is **not persistent**: every start
  places it relative to the phone. Persistence is the `self-hosted` provider's job, and
  that has not run on a device yet.
- Switching the scan mode on or off drops the planes the phone has found (seen on a
  device). Switch it on once and leave it on while scanning.
- A recording has a variable frame rate of about 16 frames per second, and its camera
  poses are given for the upright picture while the pixels are landscape
  (`docs/capture-format.md`). Whether the server's map building handles this correctly
  with a real recording has not been seen.
- A one-frame flash of the camera image was seen at the AR → VR crossing with the first
  build; a mitigation is in place but unconfirmed (see
  [How the portal works](architecture.md#how-the-portal-works)).
- The floor height is a guess until ARCore reports a horizontal plane; before that the
  doorway is placed 1.4 m below the camera. Use *Re-place door* after looking at the floor.
- The renderer does not check the crossing direction: walking through the frame from
  behind also counts as "entering", and you end up outside the room's walls.
- The portal must not move while the user is crossing it (the crossing test compares
  camera positions between frames). Automatic corrections wait while the user is inside
  the virtual world; a correction at the very moment of walking in is still possible.
- Open ViroReact issues on Android that may affect a particular phone:
  [#568](https://github.com/ReactVision/viro/issues/568) (Galaxy A56 / Android 16:
  tracking never settles), [#513](https://github.com/ReactVision/viro/issues/513)
  (Galaxy A54 + Expo: black camera), [#499](https://github.com/ReactVision/viro/issues/499)
  (Galaxy S24: camera texture).
- `npm ci` reports 4 moderate advisories in transitive development dependencies; they
  were left as they are (the fix npm proposes, `npm audit fix --force`, includes breaking
  changes).
- Only `arm64-v8a` is built. 32-bit phones are not supported. The x86_64 emulator runs the
  same APK by translating ARM code (Android 11+ images); ViroReact has no x86_64 renderer, so
  an `x86_64` build would not help.
