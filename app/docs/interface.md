# The interface

The two modes (staff and visitor), scanning a room, placing the door, the ReactVision connection, the developer options and the developer tools. Back to the [app README](../README.md).

## The interface

Since 21 November 2026 the app has product screens, built step by step from
[`docs/product/ui-spec.md`](../../docs/product/ui-spec.md) (steps 0 to 3 of its first revision, and
steps A, B, D and F of the second: the two modes, placing the door, the guided scan,
inside the space). **None of these screens has been seen on a phone**; the build on the phone is still
`546697d`. "Vrata" and the amber and teal colours are working choices, kept in one file
(`src/brand.ts`).

### Two modes

The app is always in one of two modes, and remembers which (`app-prefs.json`).

- **Visitor mode**, also after a fresh install: one screen. The first launch shows a
  welcome panel ("Step through the door", **Start**); **Start** asks for the camera.
  Later launches open the camera at once. The app looks for the server on the Wi-Fi by
  itself ("One moment…"), finds the room and shows the door: no button, no settings.
  A door stands **only where staff saved one** (the server's `portal.source` is
  `manual` or `selected`), for visitors and for staff alike; a doorway the server only
  found is a suggestion on the placing screen and is never shown as a door. When something
  does not work, a sheet says so in plain words ("The door isn't ready - please ask a
  member of staff"), with **Try again** and a small line for staff ("No server on this
  Wi-Fi", "No door has been placed yet", "Room not recognised"...). A help button brings
  the welcome panel back.
- **Staff mode**: Home, scanning, settings. It is entered through the small lock on the
  welcome panel and the **staff PIN** - four digits, created at the first use of the lock
  and kept on the phone as a hash; five wrong tries lock the pad for 30 seconds. The first
  time, the three welcome cards and **Find the server** come before Home. **Switch to
  visitor mode** is on Home and in Settings; **Change staff PIN** is in Settings.

What staff meet, in order:

1. **The first time in staff mode:** three welcome cards, the camera permission screen if
   the camera is not allowed yet, then **Find the server**, which searches the Wi-Fi at
   once.
2. **Home.** The app name, a server chip (green dot and the server's name when
   connected), the settings button, and one card with one amber button:
   - a room with a saved door: tag "Ready", its plan drawing with the door in amber, its
     name, "Door placed {date} · {w} × {h} m", and **Open the door**;
   - a room without a saved door: tag "No door yet", "Put the door where visitors should
     find it.", **Place the door** ([below](#placing-the-door)) and **Scan again**;
   - connected, no room yet: **Scan this room**, which starts the guided scan (below);
   - a scan is being sent or built: the percentage and **See progress**;
   - server offline or never set up: **Search again** or **Find the server**.
3. **The AR screen.** Over the camera there is a close button, the name of the room or of
   the space, and one instruction at a time: "Point at the room and hold still", "Try
   another view", "Take a step sideways", "Slow down"... When the door stands, the
   instruction goes and "Walk through the door" shows for five seconds. A menu holds
   **Find the door again**, **Move the door** (the placing screen, with the door at its
   saved place) and **Remove the door** (asks first; the room then counts as having no
   door). In a room without a saved door a sheet says "This room has no door yet" and
   leads to **Place the door**. Small states are a pill under the top row ("The door may be
   slightly off · Find again", "Server offline · the door stays where it is") or a red
   banner ("Lost track of the room"). A first door position that the server is not sure of
   is drawn as an amber dashed outline until a second look confirms it.
   **Inside the space** the screen shows "Door is behind you" while the door is out of the
   view (more than 35 degrees from the middle of the picture, on the floor plan), and an
   info button that opens "About this place" (place, date, a paragraph, the model's credit
   and licence; the texts are in `src/i18n/en.ts`, the list of spaces in
   `src/spaces/spaces.ts`). When the phone comes within 0.6 m of a real wall of the room,
   the coach says "A real wall is close" and that wall is drawn as a grid inside the
   space, at full strength from 0.3 m. The walls are those of the room plan the server
   sends with the door's position, so there is no warning for a door without a room, or
   for a room whose shape the server could not measure.
   **The shutter** (a 68-point button at the bottom, once a door stands and inside the
   space; on the visitor screen too) takes a photo of the view through the AR view's own
   screenshot call, which is expected to leave the buttons out. The picture goes to the
   phone's gallery (if the engine refuses that, into the app's own storage), and a small
   preview with "Saved to your photos" or "Photo taken" shows for 4 seconds. **Not tried
   on a device**: that the picture is without the interface, where it lands, and whether
   the gallery needs a permission. The spec's **Share** is not offered, see below.
4. **Settings:** server, automatic search, **Switch to visitor mode**, **Change staff
   PIN**, privacy, **Credits and licences**, "How it works", the version line.
5. **Spaces** (`src/ui/SpacesScreen.tsx`; spec 5.10): what can stand behind the door.
   Opened by **Change** on Home's card "Behind the door", by the space's name at the top
   of the staff AR screen, and by **Change the space** in its menu. One card per space
   (picture, name, "{place} · walk-in 3D · {size} MB", the tag "Behind your door" or "On
   this phone"); a tap opens a sheet with two sentences, the size and the credit line,
   and **Put behind my door**. Under the list: what walk-in spaces and 360° views are.
   - **The choice is kept per room** (`src/spaces/core/choice.ts`, tested;
     `src/spaces/spaceChoice.ts`), in the phone's preferences. **On this phone only**:
     the server has no place for a room's space yet (spec section 9, S5), so a second
     phone shows the first space of the list, whatever was chosen on the first one.
   - **There is one space**: the Sponza atrium. With developer options on, the test room
     is listed as well (the developer switch "Test room" and the tools' **World** button
     now make the same choice for the room). The filter chips of the spec appear from
     seven spaces on and are therefore never seen; nothing can be downloaded, so there
     is no download button.
   - The screen is not over the camera: opened from the AR screen it ends that AR view,
     and coming back the room is found again before the door stands with the new space.
6. **Credits and licences** (`CreditsScreen` in `src/ui/MoreScreens.tsx`, facts in
   `src/spaces/credits.ts`; spec 5.12): the model and the sky of the atrium with author,
   licence, source and the changes made (CC BY 3.0 asks for those), the two wood
   photographs behind the door frame and the door, and the packages the app depends on
   directly with the copyright lines of their licence files. Not listed: software that
   comes in indirectly (the AR engine among it) and the full texts of the licences.
   Nothing of 5 and 6 has been seen on a device.
7. **Rooms** (`src/ui/RoomsScreen.tsx`, rows and menu decided in
   `src/ui/core/roomsView.ts`, tested; spec 5.11): one row per room of the server, read
   with `GET /maps`. Opened by the arrow beside the room's name on Home, and from the
   staff AR screen by **This is a different room** (under the coach lines from the fourth
   attempt on) and **Choose another room** (on "This doesn't look like ...").
   - The line of a row: "Ready · {space}" (teal), "No door yet · place the door" (amber),
     "Building the map · {p}%" (amber; a tap opens the build), "Scan again · the room has
     changed" (red).
   - **Red** means: the room was not found in three AR sessions in a row
     (`src/room/roomAdmin.ts`). An AR session - the time the AR view lives - counts once
     at most, when its search gives up as "not recognised" after the server did compare
     the camera's picture with the room; a search in which the server never answered (no
     clip recorded, requests failed) does not count, and neither does a session in which
     the room was found. A room that is found, or scanned again, starts anew. The count
     is kept on this phone (`missedByRoom` in the preferences, a key the spec does not
     list).
   - **A tap on a row** makes that room the one the app works with and leads back. The
     spec does not say what a tap does; without it a second room could not be opened,
     because the app still names the room when it asks the server where the phone is.
   - The row's menu: **Move the door** / **Place the door**, **Remove the door**,
     **Change the space**, **Scan again**, **Rename**, **Delete** - the last two only when
     the server announces `rooms_admin`. Rename is a sheet with a text field (at most 80
     characters, the server's limit). Delete asks first, in the spec's words.
   - **What "Delete" does on the server**: it takes the room out of use and moves its
     folder into `.trash` on the server's disk; whoever runs the server can put it back.
     The question on the screen says the map and the video "are removed" - that is the
     spec's text, and it says more than the server does.
   - Under the list: "Rooms live on the server ...", and **Scan a new room**.
   Not seen on a device.
8. **Language** (spec 4.2, 5.12, 5.13): English and **Croatian** (`src/i18n/hr.ts`, every
   text of `en.ts`; the type makes a missing key an error, and a test compares the
   `{parameters}` of each pair). The app speaks the language chosen in it, else the
   phone's, else English (`src/i18n/languages.ts`, tested; the phone's language is read
   in `src/state/language.ts`). It is chosen under **Settings > Language** (a list) and
   by the chips at the bottom of the visitor's welcome panel, which need no PIN. Dates
   follow the app's language.
   - **The Croatian texts were written by the assistant and have not been read by a
     native speaker.** The notes at the top of `hr.ts` say what was decided (the polite
     form; "aplikacija {app}" so that the product's name stays out of the cases; counts
     as "Pronađenih zidova: {n}").
   - Not translated: the developer options and tools, what the server says in its own
     words (the warnings about a room's link), and the names of works, people and
     licences on the credits page.
   - Not seen on a device: that a phone set to Croatian starts the app in Croatian (the
     phone's language is asked from React Native, with the JavaScript engine's own
     answer as the second source), and that nothing is cut off - Croatian lines are
     longer than the English ones.

### Scanning a room

One flow in place of the buttons **Scan room**, **Record** and **Upload** of the tools:

1. **Before you start**: three reminders (lights on, doorway clear, a path along the
   walls), how long it takes, and the name of a new room ("Room 1"...). The name becomes
   the room's label on the server and, made safe, its id (`room_1`); an id that exists
   gets `_2`, `_3`, so a new room never replaces another one. A scan started with **Scan
   again** replaces the map of the room it is for.
2. **Scanning**, over the camera. The room mesh is switched on before the AR view starts
   and the recording begins by itself once tracking is ready. A coach card says what to do,
   counters show floor, walls, the area walked over and the three tilts (down, level,
   up), and there is one button:
   - step 1, "Walk in a circle along the walls": the button counts down from 60 s and stays
     disabled until a minute has passed, a floor has been found, the area walked over is at
     least 1.5 x 0.5 m and the phone has been held down, level and up long enough (see
     [After the first pass on a phone](status.md#after-the-first-pass-on-a-phone)); the coach asks
     for the first thing still missing;
   - step 2, "Now show where the door will be", with amber corner brackets as an aiming
     aid: **Done, I showed it**;
   - step 3, "That's enough": **Finish scan**. From 150 s on the scan can be finished in any
     case; at 180 s it finishes by itself.
   Tracking warnings ("Slow down", "It's too dark here"...) replace the step text while
   they apply. Closing asks first and then discards the scan. The thresholds are in
   `src/ui/core/scanFlow.ts` (`SCAN`); they are starting values.
3. **Building your room**: the upload and the server's build as one percentage (the upload
   is the first 8 %), five steps, and a time line ("Sending 40% of 180 MB", "About 6
   minutes left", "Step 3 of 5"). The screen can be closed; Home then shows the percentage.
   **Cancel** asks, then stops the upload or the server's build. At the end: "The map is
   ready", or one of the problem screens with **Send again** or **Scan again**. The scan
   stays on the phone (`captures/<name>` in the app's documents folder) in every case.

What the server says goes to the log; the screen gets one of nine prepared texts
(`src/ui/core/buildView.ts`). A recording the server refuses at once (`X-Error-Code:
recording_too_short` or `too_little_motion`, server 0.3.0 and later) is shown as "The scan
was too short". If a build for the room is already running (HTTP 409), that build is
followed. A build may take twenty minutes and more on a slow computer, and the phone may be put
aside meanwhile: there is no time limit on the wait. If the server stops answering (each
check waits up to 8 s) for twelve checks in a row, the screen says so; the build is taken
up again when the server answers, when the app comes back to the front, and every 5 s in
between. After a restart of the app (Android may end an app that waits in the background)
the build is found again on the server by its job id, which is kept with the scan: Home
shows its progress, or the finished room, or the failure. Not tried on a phone.

### Placing the door

The main way a door gets its place (`ui-spec.md`, 5.8 and 5.14). After a build, **See the
room** opens the **room result**: the plan drawing with wall lengths, a one-metre bar and
the doorways the server found (amber, with letters), one sentence about what was found,
**Place the door** and **Scan again**. A found doorway is a suggestion; nothing is saved
there.

**Place the door** (also on Home for a room without a door, and as **Move the door** in
the staff AR menu) opens the camera and first finds the room, like the AR screen. Then:

- the door appears at its saved place if there is one, else in the doorway the server
  suggests, else on the floor two metres in front of the camera, facing it. It is drawn
  as visitors will see it, with an amber outline on the floor under it and a short arrow
  on the floor pointing from the room into the space. It cannot be walked through while
  it is being placed;
- a small cross marks the middle of the picture. **Put it here** moves the door to the
  spot on the floor the phone is aimed at, turned to face the camera: the side the staff
  member stands on is the room side. When the phone is not aimed at the floor (less than
  8 degrees below the horizon, or at a spot more than 6 m away) the door goes two metres
  in front of the camera;
- **Adjust** opens a panel: move by 5 cm along the door and towards or away from the
  room, turn by 5 degrees, **Turn around**, width (0.60-1.40 m) and height (1.80-2.40 m)
  in steps of 5 cm, **Use the found doorway** (each tap goes to the next doorway the
  server found). Holding a step button repeats the step. The door always stands on the
  floor;
- **Save door** writes the door down in the room's frame and sends it as the room's one
  door record: `PUT /maps/{id}/anchors/portal` with `position`, `quaternion_xyzw`,
  `width` and `height` (see [One door, whatever recognises the room](scenario.md#one-door-whatever-recognises-the-room)).
  Then "Door saved", with **See it as a visitor** (switches to visitor mode) and
  **Done** (Home). If it fails: "The door wasn't saved", **Try again**. Closing after a
  change asks "Leave without saving?".

What decides when a door can be saved: the room must be recognised in the running AR
session. The door layer records that in the room store (`found`: room, the room's frame
in this session, the plan and the doorways in this session's coordinates) with every
answer that says where the room is, and drops it as soon as tracking is interrupted,
because the session's coordinates may have changed; the room is then found again before
**Save door** is enabled ("Finding your room…"). The session id sent with `/localize`
changes with every new AR view and after every interruption of tracking, as the server's
contract asks.

Details that are choices of the app, not of the spec:

- Width, Height and the size readout are shown only when the server announces the
  capability `door_size`; without it other phones would draw 0.90 × 2.00 m whatever was
  set, so the door being placed is drawn at that size as well.
- For a door that is already saved, **Save door** stays disabled until something was
  changed: saving the unchanged door through a new alignment would move it by that
  alignment's error.
- While a saved door's first position is still being checked by the server's second look
  (the weak-match rule of [Keeping the doorway in place](scenario.md#keeping-the-doorway-in-place)),
  the screen still says "Finding your room…". In a room without a saved door there is
  nothing to check against, and the first complete alignment counts, weak or not; the log
  line of the save says "weak match" then.
- The server can also take a door **without `/localize`, in the AR session that recorded
  the room**. The app does not use that: the AR view is closed while the map is built, so
  the session that recorded the room no longer exists when the door is placed. One
  `/localize` (a 1.2 s clip) comes first, as after any restart.
- A door is always saved as "placed by hand" (`manual`), also when it stands exactly in a
  found doorway; the server's "accept the suggested doorway" call is not used.

The steps of the panel and "Put it here" are in `src/ui/core/doorEdit.ts`, what the
screens show when in `src/ui/core/placeView.ts` (both unit-tested); the screens are
`src/ui/PlaceDoorScreen.tsx` and `RoomResultScreen.tsx`, the server calls
`src/room/doorServer.ts`, the floor outline `src/ar/PlaceMarker.tsx`.

### The second connection method: ReactVision Advanced VPS

**Written, and never run: there is no ReactVision account yet, so neither a phone nor the
service has seen any of this.** The venue's own server stays the main way. The owner's
side (account, plan, keys) is described in
[`docs/cloud/cloud-connection.md`](../../docs/cloud/cloud-connection.md).

**The keys and the build.** `app.config.js` reads
`<secrets folder>\reactvision-app.json` with the fields `rvProjectId` and `rvApiKey` (the
*client* key, `rv_client_...`) when the native project is generated. The secrets folder
is `E:\VR-FESB\secrets`, or what the environment variable `VRFESB_SECRETS_DIR` names; it
is outside the repository, which is public.

- File there: the ViroReact plugin gets `provider: "reactvision"` and the two values;
  `npx expo prebuild` writes them into the generated `android/` project (git-ignored) and
  so into the APK. Run `npm run prebuild` again after putting the file there. Such an APK
  carries the client key: do not attach it to a public release.
- No file: nothing changes (`provider: "none"`), the app builds as before, and the
  ReactVision way says that it is not set up.
- A file that holds a secret key (`rv_secret_...`) stops the build. The secret key
  belongs to the server and never goes into the app.
- With `provider: "reactvision"` the plugin adds the two location permissions to the
  manifest (checked with `npx expo config --type introspect` and a made-up key). The app
  never asks for them: a room is always looked for by its location id, never with the
  library's `"auto"`, which starts from GPS.

**In the app.** A build **with** keys has a **Connection** row in Settings and behind it
the page of `ui-spec.md`, 5.15 with the two methods. A build **without** keys - the
normal one - shows neither the row nor the second method: the venue's own server is the
only way and nothing on screen mentions the service (decision of 2026-11-21: the service
costs money, the own server is the alternative to it; this code stays, optional and
never run).
The page also has the switch "Recognise in the cloud" (matching on the vendor's servers,
which the vendor charges for by the minute; off by default), a field for the room's
**ReactVision location ID**, and below it the room's **link** to that place with the
button **Link to the room**.

**One door for both ways.** The room has one door record, kept by the venue's server
([One door, whatever recognises the room](scenario.md#one-door-whatever-recognises-the-room)).
Nothing about the door is stored per service. For the second way the room carries two
things on the venue's server (`GET /maps`, field `vps`; api-v2 section 11), which the
phone also keeps a copy of:

- its **place** at the service (the location id);
- the **bridge**: how the service's map lies in the room's frame.

**How the provider works** (`src/localization/ReactVisionVpsProvider.ts`):

1. The library's `<ViroVPS>` (`src/ar/VpsLayer.tsx`) downloads the location's map,
   matches the camera against it and reports the camera's pose in the frame of that map.
2. From that pose and the AR engine's camera pose at the same moment the provider works
   out where the service's map lies in the running AR session (`core/vpsAlignment.ts`:
   four readings in a row have to agree within 4 cm and 2 degrees at the door; they are
   averaged; a reading that would tilt the map is thrown away).
3. Through the bridge that becomes where the ROOM lies in the session
   (`core/ways.ts`: service's map in the session x room in the service's map), and that
   is all the provider says. The door layer puts the room's door there, by the same
   rules as for the venue's server: a correction is applied only when it differs by more
   than 15 cm or 6 degrees, and waits while the user is inside the space. The door is
   not put inside the library's `<ViroVPSAnchor>`, which moves its content every frame.
4. **Place the door**, **Move the door** and **Remove the door** are the same as with
   the venue's server: the one record changes, for both ways at once.

**Linking a room** (`src/ui/BridgeScreen.tsx`, `src/room/bridgeMeasure.ts`; not in the
spec): the staff member walks through the room once.

1. The venue's server looks at the room **three times, from places at least a metre
   apart** ("Go to another part of the room" between the looks; the next look starts by
   itself once the phone is somewhere new). Its alignment of the session is shared by all
   samples that follow, so an error in it goes into the bridge unseen.
2. Then ReactVision is asked for the place in the same AR session, and up to 8 samples of
   where the service's map lies are collected, at least 0.4 m and 1.5 s apart; **Finish**
   ends the walk from 4 samples on.
3. The samples go to `POST /maps/{id}/vps/bridge` with the id of the session, under
   which the server keeps its own alignment; it averages them, estimates the error and
   stores the bridge. "Linked", with the error in centimetres - and, as they come, **the
   server's own warnings** about that figure ("The server adds: ..."), on the sheet and
   on the Connection page.

The server's contract says a bridge is best measured in the AR session that recorded the
room, right after the build: there the session's frame is the room's frame, and the
shared error does not exist (in its simulator a bridge measured in a later session
through one clip was 11 cm off at the door against an estimate of 2.8 cm; in the
recording's session 1.1 cm). **This app cannot do that**: its AR view is closed while
the map is built, and a new view is a new AR session (the upload does not name the
session either). The three looks are what the contract asks for in "any other session".
Keeping the AR view open through the build would make the better way possible; it is
not built.

A room that is scanned again on the venue's server loses door and bridge (its frame is
new) and has to be linked again; the page then says "Not linked".

**Which way is taken** (`roomsStore.wayToRoom`, `core/ways.ts`): the one chosen on the
Connection page, or the other one when that cannot work - so that a visitor sees no
difference:

- ReactVision chosen, but the build has no keys, or the room has no place or no bridge
  for its current frame, or the server does not list the service among the ways the room
  can be recognised (`recognition` of `GET /maps`): the venue's server;
- the venue's server chosen, but known to be unreachable, and the room can be recognised
  through ReactVision: ReactVision, with the door from the copy of the record the phone
  kept the last time the server answered.

The choice is made when the door is opened; it does not change in the middle of a search.

The service has no "attempt 2 of 5", so the coach lines follow the time: "Try another
view" after 15 s, "Still looking" after 40 s, and after 90 s the search is given up like a
search through the server after its attempts.

**Checked without the service** (`npm run e2e:server`, real server 0.6.0, a made-up
service whose map lies in the room in a known way): the room gets a place, 8 samples as
the app would take them (with a centimetre and a third of a degree of noise) go to the
server with the id of the clip's session, the bridge it returns puts the door 2.0 cm from
the truth (its own estimate: 3.3 cm, 0.21 degrees, with the warning that the session's
alignment is part of the bridge and not of that figure), `GET /maps` then lists the room as recognisable both ways, and
the same door record placed through the bridge stands 1.7 cm and 0.3 degrees from where
it was placed through the server. The run also checks that the frame the answer of
`/localize` names is the frame of the door record: the door layer refuses to put a door of
one scan into the frame of another.

**What is assumed about the service and not verified:** that `renderPose` uses the AR
engine's camera convention (X right, Y up, -Z forward) and that the map's Y axis is the
vertical; that a build without keys makes the library's native module say so (this is
how the app decides "Not set up in this build"); that `provider: "reactvision"` does not
disturb the recording and the room mesh the scan uses; that the library's tracker and the
recording of a `/localize` clip can run in one AR session one after the other (linking a
room needs both); that the portal behaves when the door is driven this way; how long
finding a place takes; the error of a real bridge, which adds to the service's own.

**Not built:**

- sending a scan to ReactVision from the app and following the cloud's build. It needs an
  endpoint on the venue's server that hands out a short-lived upload token, which does
  not exist yet. Until then a room is scanned with the vendor's own tools and the
  location id it got is typed into the Connection page;
- changing the way in the middle of a search (e.g. after the cloud did not recognise the
  place within 90 s);
- "Also build in the cloud" and the "Server" / "Cloud" tags of the Rooms screen (the
  Rooms screen itself is a later step);
- the privacy lines for this method (5.2, right column).

### Developer options and the developer tools

Everything technical is off by default. **Seven taps on the version line of Settings**
switch the developer options on (and off again). They add:

- on the AR screen, one line of diagnostics (tracking, provider, match quality and
  inliers, search time, door size, confidence) and the button **Tools**;
- **Tools** opens the developer tools over the camera: what used to be the whole
  interface - AR / VR badge, server chip and its settings window, status banner, status
  panel, event log, the scan panel (**Scan room**, **Record**, **Upload**, **Plan**, mesh
  buttons), the measurement panel and the switches. [Using the developer tools](#using-the-developer-tools)
  and [The scenario, step by step](scenario.md#the-scenario-step-by-step) describe them; the checks of
  assignment task 5 ([`docs/test-protocol.md`](test-protocol.md)) are done there;
- in Settings: provider, **Door in front of the camera**, door frame, attach mode, room
  plan in AR, test room, the box and sphere of task 1 ("Test objects"), a diagnostics
  screen with the status and the log, and **Keep the AR view running**.

At start the room is always found through the server. The door that is simply put two
metres in front of the camera (the `manual` provider) is a developer tool, labelled "not
tied to the room": **Door in front of the camera** in the developer options opens it, and
the **Provider** switch of the tools changes to it. With developer options off, **Open
the door** always uses the server.

The AR view (and with it the AR session) is started when the AR screen opens and ended
when it closes, so every visit of the AR screen finds the room anew. If starting it
repeatedly proves unstable on a phone, **Keep the AR view running** keeps one session
alive behind the other screens.

A restart of the app now ends on Home, not in AR: for the restart checks of the test
protocol, tap **Open the door** at once; the record's "search time" starts when the AR
screen opens, its "app start to door" includes the time spent on Home.

### Where the spec is not followed yet

Kept as a list for the product side; nothing here was decided silently.

| Spec | What the app does | Why |
| --- | --- | --- |
| Bricolage Grotesque and Inter | system font, same sizes | bundling fonts postponed (the spec allows it) |
| Outline icon set, 1.8 stroke | icons drawn with plain views | no vector-drawing module in the build |
| Real safe-area insets | top from the status bar height, bottom a fixed 28 | needs a native module |
| Blur behind elements over the camera | translucent fill only | the spec allows it |
| Status panel and event log only on a Diagnostics screen | also the former overlay as **Tools** over the camera | the measurement mode needs crosshair, marks and log over the live view |
| Door fades in over 300 ms; door dimmed while tracking is lost | the door appears at once and is not dimmed | not tried inside ViroReact's portal |
| Rooms: what a tap on a row does | it makes that room the one the app works with and leads back | the spec names no action; the room is still named by the app when it asks the server (S6 is not used yet) |
| Rooms: texts the spec does not have | "Save" (rename), "A map is being built for this room. Try again when it is done.", "That did not work. Try again.", the screen-reader label "More about {name}" | the spec names the actions, not these lines |
| Rooms: "failed to be found three sessions in a row" | counted on this phone, per AR session | the server keeps no such count |
| A ring with the percentage | the number in a plain circle, and a bar | no vector-drawing module (the spec allows the bar) |
| Floor painted as a dot grid, corners as a dot with a ring | the floor's edge only; a white dot on a small square | kept to a few scene nodes |
| Room mesh as thin lines in the scan colour | the AR engine's own mesh lines, in its colour | the engine draws them; the colour is not ours to set |
| Scan and build texts | a few lines the spec does not have: "Saving the scan…", "The scan could not start", "Stopped" after **Cancel**, "Keep going" once the minute is over, "Floor" before it is found | moments the spec's tables do not cover |
| Home while a build is running | also shows a build that failed while the user was elsewhere, until it has been looked at | otherwise a failure would go unnoticed |
| "Send again" after a restart of the app | the scan and its room are remembered, but no screen offers it (a build that the server is still working on is taken up again by itself) | the spec has no place for it; accepted in section 13 of the spec |
| Inside the space: only "Door is behind you" and the info button | the close button stays as well | a way out that does not depend on Android's back button |
| AR screen, room without a saved door: "go to Place the door" (5.9) and a sheet "This room has no door yet" (7.3) | the sheet, whose button opens the placing screen | the two places of the spec differ; the sheet says why the screen changes |
| **Save door** is enabled once the room is found | for a door that is already saved it stays disabled until something was changed | saving an unchanged door through a new alignment would move it by that alignment's error |
| "The door wasn't saved": "The server did not answer…" | the same sheet when the server answered and refused | the spec has one failure sheet |
| **Put it here** moves the door to the aimed spot | when the phone is not aimed at the floor, the door goes two metres in front of the camera | the spec has no text for "aim at the floor" |
| Coach lines once the room is found | shown until a control is used, and hidden while the adjust panel is open | they would cover the door that is being placed |
| The door "as it will look to visitors" | the same, but it cannot be walked through while it is being placed | walking into a space that is still being moved |
| **Remove the door** | a failed removal says "The door could not be removed. Try again." | the spec has no text for it |
| Adjust panel: ⟲ ⟳ | one drawn turn icon and its mirror image; the other step buttons are the characters ← → ↑ ↓ − + | no icon set in the build |
| Visitor: "This phone can't show the door" has no button | the sheet can be closed, and the app goes on | the AR engine's answer has not been tried on a device |
| Staff PIN sheets | one title the spec does not have: "Enter the current PIN" (changing the PIN) | the spec names the step, not its words |
| A screen for a server that is still connecting | the coach says "Connecting…" | the spec has no text for this moment |
| "This phone can't show AR" blocks | shown once, then the user may go on | the AR engine's answer has not been tried on a device |
| Third privacy line (delete a room) | left out; the privacy page has the way to **Rooms** | the server moves a deleted room to its trash folder and erases nothing (spec, 13.3) |
| Settings > Language "opens a list" | the list holds the languages only; there is no entry "same as the phone" | once a language is chosen in the app it stays chosen; before that the phone's is used |
| Croatian | written by the assistant, not reviewed by a native speaker | no reviewer; see the notes in `src/i18n/hr.ts` |
| The chosen space "stored per room", the same on every phone | stored per room on the phone that chose it | the server has no place for it (S5) |
| Spaces: filter chips, a download button | neither is shown | one space is built in (the chips are for more than six), and nothing can be downloaded (S7) |
| Spaces sheet: **Put behind my door** | for the space that already stands behind the door the sheet shows the tag "Behind your door" in place of the button | there is nothing to put |
| Spaces sheet: "two sentences" | a text of this app for the atrium ("The arcaded courtyard of the old customs house of Dubrovnik. Walk in under the arches and look up at the open sky.") | the spec gives no text |
| Credits page | its headings and lines are texts of this app ("The door", "Software", "Licence: …", "From …", what was changed in the model) | the spec names the page, not its words |
| Photo preview with **Share** | the preview has no Share; it says "Saved to your photos" / "Photo taken" instead, and "The photo could not be taken" when the engine refuses (texts of this app) | handing a picture file to another app needs a native module the build does not have (React Native's own share sheet takes text only on Android); the spec lists it among the additions that need a native rebuild |
| Connection page: two options, the server row, "Recognise in the cloud" | also a field "ReactVision location ID of {room}" with **Save**, the line about the room's link and **Link to the room** / **Link again**, and the "Server" row stays in Settings as well | sending a scan to ReactVision from the app is not built, so the id has to be typed in somewhere; the room has to be linked to that place once |
| (not in the spec) linking a room to its place in the cloud | an AR screen of its own: "Go to another part of the room" (three looks by the server), "Walk slowly around the room", "{n} of 8 views taken", **Finish**, "Linked" with the server's warnings / "Not linked" with three reasons | one door for both ways needs the bridge between the two maps (api-v2, section 11) |
| ReactVision: "Can't reach the cloud service" / "Check that this phone is online." | also used when the service answered and refused (plan, spend limit, no map); a second screen "This room is not set up for the cloud" when the build has no keys, or the room has no location id or is not linked (in practice rare: such a room is found through the server instead); a visitor gets "The door isn't ready" with the staff line "Cloud service not reachable or not set up" | the spec has one text for the cloud's problems |
| ReactVision: cloud scan, "Also build in the cloud", tags in Rooms, privacy lines of the cloud column | not built | they need a token endpoint on the server, the Rooms screen and the owner's account |

## Using the developer tools

This section and the next describe the developer tools (see above for how to open them).

What is on the screen:

- Top left: mode badge - green **AR** or purple **VR**. It is driven only by the
  portal's `onPortalEnter` / `onPortalExit` events.
- Below it: the **server chip**, always visible - green "Server: connected · name · N ms",
  grey or red otherwise. Tap it to open the server settings
  ([Connect to the localization server](scenario.md#connect-to-the-localization-server)).
- Below that, only when something needs attention: the **status banner**. It says in
  words what the app is doing about the doorway ("Looking for the room - attempt 2 of 5:
  hold the phone still..."), turns red when you have to act ("Check the doorway",
  "Cannot place the doorway") and then carries the button **Re-localize** (or
  **Re-place door** with the manual provider). It disappears once the doorway is placed
  and trusted.
- *Hide tools*: closes the developer tools and returns to the product's AR screen.
- Status panel: tracking state and reason, camera position and forward vector in
  AR-world coordinates, detected floor height, provider status, door pose, attach mode,
  and a line `search` about recognising the room: the attempt that is running ("attempt 2
  of 5") and how the latest search ended - event, seconds of the search, attempts, seconds
  from app start to the door, the server's quality and number of inliers. The same
  figures are in the log (`server: localize: good, 741 inliers, alignment ok` per answer,
  `measure <test> #n placed: ...` per search).
- Event log: tracking changes, provider status, door poses, portal enter/exit, everything
  the scan and the server do. The same lines go to Android's log (tag `ReactNativeJS`,
  prefix `[portal]`) and, when the server supports it, to the server's monitoring panel
  ([Device log](scenario.md#device-log-for-the-servers-monitoring-panel)).

Buttons of the debug overlay:

| Button | What it does |
| --- | --- |
| **Scan room**, **Record**, **Upload as "room"**, **Plan**, **Mesh lines**, **Save mesh**, **Reset mesh** | the room scan, see [the scenario](scenario.md#the-scenario-step-by-step) |
| **Re-place door** / **Re-localize** | manual provider: puts the doorway 2 m in front of the camera again. Self-hosted provider: looks for the room again now |
| **Attach: direct / parent** | how the portal is attached to the scene graph ([How the portal works](architecture.md#how-the-portal-works)); both must look the same |
| **Provider: manual / self-hosted** | who decides where the doorway stands. `self-hosted` (the default): where staff saved the door in the scanned room. `manual`: in front of the camera, no server needed, not tied to the room. The two stubs (`reactvision-vps`, `arcore-cloud-anchor`) exist in the code but are not offered |
| **World: sponza / test-room** | what is behind the door. `sponza` (the default) is the atrium; `test-room` is the small violet room of stage 1, kept to tell a portal problem from a problem with the big model |
| **Frame: casing / simple** | the door frame, see [How the portal works](architecture.md#how-the-portal-works) |
| **Measuring** / **Measuring: on** | measurement mode: the scan panel is replaced by the measurement panel, a crosshair marks the middle of the screen. See [Measuring where the door stands](scenario.md#measuring-where-the-door-stands) |
| **Hide log**, **Clear log** | the event log |

The shortest way to see the virtual world, without a server: enter staff mode (the lock
on the welcome panel, then a PIN), switch the developer options on (Settings, seven taps
on the version line) and tap **Door in front of the camera** there. Move the phone slowly
until the door casing appears 2 m ahead, standing on the floor and facing you. Look
through the door at the atrium, walk through it: the hall surrounds you. Turn around and
walk back through the door. If the door stands badly, look at a free piece of floor and
press **Tools**, then **Re-place door**.
