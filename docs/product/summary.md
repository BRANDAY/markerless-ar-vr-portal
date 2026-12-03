# Summary: from a university prototype to a product

21 November 2026. The working name in the documents and mock-ups is "Vrata" (Croatian for "door"); it is a
placeholder and has not been checked against trademarks.

## Second revision (21 November 2026)

Following your decision to stay "closer to the assignment", the documents and mock-ups were reworked:

- **Two modes.** A fresh install opens as a visitor: one screen, the camera, the door. Nothing is stored on the
  visitor's phone except the app: the door and the room map come from the server. Staff mode is behind a PIN.
- **Staff place the door.** After scanning, a staff member places the door on the floor where they are looking,
  fine-tunes it in steps of 5 cm and 5°, sets the width and height, and saves it to the server. The opening
  found by the server is only a hint. A saved door can be moved or removed.
- **On launch the app always recognises the room.** "Door in front of the camera" remains only in the developer
  tools.
- **ReactVision Advanced VPS is a second way to connect,** which staff choose in the settings. It needs your own
  ReactVision account and a paid plan (from $25 a month); without it this cannot be tested.
- **The work order** in `ui-spec.md` was rebuilt: first the modes and door placement, then a full pass on the
  phone (staff place the door -> the app is closed -> a visitor opens it -> the door is in place), then the rest.

Open: the name and style; where to store the door position for ReactVision (on our own server, as proposed, or
in the vendor's editor); the PIN is still stored on the device, so anyone can create one on their own phone and
enter staff mode - while the venue issues the devices, this is acceptable.

## Third revision (21 November 2026, later)

No new features: the specification was brought in line with what the app chat has already built.

- The app chat has built every interface step except one: the full pass on the phone (staff scan the room and
  place the door -> the app is closed -> a visitor opens it -> the door is in place). This is the next step.
  According to its reports, nothing has been tested on a phone yet.
- Section 13 was added to `ui-spec.md`: replies to the app chat's reports. Everything it did differently was
  accepted as it is. One text needs fixing: the question shown when a room is deleted promised that the map and
  video are erased from the server, whereas the server only moves them to its own recycle bin.
- You are not using the paid ReactVision service. The second way to connect is written in the app but has never
  been run and is not part of the demonstration: only a build with that service's keys offers it.
- There is no "Share" button after a photo: it would need a build change. The photo is saved to the gallery.

## What has been done

| File | What is inside |
|---|---|
| [competitors.md](competitors.md) | A comparison of about 40 products in six groups, with prices, links and conclusions |
| [product-concept.md](product-concept.md) | Four sales scenarios, the proposed main one, a feature list with priorities and a scope estimate |
| [ui-spec.md](ui-spec.md) | Screen map, the text of every button and message, colours and fonts, an implementation order by step for the app chat |
| [mockups/index.html](mockups/index.html) | 17 clickable phone-sized screens, light and dark theme |

The mock-ups are a drawing of the interface in a browser, not an app. Nothing in the app was changed.

## Key points from the research

- **None of the products found returns the door to the same real doorway on its own.** In all portal apps the
  door is placed by hand on the floor each time. The only similar example is a Niantic exhibition demo.
- **Third-party platforms shut down.** In two years Meta Spark, Adobe Aero and 8th Wall closed, and each time the
  authors lost their work. Having our own server is a selling point.
- **The data stays with the customer.** With all the large positioning services, images of the premises are kept
  in their cloud; running on the customer's own hardware is a separate, expensive contract with no published
  price.
- **No fee for each position fix.** The market charges about $0.005-0.01 per request or $0.60 per minute of
  server time.
- **Almost nobody offers room scanning with a floor plan on Android** - competitors only do it on iPhones with
  lidar.
- **Weak points:** a single app, Android only; only a developer can currently install the server; a full cycle
  in a real room on a phone has not been completed yet; there is no measured accuracy. A ready-made paid service
  (ReactVision, from $25 a month) has appeared in the same library the app is written on.

## What I propose

1. **Main scenario: museums and heritage sites** (approved by the owner on 21 November 2026). A staff member
   scans a hall once and chooses what is behind the door; visitors are given a venue device or open the app on
   their own Android phone. The room is permanent, the network is our own, the first space is already
   historical, and issuing devices removes the iPhone question. Real estate is the second step: it needs the
   customer's own model to be uploaded.
2. **Two modes:** visitor (one screen, the door only from the server) and staff (scanning, door placement, rooms,
   settings behind a code). Everything for debugging goes in developer mode, entered by tapping the version
   number seven times.
3. **Interface:** one main button on the screen, in amber; no more than four elements over the camera; teal shows
   everything the app has understood about the real room (walls during scanning, the plan, the wall warning),
   amber shows the door and the main action.
4. **Scanning as one flow** instead of three buttons: preparation -> a walk-around with a single hint on the
   screen -> upload and processing with a percentage and steps -> the room plan -> the staff member places the
   door and saves it.
5. **Inside the space:** a grid where a real wall is close (the server already knows the walls) and a "door
   behind you" pointer. Moving further than the room allows is done by tapping a ring on the floor, in the
   second phase.

## What you need to decide

1. ~~Main scenario~~ - decided on 21 November 2026: museums and heritage sites.
2. **Name and brand style:** "Vrata" and the amber-and-teal palette are placeholders.
3. ~~Contents of the first version~~ - decided on 21 November 2026, as in section 6 of `product-concept.md`: the
   new interface, scanning with confirmation of the opening, the main screen, rooms, 2-3 spaces, visitor mode,
   the wall warning, photos, English and Croatian, the server installer and deleting a room on the server.
4. ~~Devices~~ - decided on 21 November 2026: the main scheme is that the venue issues the devices; visitors'
   Android phones are an addition.
5. ~~Cloud server~~ - decided on 21 November 2026: the main one is our own server. We are not building our own
   cloud. The ready-made ReactVision Advanced VPS service is connected as the second way.

## What is important to know

- The specification and mock-ups have not been tested on a phone: that is a task for the app chat, following the
  steps in `ui-spec.md`. Steps 0-3 do not touch scanning and room search, so they can be done now.
- Some features need server changes (deleting and renaming a room, choosing the space on the server,
  recognising which of several rooms the phone is in, the installer). The list is in section 9 of `ui-spec.md`.
- The price for a venue is an assumption based on the published prices of similar products (roughly 1-10
  thousand euros a year for a venue programme); it must be tested in conversations with two or three museums.
- Licences must be checked before selling: the Sponza model has two contradictory licence statements, and the
  models the server uses to match frames and find doors have not been checked for commercial use.
- Not verified: Google Play ratings, and the prices of Vuforia, Histovery and a few others (the list is at the
  end of `competitors.md`).
