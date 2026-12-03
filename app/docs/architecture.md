# Architecture of the app

The project structure file by file, the localisation provider interface, how the portal works, and the assets with their licences. The C4 diagrams are in the [main README](../../README.md#how-it-works). Back to the [app README](../README.md).

## Project structure

```
App.tsx                       camera permission gate, AR navigator + overlay
index.ts                      entry point
app.json                      Expo config: ViroReact plugin options, build limits
app.config.js                 adds the ReactVision keys from a file outside the repository, when there is one
metro.config.js               adds .obj (and other 3D formats) to Metro's asset types
tsconfig.test.json            compiles the pure modules and their tests for Node (`npm test`, `npm run e2e:server`, `npm run measure:report`)
plugins/
  withAndroidBuildTuning.js   config plugin: Gradle limits, JS bundle embedded in debug
modules/
  wifi-route/                 native Android module: bind the app to Wi-Fi, phone's Wi-Fi address
scripts/
  env.ps1                     optional: caches in another folder for the current shell
  pull-device-data.sh         after a test on a phone: logcat lines, settings, measurement records, scans -> a folder on the PC
  generate-assets.mjs         generates all textures and the door-frame OBJ
  mock-server.mjs             stand-in server answering GET /health (connection tests)
assets/
  models/door_frame.obj       generated door frame (frame + one flat transparent window)
  models/portal_window.obj    generated window alone (a unit quad), for the wooden casing
  textures/*.png              generated textures
src/
  ar/
    PortalARScene.tsx         ViroARScene: task-1 objects, tracking/camera/plane feeds, provider life cycle
    DoorPortal.tsx            ViroPortalScene + ViroPortal + door model; the two attach modes
    VirtualRoom.tsx           the stage-1 test room (primitives, own lights), kept as a fallback
    RoomScanLayer.tsx         highlights of the planes and corners the phone detects
    ServerRoomLayer.tsx       the room plan computed by the server
    MeasureLayer.tsx          posts on the marked corners of the real door opening
    doorGeometry.ts           door / room dimensions, light bit masks
    materials.ts              ViroMaterials and animations
  localization/
    types.ts                  LocalizationProvider interface, pose types, conventions
    BaseProvider.ts           listener bookkeeping shared by providers
    ManualPlacementProvider.ts  stage-1 stand-in
    SelfHostedServerProvider.ts where the room is, from the venue's server; episodes of looking for the room
    core/relocalization.ts    rules: tracking loss, retries, what an answer does to the door (unit-tested)
    ReactVisionVpsProvider.ts where the room is, from ReactVision Advanced VPS and the room's bridge (never run)
    vpsBridge.ts              between that provider and the library's tracker; "does this build have keys?"
    arCamera.ts               the camera of the running AR view, for code outside the scene
    core/vpsAlignment.ts, vpsStatus.ts   pure: where the service's map lies in the session, the service's states
    core/ways.ts              pure: which way is taken, the room through the bridge, the samples of a bridge measurement
    stubs.ts                  ARCore Cloud Anchor (not implemented)
    math.ts                   small vector / Euler helpers
    index.ts                  provider registry
  door/
    DoorPlacer.ts             THE place that puts the door: room transform x door record, the rules, "room found"
    doorRecords.ts            reading the room's door record (and plan) from the venue's server
    core/roomFrame.ts         pure: 4x4 transforms, a pose into the session and back into the room's frame
    core/placement.ts         pure: record and plan in the session, what an answer does to the door, the body of a save
  environments/               worlds behind the portal and the door casing (maintained separately):
                              SponzaAtrium.tsx, DoorCasing.tsx
  measure/
    core/measurement.ts       door against marked corners, record format, summary per test (unit-tested)
    core/report.cli.ts        `npm run measure:report`: the summary on the PC
    measureController.ts      measurement mode: marks, records, the file on the phone
  room/
    roomGeometry.ts           room model from plane anchors: walls, floor, corners (unit-tested)
    roomStore.ts              state of the scan, upload and server plan
    scanController.ts         world mesh, session recording, capture folders
    meshFormat.ts             the engine's mesh file (RVWM) and its conversion to PLY (unit-tested)
    roomServer.ts             upload, build progress, room plan, localisation by clip
    doorServer.ts             saving the door staff placed (in the room's frame), removing a saved door, the room's place at ReactVision
    bridgeMeasure.ts          linking a room to its place at ReactVision: both ways in one AR session, samples to the server
  server/
    core/                     pure, unit-tested: address, subnet, health, client, discovery, phone network,
                              state machine, room plan, device log; server.e2e.ts = run against a real server
    identity.ts               installation id, phone name, id of the app run
    deviceLogger.ts           sends the event log and the scenario step to the server's panel
    ServerConnection.ts       heartbeat, automatic search, saved address
    wifiRoute.ts              JavaScript side of modules/wifi-route
    storage.ts                last working address on the phone
  state/appStore.ts           store shared by the AR scene and the overlay; holds THE door pose
  brand.ts                    product name and palette (placeholders), the one place to change them
  i18n/                       every user-facing text (en.ts, hr.ts), lookup t(key, params), which language is shown (languages.ts)
  state/language.ts           the phone's language and the one chosen in the app, applied at the root
  ui/LanguageChips.tsx        the language chips of the visitor's welcome panel
  state/prefs.ts              what is remembered between launches (onboarding, developer options...)
  room/roomsStore.ts          rooms of the server, plan and doorway of the current one (map frame)
  ui/theme.ts, kit.tsx, icons.tsx   sizes and type, shared pieces, icons
  ui/core/                    pure, unit-tested: what the AR screen shows (arView), Home situations, plan layout,
                              the steps of the guided scan (scanFlow), percentage, steps and problems of a build (buildView)
  ui/ScanPrepareScreen.tsx, ScanScreen.tsx, BuildScreen.tsx   the guided scan and the build of its map
  spaces/spaces.ts            the spaces that can stand behind the door, and what is said about them
  spaces/core/choice.ts       pure, unit-tested: which spaces are offered, which one stands behind a room's door
  spaces/spaceChoice.ts       the choice tied to the stores: kept per room in the preferences, shown by the scene
  spaces/pictures.ts, credits.ts   the picture of each space; whose work the spaces, the door and the software are
  ui/SpacesScreen.tsx         the list of spaces, the sheet of one, "Put behind my door"
  ui/RoomsScreen.tsx          the rooms of the server: state of each, row menu, rename, delete
  ui/core/roomsView.ts        pure, unit-tested: the rows and their states, the row menu, the count of failed searches
  room/roomAdmin.ts           rename and delete a room on the server; the count of sessions in which a room was not found
  ui/VisitorScreen.tsx        the whole of visitor mode: welcome panel, coach lines, "ask a member of staff" sheets
  ui/modeSheets.tsx           the staff PIN pad, and the question before switching to visitor mode
  ui/core/modes.ts, visitorView.ts   pure: start screen by mode, which doors a visitor may see, PIN hash and lock, visitor texts
  ar/WallGridLayer.tsx        the real room's wall as a grid, inside the space
  ar/VpsLayer.tsx             the library's <ViroVPS> for the ReactVision provider
  ui/ConnectionScreen.tsx     the connection method: own server or ReactVision cloud; the room's location id and its link
  ui/BridgeScreen.tsx         "Link to the room": the walk that measures the bridge
  ui/PlaceDoorScreen.tsx      "Place the door": put it here, adjust, save to the server
  ui/RoomResultScreen.tsx     what the server understood about a room that was just scanned
  ui/core/doorEdit.ts, placeView.ts   pure: the steps of placing a door, what is sent to the server, what the placing screen shows when
  ar/PlaceMarker.tsx          outline and arrow on the floor under a door that is being placed
  ar/photoCamera.ts           the photo of the view: the AR view's screenshot call, gallery first
  ui/Shutter.tsx              the shutter button and the 4 s preview; ui/core/photo.ts: file name, the call's answer (pure)
  ui/ArScreen.tsx             the product's AR screen: coach card, pills, banner, menu, problem sheets
  ui/HomeScreen.tsx, ConnectScreen.tsx, SettingsScreen.tsx, WelcomeScreen.tsx, PermissionScreen.tsx,
  ui/ProblemScreen.tsx, MoreScreens.tsx, PlanDrawing.tsx, flows.ts   the other screens and the paths between them
  ui/Overlay.tsx              DEVELOPER TOOLS: mode badge, status banner, status panel, event log, buttons
  ui/ServerPanel.tsx          server status chip and server settings
  ui/ScanPanel.tsx            room-scan buttons, numbers, upload and build progress
  ui/MeasurePanel.tsx         measurement mode: test, marks, result, crosshair
docs/
  capture-format.md           what a capture contains (for the server's upload handler)
  test-protocol.md            the five persistence checks of task 5, step by step
  demo-video.md               shot list of the demo video
```

## Localization provider interface

Everything that decides *where the doorway stands* is behind one interface
(`src/localization/types.ts`):

```ts
interface LocalizationProvider {
  readonly id: ProviderId;
  readonly displayName: string;
  start(context: LocalizationContext): void;
  stop(): void;
  getStatus(): LocalizationStatus;   // idle | waiting-for-tracking | waiting-for-server | connected | localizing | localized | lost | error
  getStatusDetail(): string;
  onStatus(listener): Unsubscribe;
  onPose(listener: (update: PoseUpdate) => void): Unsubscribe;
  relocalize(): void;
}

interface PoseUpdate {
  pose: { position: Vec3; rotation: Vec3 };   // doorway pose in AR-world coordinates
  opening?: { width: number; height: number }; // size of the real doorway, when known
  quality?: { confidence?; positionErrorM?; headingErrorDeg?; note? };
  automatic?: boolean;                         // a correction the user did not ask for
  source: ProviderId;
  timestampMs: number;
}
```

- **Pose convention** (same as ViroReact node props): metres, right-handed, +Y up, the
  AR-world frame of the *current* ARCore session; `rotation` is Euler degrees `[x, y, z]`
  applied as `R = Rz·Ry·Rx`. The doorway's own frame: origin on the floor in the middle
  of the threshold, opening in the local XY plane, local +Z towards the AR side, the
  virtual room towards −Z.
- **`LocalizationContext`** is what a provider may ask from the running AR session:
  latest camera pose, tracking state (+ change listener), detected floor height, the
  ViroReact `arSceneNavigator` handle (cloud-anchor / VPS calls) and a log function.
  Providers never import ViroReact components.
- **One place for the door pose**: `PortalARScene` subscribes to the active provider and
  writes every `PoseUpdate` to `appStore.door`; `DoorPortal` renders from that value.
  A provider update therefore moves the whole portal (frame, room, lights).

Providers:

| Provider | State |
| --- | --- |
| `ManualPlacementProvider` | Implemented. When tracking first becomes NORMAL: 2 m ahead of the camera along its horizontal heading, on the floor (lowest detected horizontal plane at least 0.8 m below the camera, otherwise 1.4 m below the camera), facing the user. **Not persistent across sessions — a stand-in only.** |
| `ReactVisionVpsProvider` | Implemented, **never run** (no account yet): [The second connection method](interface.md#the-second-connection-method-reactvision-advanced-vps). Says where the room is, through the room's bridge; the door layer puts the same door there. In a build without keys it reports "not set up". |
| `ArCoreCloudAnchorProvider` | Stub, no network code. Needs a Google Cloud API key and plugin option `provider: "arcore"`. |
| `SelfHostedServerProvider` | Implemented, **not yet run on a device**. Says where the room is: from the answer to a 1.2 s clip sent to `/localize` (or, in the developer tools, the identity after a build in the same session). The door layer puts the door there ([One door, whatever recognises the room](scenario.md#one-door-whatever-recognises-the-room)). Retries, tracking loss and corrections follow [Keeping the doorway in place](scenario.md#keeping-the-doorway-in-place). |

Without a key file the ViroReact plugin is configured with `provider: "none"` and
`telemetry: false` (no anchor back-end, no usage ping), and no API keys or accounts are
used: the app talks only to the server address you set. With the key file of
[the second connection method](interface.md#the-second-connection-method-reactvision-advanced-vps)
the build carries a ReactVision client key, and with that method chosen the app also
talks to ReactVision's servers.

## How the portal works

Scene graph:

```
ViroARScene
  [ViroNode  ← door pose]                 only in attach mode "parent"
    ViroPortalScene passable              origin = centre of the opening
      ViroPortal
        Viro3DObject portal_window.obj    frame "casing": ONE flat transparent window, the portal's only child
        | Viro3DObject door_frame.obj     frame "simple": one model, frame + one flat window
    CasingWood (beside the portal scene)  frame "casing": six wooden parts, plain objects of the AR scene
      ViroSkyBox (colour)                 background of the inner world
      ViroNode (down to floor level)
        SponzaAtrium | VirtualRoom        the world; the test room has its own lights
        DoorLeaf                          open plank door (casing + atrium only)
```

**Door frame.** The button **Frame** switches between two frames; both take the size of
the real doorway (0.9 x 2.0 m when the door is placed by hand):

- `casing` (default) - a walnut casing from `src/environments/DoorCasing.tsx`: the side
  parts are stretched only in height and the head only in width, so the moulding keeps its
  cross-section. With the atrium an open plank door hangs behind it; the door does not
  move (its swing animation has not been tried on a device). Not yet seen in ViroReact;
- `simple` - the one-piece frame of stage 1, scaled as a whole, so its posts get thicker
  or thinner with the doorway. This is the frame the device test was made with.

Constraints taken from the renderer's source code (ReactVision/virocore and the Android
bridge) and built into the door model. The device test agrees with them (the room is
visible only through the doorway, the frame is opaque, the AR/VR switch happens at the
door plane), but they were derived by reading code, not by experiments:

- On Android the children of `ViroPortal` must be `Viro3DObject`s; primitives are rejected.
- The inner scene is drawn only where the frame model has geometry whose **diffuse texture**
  alpha is ≤ 0.1. An empty hole shows nothing. So the model contains transparent
  geometry in the opening that samples a fully transparent texel; the frame samples
  opaque texels of the same 16×16 texture. Every face maps all its vertices to one
  texel centre, so the result does not depend on mip level or distance.
- "Walking through" is detected by intersecting the camera's movement between two frames
  with the plane through the `ViroPortal` origin (normal = local Z); the hit must lie
  inside the frame's bounding box. The model origin is therefore the centre of the
  opening and the frame straddles z = 0.
- After a crossing the renderer keeps the frame two-sided until the camera is more than
  1 m from the frame origin — another reason for the origin to be in the middle of the
  opening and not on the floor.
- Lights are global in ViroReact, so the AR lights and the room lights are separated
  with `influenceBitMask` / `lightReceivingBitMask` (`doorGeometry.ts`).

**Crossing the doorway plane.** The renderer has a built-in measure against flicker: it
switches the active scene when the camera is still about 4 cm in front of the plane
(measured along the viewing direction) and renders the frame two-sided right after the
switch.

On the device this was not quite enough. Observed with the first build, whose door model
had a single transparent quad in the plane of the doorway: at the AR → VR crossing, in
one frame right before the switch, the top ~45 % of the screen showed the real camera
image while the lower part still showed the virtual room. Nothing comparable was seen on
the VR → AR crossing. The likely cause (an inference from the renderer code, not a
measurement): when the user walks fast with the phone tilted down, the camera of the
rendered frame is already past the quad — or within the near clip distance of it — before
the switch happens; the upper part of the view then no longer contains the quad, so no
portal content is drawn there.

A mitigation was tried and **taken back**: the transparent part as a **tunnel** through
the frame (a second window at the back of the frame and four side walls), so that a
camera that had overshot the first window would still look at transparent faces. With
it - and with the wooden casing's own window, a separate box with a fully transparent
texture - the doorway showed **no world at all** on the first full pass on a phone
(2026-11-21): only the wood, the space appeared after walking in. The cause was not
found (the phone was not at hand); the window is again what has been seen working on
build `9cb8a8b` - one flat face in the crossing plane, see
[After the first pass on a phone](status.md#after-the-first-pass-on-a-phone). The frame keeps its
depth (6 cm in front of the plane, 14 cm behind it). So the flash may be back. If it is, the next
lever is in native code (the 4 cm constant in `VROPortalTraversalListener.cpp`), which
means a custom build of the renderer.

**Way back.** Inside the room the doorway is in the middle of the front wall, shows the
camera image and has an "EXIT TO AR" label above it, so turning around is enough.

**Attach modes** (debug switch). `direct`: the `ViroPortalScene` is a direct child of
`ViroARScene` and carries the pose itself. `parent`: a `ViroNode` carries the pose and
the portal scene sits under it. Both should look identical. The switch exists because,
according to the ViroReact 3.2.1 release notes, direct children of `ViroARScene` are
attached to native AR anchors once tracking is NORMAL, and because localization
providers will later *move* the portal — which of the two attachments stays stable must
be decided on the device.

## Assets and licences

The door frame and the stage-1 test room are original and generated by
`scripts/generate-assets.mjs` (committed for convenience; `npm run assets` reproduces
them byte for byte). The world behind the portal is a third-party model: the atrium of
the Sponza Palace after the "Crytek Sponza" model (CC BY 3.0) — files, credits and
licences in `assets/environments/sponza_atrium/` (`LICENSES.md`). The door casing and the
plank door were modelled for this project and use CC0 wood textures - see
`assets/environments/door_casing/LICENSES.md`. Both are described in
`src/environments/README.md`.

| File | Source | Licence |
| --- | --- | --- |
| `assets/models/door_frame.obj` | generated by this project | original work of this project |
| `assets/textures/door_frame.png` | generated by this project | original work of this project |
| `assets/textures/room_wall.png`, `room_floor.png`, `room_ceiling.png` | generated by this project | original work of this project |
| `assets/icon.png`, `assets/android-icon-*.png`, `assets/splash-icon.png` | default icons of the `create-expo-app` template (`expo-template-blank-typescript`) | MIT (Expo) |

Third-party code comes only through npm (see `package.json`); the main ones:
`@reactvision/react-viro` (MIT), `expo` (MIT), `react-native` (MIT). ViroReact ships
Google's ARCore client library as a binary, which is covered by Google's own terms.
