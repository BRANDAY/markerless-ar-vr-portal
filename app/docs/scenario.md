# The scenario: connect, scan, place the door

The whole scenario step by step: connecting to the localisation server, scanning a room, putting the door into the real doorway, keeping it in place, and checking it all without a phone. Back to the [app README](../README.md).

## The scenario, step by step

Connection, scanning, portal, with the developer tools. Steps 1 to 4 have been seen on a
phone with the build before the product screens (step 4 only with a recording too short
to build a map from); steps 5 to 7 have not. With the product screens the connection is
made on **Find the server**, a room is scanned with the guided scan (Home, **Scan this
room**) and the door is opened from Home; the scan panel described here is still in the
tools and sends its recording as the room `room`.

1. **Start the server** on a computer in the same network (project
   [`localization-server`](https://github.com/BRANDAY/arportal-localization-server), its README: `uv run locserver-serve`). It prints
   its address.
2. **Connect.** Start the app; tap the server chip, then **Find automatically** (takes up
   to 52 s) or type the address and **Test connection**. The chip turns green. The
   address is remembered. Details and troubleshooting:
   [Connect to the localization server](#connect-to-the-localization-server).
3. **Scan.** Open the real door of the room. Press **Scan room**: the planes the phone
   finds are highlighted (walls cyan, floor green, ceiling violet, other surfaces
   yellow, a red cube with a post where two walls meet) and the panel counts the
   triangles of the room mesh. Press **Record** and walk slowly through the room for one
   to two minutes, looking at the walls: every wall, the floor edges, the corners, and
   the whole door from at least two places 1.5 m or more away. Turning on the spot is
   not enough - the server needs sideways movement. Press **Stop rec**.
4. **Upload.** Press **Upload as "room"**. The panel shows the upload in percent, then
   the build on the server: overall percent, "step 3/7 matching", the remaining time. A
   build takes minutes. **Cancel** stops it. If the server cannot build a map it says why
   and the app shows that text ("The room could not be reconstructed... Record again,
   slower, walking along the walls").
5. **Plan, then the door.** When the build has succeeded the server's room plan is
   drawn in orange (walls, corner posts, floor outline; door openings in white) and the
   provider switches to `self-hosted`. **Plan: on/off** hides the plan. No door stands
   yet: close the tools and choose **Place the door** in the sheet "This room has no door
   yet", put the door where it should stand and save it
   ([Placing the door](interface.md#placing-the-door)). Open the door from Home and walk through.
6. **Next session.** Start the app in the same room, connect, choose **Provider:
   self-hosted**. Once tracking is NORMAL the app records a 1.2 s clip, sends it to the
   server and places plan and door from the answer; the banner shows the attempts. Hold
   the phone still, pointed at a part of the room with detail (not a bare wall).
7. **If it goes wrong.** "Room not recognised": look at another part of the room and
   press **Re-localize**. "No door has been saved": close the tools; the sheet "This room
   has no door yet" leads to **Place the door**. The app never substitutes a position of
   its own. Tracking lost: see
   [Keeping the doorway in place](#keeping-the-doorway-in-place).

The map is always called `room`, and a new upload replaces it.

## Connect to the localization server

The localization server is a separate project ([`localization-server`](https://github.com/BRANDAY/arportal-localization-server),
Python; a git submodule of this repository). It runs
on a computer; the phone talks to it over the local network with plain HTTP. **No address
is built into the app** — it is found automatically or typed in, on whatever network you
are on. This section is about establishing and watching the connection; what travels
over it is in [Scan a room](#scan-a-room-and-put-the-door-into-the-real-doorway).

### Steps

1. Start the server on the computer (see the server project's README; default port
   **8077**). To try the app's connection screen without the real server, this repository
   has a stand-in that answers only the health check:

   ```powershell
   node scripts/mock-server.mjs
   ```

   It prints the addresses of the computer.
2. Put the phone on the **same Wi-Fi network** as the computer (the computer may be on a
   cable of the same router). Mobile data can stay switched on: the app sends its
   requests over Wi-Fi even when the phone prefers mobile data.
3. Allow the port through the computer's firewall, once (administrator PowerShell). This
   is a system setting, so no script here does it:

   ```powershell
   New-NetFirewallRule -DisplayName "locserver 8077" -Direction Inbound -Protocol TCP -LocalPort 8077 -Action Allow -Profile Private
   ```

   The rule applies while Windows treats the network as *Private*. If the network is
   marked *Public* (check with `Get-NetConnectionProfile`), either switch it to Private
   in Settings → Network & internet → the connection's properties, or — only on a network
   you trust — create the rule with `-Profile Private,Public`. Remove the rule with
   `Remove-NetFirewallRule -DisplayName "locserver 8077"`.
4. In the app tap the server chip, then **Find automatically**. The app takes the phone's
   own Wi-Fi address and asks the other 253 addresses of that /24 network for
   `GET /health` on the port - first the address ending in `.1`, then nearest addresses
   first -, a new one every 0.2 s. (`.1` first is for a network that the server's own
   computer shares, for example Windows' "Mobile hotspot": the computer is then
   `192.168.137.1` and the phone gets an address far from it. Not tried on such a
   network; the computer's firewall must let port 8077 in on that network too.) It accepts
   only an answer that identifies itself as this project's server, connects to the first
   one that does and stops. This takes **up to about a minute** (52 s for the whole
   network) and is slow on purpose — see [Why the search is slow](#why-the-search-is-slow).
5. Or type the computer's address into the field (`host` or `host:port`, `http://`
   optional; the port defaults to 8077) and press **Test connection**. On Windows the
   address is the "IPv4 Address" line of `ipconfig` for the Wi-Fi/Ethernet adapter.

The last address that connected is saved on the phone and tried first at the next start.
**Forget** removes it. A port typed into the field is also used by the automatic search.

### What the chip says

| Chip | Meaning |
| --- | --- |
| grey **Server: not set up** | no address known yet |
| grey **Server: searching n/253** | the automatic search is running |
| grey **Server: connecting...** | an address is set, waiting for the first answer |
| green **Server: connected · name · N ms** | the server answers the health check and is compatible; `N` is the round-trip time of the last check |
| red **Server: unreachable** | no usable answer: server not running, wrong address, different network, firewall — or something else answers at that address. The settings panel shows the reason |
| red **Server: incompatible** | it is this project's server, but with an API version the app does not support (the app supports API version 1) |

While the app is in the foreground it re-checks the server every 3 seconds (paused in the
background). One missed check is tolerated; after two in a row the chip turns red, and
it turns green again by itself when the server is back. Every change is written to the
event log.

The bottom of the settings panel shows the phone's own Wi-Fi address, refreshed every two
seconds, and says so when the phone currently prefers mobile data.

### Why the search is slow

The first version of the search asked 24 addresses at a time (about 48 a second) and was
done in 6 seconds — and on the test network it never found the server and broke the
phone's Wi-Fi. What was measured there (Xiaomi 14 Ultra on the Wi-Fi of a home router,
computer on a cable of the same router):

- A connection attempt to an address nobody uses makes the phone send 3 ARP broadcasts
  ("who has this address?"). A /24 is almost entirely such addresses, so the fast search
  produced about 145 broadcasts a second.
- Counting the broadcasts that arrive at the computer while the phone tries unused
  addresses at a fixed pace: at 5 addresses a second all of them arrived (183 counted, 180
  expected), at 8 a second also (183 of 177), at 15 a second only the first 57 of 180, at
  30 and 48 a second practically none.
- Once that happens, **all** broadcasts of the phone are dropped for a minute or two, even
  slow ones. The phone can then not look up any address it does not already know: the
  server's computer gives "no route to host" although it is running, while a computer
  whose hardware address the phone already knows stays reachable. During one search the
  phone could not look up the router itself any more, and Android reported the Wi-Fi as
  lost and reconnected (`IpReachabilityMonitor: FAILURE: LOST_PROVISIONING` in logcat).
  Afterwards the phone hopped between the router's two Wi-Fi names and for a few minutes
  kept mobile data as its main connection.
- With the network left alone, a single request from the phone to the computer worked at
  once, also when the phone did not yet know the computer's hardware address.

Whether the router or the phone's own Wi-Fi part does the dropping was not established;
either way it is a flood protection that the fast search triggered. The search now starts
one request every 0.2 s (5 addresses a second, at most about 15 broadcasts a second), with
a 1.5 s timeout per address. Other routers may have other limits: if the search finds
nothing, type the address in — that is a single request and always safe.

A search that needs one packet instead of hundreds would need the server's help (answering
a broadcast or announcing itself with mDNS); the server does not offer that today.

### Troubleshooting

- **"The phone is not connected to Wi-Fi"** — no Wi-Fi network is connected at all. The
  server is on a local network, which mobile data cannot reach. (Wi-Fi connected but
  mobile data preferred by the phone is a different case and works, see below.)
- **The phone shows the Wi-Fi sign with an exclamation mark, or uses mobile data although
  Wi-Fi is connected** — Android does this when the Wi-Fi has no internet access (a router
  without an uplink, as at a demo) or when it judges the Wi-Fi to be poor. An app's
  connections then normally leave over mobile data and never reach a local address. This
  app asks Android for the Wi-Fi network and binds its connections to it, so the server
  stays reachable; the settings panel then says "The phone currently prefers mobile
  data; the app talks to the server over Wi-Fi anyway". If it says instead that the app
  could not switch to Wi-Fi, turn mobile data off.
- **Search finds nothing, typed address is unreachable**
  - Is the server running, and listening on all interfaces (not only `localhost`)? On the
    computer itself `curl.exe http://localhost:8077/health` must answer.
  - Firewall rule from step 3 present, and does the network profile match it?
  - Same network? Compare the first three numbers of the phone's address (Settings →
    Wi-Fi → network details) with the computer's.
- **The search finds nothing although the server runs and the firewall is open** — type
  the computer's address in and press **Test connection**. A single request works on
  networks where a search does not: some routers (or phones) drop a device's broadcasts
  when it sends many of them, and a search has to send many, see
  [Why the search is slow](#why-the-search-is-slow). If a search has just failed, wait a
  minute or two before trying the typed address, or switch the phone's Wi-Fi off and on.
- **Guest, university, hotel and some office networks** isolate clients from each other
  ("client isolation" / "AP isolation"): devices can reach the internet but not one
  another, and nothing in the app can change that. Use a network without isolation — a
  home router, or the phone's own hotspot.
- **Phone hotspot**: turn on the hotspot, connect the computer to it, start the server.
  The automatic search usually cannot work in this setup (the phone is not a Wi-Fi client
  then), so type the computer's address by hand — `ipconfig` on the computer shows it.
- **Network larger than /24** (addresses differing in more than the last number): the
  search only covers the phone's own /24. Type the address in.
- **VPN on the phone or the computer** often blocks local traffic: switch it off.
- **"Incompatible"**: app and server are from different versions of the project; update
  both to the same commit.

### How it is built

- `src/server/core/` is plain TypeScript without React Native imports and is unit-tested
  in Node (`npm test`; 212 tests in all with those of `src/room/`, `src/door/core/`, `src/spaces/core/`, `src/localization/core/`, `src/measure/core/`, `src/ui/core/` and `src/i18n/`, including a local mock of the server contract):
  `address.ts` (parsing what the user types), `subnet.ts` (which addresses to probe),
  `health.ts` (validation of the `/health` answer), `client.ts` (**the only module that
  makes HTTP requests** — stage 2b adds `POST /localize` there), `discovery.ts` (paced scan
  with progress, cancel and early stop), `phoneNetwork.ts` (what the settings panel says
  about the phone's network), `connectionMachine.ts` (the state machine).
- `src/server/ServerConnection.ts` adds the impure parts: heartbeat timer, foreground /
  background, the phone's network state (`src/server/wifiRoute.ts`), the saved address
  (`src/server/storage.ts`, a JSON file in the app's private storage via
  `expo-file-system`).
- `modules/wifi-route/` is a small native Android module (Kotlin, Expo Modules API),
  picked up by Expo autolinking from the `modules/` folder — nothing in the generated
  `android/` folder is edited by hand. `start()` calls `ConnectivityManager.requestNetwork`
  for the Wi-Fi transport (without requiring internet access) and binds the whole process
  to that network with `bindProcessToNetwork` while it exists; `getState()` returns
  whether a Wi-Fi network is connected, the phone's IPv4 address on it, whether the
  process is bound, and what the phone's default network is. It adds the normal
  (dialog-free) permission `CHANGE_NETWORK_STATE`. Process-wide binding fits because the
  app talks to nothing but the local server; a provider that needs the internet would
  have to bind per connection instead.
- `GET /health` contract the app relies on: JSON with `service` =
  `"arportal-localization-server"`, integer `api_version`, `server_version`,
  `server_name`, `status` = `"ok"`. `device`, `device_name` and `maps` are shown when
  present and ignored when not.
- Plain HTTP is allowed in all build types by `usesCleartextTraffic` set through the
  `expo-build-properties` config plugin in `app.json` (Android blocks cleartext traffic
  by default). There is no encryption or authentication between app and server: use it on
  networks you trust.
- The `self-hosted` localization provider takes the server's base URL from this
  connection and currently reports "connected, localisation not implemented yet
  (stage 2b)".

## Scan a room and put the door into the real doorway

The steps are in [The scenario, step by step](#the-scenario-step-by-step); this section
says how it works.

**On the phone.** The scan mode asks the AR engine for horizontal and vertical planes and
for its fused room mesh. `src/room/roomGeometry.ts` turns the plane anchors into a room
model (walls, floor, ceiling, corners; pure, unit-tested) and `src/ar/RoomScanLayer.tsx`
draws it. The planes belong to the AR session, which keeps them while the phone looks
elsewhere, so the picture builds up as you turn. **Mesh lines** draws the mesh as a
wireframe, **Reset mesh** forgets it, **Save mesh** writes planes and mesh to a capture
folder without recording.

**A capture** is a folder in the app's private storage: the camera video, one camera
pose per frame, the planes, and the room mesh (the engine's own file and a PLY copy made
by the app). Its exact content, checked against captures from a phone, is specified in
[`docs/capture-format.md`](capture-format.md). `src/room/scanController.ts` drives
the engine's recorder and mesh.

**To the server.** `src/room/roomServer.ts` sends video, poses and the PLY mesh to
`POST /maps/room/recording`, follows the build job every 1.5 s and fetches the room plan
and the doorway (`GET /maps/room/room`, `/portal`). The contract is
[`localization-server/docs/api-v2.md`](https://github.com/BRANDAY/arportal-localization-server/blob/main/docs/api-v2.md). All HTTP is in `src/server/core/client.ts`, the
parsing of the answers in `src/server/core/roomPlan.ts` (both unit-tested).
`src/ar/ServerRoomLayer.tsx` draws the server's plan.

**The door.** A map built from a recording has the coordinate frame of the AR session
that recorded it, so in the developer tools the plan can be drawn right after the build.
In any later session the frames differ; then a short clip with its camera poses goes to
`POST /localize`, and the answer carries the plan, the door staff saved and the doorway
the server suggests, all transformed into the current session.

A door is shown only where staff saved one ([Placing the door](interface.md#placing-the-door)). If
the room has **no saved door**, nothing is placed and the status says so; a doorway the
server found by itself is only offered on the placing screen. The app never substitutes
a position of its own.

### One door, whatever recognises the room

The owner's decision of 2026-11-21: one approach to the door for every way of recognising
the room, so that switching between the venue's server and ReactVision Advanced VPS is
seamless ([`localization-server/docs/api-v2.md`](https://github.com/BRANDAY/arportal-localization-server/blob/main/docs/api-v2.md), section 5).

- **One door record per room**: its pose in the room's frame, width, height. It is kept
  by the venue's server and does not depend on how a phone finds the room.
- **A way of recognising the room answers one question**: where is the room's frame in
  this AR session (`RoomFix` in `src/localization/types.ts`: a 4x4 transform, whether
  the way calls its answer weak, the name of the frame). It knows nothing about the door.
  The `self-hosted` provider reads the transform from `/localize`
  (`alignment.T_arworld_from_map`); for a room scanned in this very session it is the
  identity.
- **One place puts the door**: `src/door/DoorPlacer.ts`. It reads the door record
  (`GET /maps/{id}/portal`; the copy read last when the server does not answer), does
  the sum

  ```
  door in the session = room in the session x door in the room
  ```

  (`src/door/core/placement.ts`, `roomFrame.ts`: pure, unit-tested) and applies the
  rules of [Keeping the doorway in place](#keeping-the-doorway-in-place): place, keep,
  move, ignore. It also tells the placing screen that the room is found.
- **Saving is the same sum backwards**: the door placed in the session goes into the
  room's frame through the transform the room was recognised with, and becomes the
  record. Nothing in the placing screen depends on the way.

The server still multiplies the door out itself (`alignment.portal`); the app no longer
reads it. `npm run e2e:server` compares the two sums on a real server.

One thing changed with this for the better: whether two answers mean "the same door" used
to compare the middle Euler angle of the two poses, which the server keeps within 90
degrees (a heading of 110 arrives as `[180, 70, 180]`); it now compares headings.

### Keeping the doorway in place

The rules are in `src/localization/core/relocalization.ts` (pure, unit-tested) and are
applied by the door layer (`src/door/DoorPlacer.ts`) to the answers of whatever way
recognises the room; the search itself (attempts, pauses, tracking loss) is the
provider's. **None of this has been tried on a device.**

- **Tracking loss.** Tracking that is away for less than 1.5 s is a hiccup and changes
  nothing (switching the scan mode causes one of about half a second). Longer than that
  is an interruption: the door **stays where it was** but is no longer trusted, the
  banner says "tracking lost - the doorway stays where it was, but it may be off", and
  as soon as tracking is back the room is looked for again. The server-side session id
  changes then, because the AR world frame may have changed.
- **Looking for the room** happens in episodes: at the start, after an interruption,
  when **Re-localize** is pressed, and to confirm a weak answer. An episode makes a
  limited number of attempts (5, or 3 on request, 2 to confirm) with growing pauses
  (0, 1.5, 3, 6, 10 s) and then stops and says what to do.
- **What an answer does to the door.** Nothing shown yet: the door is placed. The answer
  agrees with the door shown (within 15 cm and 6 degrees): the door is left alone and
  counts as confirmed. A good answer elsewhere: the door is moved, and the log says by
  how many metres and degrees. A weak answer elsewhere: ignored if the door is trusted,
  accepted if it is not (after an interruption) and then checked by another look. The
  door never moves or disappears without a log line and a status.
- **While you are inside** the virtual world an automatic correction waits until you are
  back on the AR side: moving the portal around somebody behind it would throw them out.
- With the **manual** provider there is nothing to check a pose against: after an
  interruption the door is kept and the status says "press Re-place door if it has moved".

### Device log for the server's monitoring panel

A server that announces the capability `device_log` gets the app's event log and its
current state (`api-v2.md`, section 9), so that somebody at the PC can follow what the
phone is doing. Every request carries `X-Device-Id` (made once per installation and kept
in the app's private storage), `X-Device-Name` (manufacturer and model), `X-Session-Id`
(one per app run) and `X-App-Version`. Events are sent in batches - when 20 are waiting,
or every 2 s, at once for an error - and an empty batch every 5 s keeps the state current.
The state names the step of the scenario: `connecting`, `connected`, `scanning`,
`uploading`, `building`, `ready`, `localizing`, `portal_placed`, `inside`, `error`.
Nothing is sent per frame; one timer per second decides whether a request is due, and a
failed request only makes the events wait (at most 500 are kept). Code:
`src/server/core/deviceLog.ts` (pure, unit-tested), `src/server/deviceLogger.ts`.
Checked against the server on the PC; **not yet run from a phone**.

### End-to-end check without a phone

```powershell
npm run e2e:server -- http://127.0.0.1:8077 <folder with video.mp4 and session.jsonl> [map id] [--localize-only] [--door]
```

runs the app's own client code and decision rules against a real server from the PC
(`src/server/core/server.e2e.ts`): health, device log, upload, following the build, room
plan, door, a localisation with the recording used as the clip, and then what a staff
member and a visitor do with the door: a door placed in the clip's AR session is saved in
the room's frame, a second localisation in that session has to bring it back, and the
door is removed again. The door is worked out the way the app's door layer does it (room
transform of the answer x door record), and compared with the door the server multiplies
out itself. The
map id defaults to `app_e2e` and is replaced on the server. With `--localize-only`
nothing is uploaded and an existing map is used; the door part **replaces and then
removes the map's door**, so with `--localize-only` it runs only when `--door` is given
too.

Result of the last runs on the development PC (GTX 1050 Ti), 2026-11-21, with the server
project's test recording of 30 frames from the public TUM room sequence (not a phone
recording). The upload and the build were run against server 0.4.0; everything from the
localisation on was run again against server 0.5.0 after the door layer was introduced
(`run4`, `run5`). Logs: `E:\VR-FESB\device-tests\2026-11-21\e2e\`.

| Step | Result |
| --- | --- |
| Health, capabilities (`staff_door`, `door_size`, `rooms_admin` among them) | ok |
| Device log: batch accepted, a repeated batch counted as duplicates | ok |
| Upload accepted, build followed to its end | ok, 293 s |
| Room plan and door of the new map parsed | 2 walls, 1 corner, 1 door opening; no door (`source: none`), and no suggestion: the server did not consider the opening sure enough |
| Localisation with the recording as the clip | answered in 2.1 s, "good", 740 inliers, with the room transform (`alignment.T_arworld_from_map`); the app's decision: **no saved door, nothing placed** |
| A door placed in the clip's session (0.85 × 2.05 m, turned by 35 degrees), saved in the room's frame | accepted (`alignment_used: map`); the server shows it as `manual`, confirmed, with its size; `GET /maps` lists the room as one with a door for visitors |
| A second localisation in that session, as a visitor: the app's own sum, room transform x door record | the door stands **0.0 cm and 0.0 degrees** from where it was placed, with its size; the app's decision: **place** |
| The app's own sum against the door the server multiplied out for the same answer | **0.0 mm, 0.00 degrees** apart, on both rooms |
| The door removed | ok; the room has no door for visitors again |
| The second way with a made-up service (place, bridge from 8 samples, the same door through the bridge, place removed) | the bridge puts the door **2.0 cm** from the truth (the server's estimate: 3.3 cm, with its warning about the session's alignment); the door through the second way stands **1.7 cm and 0.3 degrees** from where it was placed; `GET /maps` lists the room as recognisable through `self-hosted, reactvision` (server 0.6.0, `run7`) |
| The room's name: renamed, listed under the new name, named back (`PATCH /maps/{id}` with `label`) | all three pass (server 0.6.0, `run8`). Deleting a room is not tried: it would take the test's room away |
| The same clip against an existing map with a door set by hand (`--localize-only`, map `tum_room`) | answered in 2.5 s, "good", 1075 inliers; the app's decision: **place**; the door stands **2.3 cm** from where the recording's known transform puts it |

The zero in the second localisation is expected and says less than it seems: the door
was written into the room's frame and read back through the same room transform, so it
shows that the app's sum is right in both directions and agrees with the server's, not
how well a room is found again. The 2.3 cm of the last row is the figure for that, on a test
recording. A first run on 2026-11-20 was cut off when the server was restarted; the
app's client reported the job as failed with the server's reason.

What it cannot cover, because it needs React Native or a camera: how the phone encodes
the upload from file paths, the upload progress, the recorder, the 1.2 s clip, and
everything that is drawn.

### Measuring where the door stands

For the checks of assignment task 5 the app keeps a record of every localisation and can
compare the door with the real opening. **Written and unit-tested on the PC, never run on
a phone.** The procedure, the buttons and the record format are in
[`docs/test-protocol.md`](test-protocol.md); the shot list of the demo video is in
[`docs/demo-video.md`](demo-video.md).

- **Always, without pressing anything**: when a search for the doorway ends, a record is
  written - what happened (`placed`, `moved`, `confirmed`, `kept`, `not-found`,
  `no-doorway`), the door pose in the session's frame, the server's quality and inlier
  count, the time the search took, the time since app start and the number of attempts.
- **Measurement mode** (**Measuring** in the debug overlay): choose the test with
  **Test: ...** (`baseline`, `restart`, `angle`, `lighting`, `tracking-loss`,
  `walk-through`; the choice survives a restart of the app), mark the two bottom corners
  of the real door opening with **Mark left** and **Mark right** (crosshair on the corner
  where the jamb meets the floor; a thin post appears on each mark), press **Measure**.
  The panel and the log then say how far the door is from the real opening: position
  along and across the wall and in height, heading, width, and whether that is inside
  the tolerance of **10 cm and 5 degrees - our assumption, the assignment gives none**.
- Sessions have different coordinate frames, so the corners are marked again in every
  session; the comparison is always door against marks of the same session.
- Every record goes to the event log (and with it to the server's panel and its
  `work/device-logs/<device>.jsonl`), and to `measurements/<run id>.jsonl` in the app's
  documents directory.

```powershell
npm run measure:report -- <file or folder> [--trials]
```

prints a table per test from any of those files: trials, how often the door came back,
how many trials are inside the tolerance, median / mean / maximum of position, heading
and times. Code: `src/measure/` (`core/measurement.ts` is the arithmetic and the format,
with tests).
