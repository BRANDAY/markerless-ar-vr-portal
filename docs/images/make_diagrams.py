"""Draw the README pictures: the C4 diagrams of the system and of the app (levels 1-3).

    uv run python docs/images/make_diagrams.py

Writes the SVG sources next to this file and, if Microsoft Edge is installed, a PNG of each
(rendered at twice the size). Edit the texts and coordinates below and run it again.
"""
from __future__ import annotations

import html
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"

# C4 colours (the usual ones from the C4 model's examples)
PERSON = "#08427b"
SYSTEM = "#1168bd"
CONTAINER = "#438dd5"
COMPONENT = "#85bbf0"
EXTERNAL = "#8a8a8a"
STORE = "#438dd5"
LINE = "#5f6b7a"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def wrap(text: str, width: float, size: float, factor: float = 0.53) -> list[str]:
    """Greedy word wrap by an estimate of the average glyph width."""
    max_chars = max(4, int(width / (size * factor)))
    out, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > max_chars:
            out.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        out.append(cur)
    return out


class Svg:
    def __init__(self, w: int, h: int, bg: str = "#ffffff", border: bool = True):
        self.w, self.h = w, h
        self.parts: list[str] = []
        self.defs = f"""<defs>
  <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
    <path d="M0 0L10 5L0 10Z" fill="{LINE}"/></marker>
  <marker id="arrT" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
    <path d="M0 0L10 5L0 10Z" fill="#5eead4"/></marker>
  <marker id="arrA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
    <path d="M0 0L10 5L0 10Z" fill="#fbbf24"/></marker>
  <filter id="sh" x="-10%" y="-10%" width="120%" height="130%">
    <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0b1220" flood-opacity="0.18"/></filter>
</defs>"""
        if border:
            self.add(f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="{bg}" stroke="#d6dde6"/>')
        else:
            self.add(f'<rect width="{w}" height="{h}" fill="{bg}"/>')

    def add(self, s: str) -> None:
        self.parts.append(s)

    def text(self, x, y, s, size=15, fill="#1f2937", weight=400, anchor="start", opacity=1.0, italic=False):
        style = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
                 f'text-anchor="{anchor}" opacity="{opacity}"{style}>{esc(s)}</text>')

    def block(self, cx, cy, name, kind, desc, w, fg="#ffffff", name_size=17, desc_size=14):
        """Name, [kind], description, centred on (cx, cy)."""
        lines = [(name, name_size, 700, 1.0)]
        lines += [(k, 13, 400, 0.85) for k in wrap(kind, w, 13)]
        d = wrap(desc, w, desc_size) if desc else []
        heights = [name_size * 1.3] + [13 * 1.35] * (len(lines) - 1) + ([6] if d else []) + [desc_size * 1.35] * len(d)
        y = cy - sum(heights) / 2 + name_size
        for i, (s, size, wt, op) in enumerate(lines):
            self.text(cx, y, s, size, fg, wt, "middle", op)
            y += 13 * 1.35 if i < len(lines) - 1 else 0
            if i == 0:
                y += 0  # spacing handled by next line height
        y += 6 + desc_size * 1.35 if d else 0
        for s in d:
            self.text(cx, y, s, desc_size, fg, 400, "middle", 0.95)
            y += desc_size * 1.35

    def box(self, x, y, w, h, name, kind, desc, fill, fg="#ffffff", dashed=False, rx=12):
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        stroke = "#5f6b7a" if dashed else fill
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="1.5"{dash} filter="url(#sh)"/>')
        self.block(x + w / 2, y + h / 2, name, kind, desc, w - 28, fg)

    def person(self, cx, top, w, h, name, kind, desc, fill=PERSON):
        r = 27
        self.add(f'<circle cx="{cx}" cy="{top + r}" r="{r}" fill="{fill}" filter="url(#sh)"/>')
        self.add(f'<rect x="{cx - w / 2}" y="{top + 2 * r - 4}" width="{w}" height="{h}" rx="26" fill="{fill}" filter="url(#sh)"/>')
        self.block(cx, top + 2 * r - 4 + h / 2, name, kind, desc, w - 32)

    def store(self, x, y, w, h, name, kind, desc, fill=STORE, fg="#ffffff"):
        e = 12
        self.add(f'<path d="M{x} {y + e}V{y + h - e}A{w / 2} {e} 0 0 0 {x + w} {y + h - e}V{y + e}" fill="{fill}" filter="url(#sh)"/>')
        self.add(f'<ellipse cx="{x + w / 2}" cy="{y + e}" rx="{w / 2}" ry="{e}" fill="{fill}"/>')
        self.add(f'<ellipse cx="{x + w / 2}" cy="{y + e}" rx="{w / 2}" ry="{e}" fill="none" stroke="#ffffff" stroke-opacity="0.55"/>')
        self.block(x + w / 2, y + h / 2 + 6, name, kind, desc, w - 28, fg)

    def boundary(self, x, y, w, h, name, kind):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#f5f8fc" stroke="#7a8796" '
                 f'stroke-width="1.5" stroke-dasharray="9 6"/>')
        self.text(x + 18, y + h - 34, name, 16, "#334155", 700)
        self.text(x + 18, y + h - 15, kind, 13, "#475569")

    def arrow(self, pts, label="", tech="", lx=None, ly=None, anchor="middle", dashed=False, width=230, marker="arr",
              color=LINE, label_color="#334155", bg=False):
        d = "M" + "L".join(f"{px} {py}" for px, py in pts)
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.6"{dash} marker-end="url(#{marker})"/>')
        if label:
            if lx is None:
                (ax, ay), (bx, by) = pts[len(pts) // 2 - 1], pts[len(pts) // 2]
                lx, ly = (ax + bx) / 2, (ay + by) / 2 - 8
            y = ly
            lines = wrap(label, width, 13.5)
            if bg:
                n = len(lines) + (len(wrap(f"[{tech}]", width, 12.5)) if tech else 0)
                longest = max([len(x) for x in lines] + ([len(tech) + 2] if tech else [])) * 13.5 * 0.55
                bx = lx - longest / 2 if anchor == "middle" else (lx if anchor == "start" else lx - longest)
                self.add(f'<rect x="{bx - 6}" y="{ly - 14}" width="{longest + 12}" height="{n * 17 + 4}" rx="4" fill="#ffffff"/>')
            for s in lines:
                self.text(lx, y, s, 13.5, label_color, 600, anchor)
                y += 17
            if tech:
                for s in wrap(f"[{tech}]", width, 12.5):
                    self.text(lx, y, s, 12.5, "#64748b", 400, anchor)
                    y += 16

    def legend(self, x, y, items):
        for fill, label, shape in items:
            if shape == "person":
                self.add(f'<circle cx="{x + 9}" cy="{y - 5}" r="8" fill="{fill}"/>')
            elif shape == "dashed":
                self.add(f'<rect x="{x}" y="{y - 13}" width="18" height="16" rx="4" fill="none" stroke="#5f6b7a" stroke-dasharray="4 3"/>')
            else:
                self.add(f'<rect x="{x}" y="{y - 13}" width="18" height="16" rx="4" fill="{fill}"/>')
            self.text(x + 26, y, label, 13, "#475569")
            x += 34 + len(label) * 6.9

    def save(self, name: str) -> Path:
        body = "\n".join(self.parts)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
               f'height="{self.h}" font-family="{FONT}">\n{self.defs}\n{body}\n</svg>\n')
        p = HERE / f"{name}.svg"
        p.write_text(svg, encoding="utf-8", newline="\n")
        return p


# ---------------------------------------------------------------- C4 level 1: system context

def context() -> Path:
    s = Svg(1200, 660)
    s.text(36, 48, "Level 1 · System context", 22, "#0f172a", 700)
    s.text(36, 74, "Who uses the AR portal and which other systems it relies on.", 15, "#475569")
    s.person(160, 110, 240, 132, "Staff member", "[Person]", "Scans a room once, places the door.")
    s.person(160, 390, 240, 132, "Visitor", "[Person]", "Sees the door, walks into the virtual room and back.")
    s.box(470, 250, 300, 210, "Markerless AR-to-VR Portal", "[Software System: Android app + localisation server on a PC]",
          "Recognises a scanned room without markers and keeps a doorway into a virtual room at the same real place.",
          SYSTEM)
    s.box(930, 210, 240, 160, "ARCore", "[Software System: Google Play Services for AR, on the phone]",
          "Camera tracking, planes and depth.", EXTERNAL)
    s.box(930, 410, 240, 170, "Cloud localisation", "[ReactVision Advanced VPS, ARCore Cloud Anchors; optional]",
          "Ready-made services. Provider code written, never run.", "#ffffff", fg="#475569", dashed=True)
    s.arrow([(280, 250), (470, 310)], "Scans the room once, places and saves the door", lx=385, ly=236, width=150)
    s.arrow([(280, 470), (470, 410)], "Looks through the phone, walks in and out", lx=385, ly=478, width=150)
    s.arrow([(770, 295), (930, 295)], "Tracks the camera", "through ViroReact", lx=850, ly=262, width=150)
    s.arrow([(770, 440), (930, 440)], "Finds the room", "optional, HTTPS", lx=850, ly=407, width=150, dashed=True)
    s.legend(640, 636, [(PERSON, "Person", "person"), (SYSTEM, "System in scope", "rect"),
                        (EXTERNAL, "Other system", "rect"), ("", "Optional", "dashed")])
    return s.save("c4-context")


# ---------------------------------------------------------------- C4 level 2: containers

def containers() -> Path:
    s = Svg(1240, 880)
    s.text(36, 48, "Level 2 · Containers", 22, "#0f172a", 700)
    s.text(36, 74, "What runs on the phone and on the PC, and where the data lives.", 15, "#475569")
    s.boundary(330, 100, 880, 580, "Markerless AR-to-VR Portal", "[Software System]")
    s.person(140, 100, 220, 110, "Visitor", "[Person]", "Opens the app, walks in.")
    s.person(140, 320, 220, 110, "Staff member", "[Person]", "Scans, places the door.")
    s.box(380, 140, 300, 300, "Mobile app", "[Container: Android; React Native 0.88, Expo SDK 58, ViroReact 3.2]",
          "Staff and visitor modes: scans the room, shows the door and the portal into the virtual room.", CONTAINER)
    s.store(380, 500, 300, 130, "Phone storage", "[Container: files on the phone]",
            "Server address, preferences, staff PIN, measurements.")
    s.box(880, 140, 300, 210, "Localisation server", "[Container: Python 3.13, FastAPI, on a PC in the same Wi-Fi]",
          "Builds room maps, recognises a room from a clip, keeps the door; its own monitoring panel.", CONTAINER)
    s.store(880, 430, 300, 140, "Room maps", "[Container: files on the PC, data/maps]",
            "Per room: 3D map, plan, 3D model, the door.")
    s.box(380, 720, 300, 110, "ARCore", "[Software System: on the phone]", "Camera tracking, planes, depth.", EXTERNAL)
    s.box(880, 720, 300, 110, "Cloud localisation", "[Software Systems, external, optional]",
          "Provider code written, never run.", "#ffffff", fg="#475569", dashed=True)
    s.arrow([(250, 205), (380, 205)], "Looks, walks in", lx=315, ly=192, width=120)
    s.arrow([(250, 420), (380, 420)], "Scans the room", lx=312, ly=408, width=125)
    s.arrow([(680, 245), (880, 245)], "Uploads recordings, sends clips, saves the door", "HTTP/JSON on the local Wi-Fi",
            lx=780, ly=190, width=180)
    s.arrow([(530, 440), (530, 500)], "Remembers the server and settings", lx=542, ly=466, anchor="start", width=150)
    s.arrow([(1030, 350), (1030, 430)], "Builds and reads maps", "files", lx=1042, ly=384, anchor="start", width=140)
    s.arrow([(380, 432), (355, 432), (355, 775), (380, 775)], "Camera and tracking", "ViroReact", lx=346, ly=712,
            anchor="end", width=140)
    s.arrow([(680, 400), (780, 400), (780, 775), (880, 775)], "Finds the room (optional)", "HTTPS", lx=790, ly=600,
            anchor="start", width=80, dashed=True)
    s.legend(36, 866, [(PERSON, "Person", "person"), (CONTAINER, "Container", "rect"), (EXTERNAL, "Other system", "rect"),
                       ("", "Optional", "dashed")])
    return s.save("c4-containers")


# ---------------------------------------------------------------- C4 level 3: components of the app

def components() -> Path:
    s = Svg(1280, 900)
    s.text(36, 48, "Level 3 · Components of the mobile app", 22, "#0f172a", 700)
    s.text(36, 74, "The folders of app/src and how the door gets from the server into the camera view.", 15, "#475569")
    s.box(60, 100, 930, 80, "Localisation server", "[Software System: on a PC in the same Wi-Fi]", "", EXTERNAL)
    s.boundary(30, 220, 980, 640, "Mobile app", "[Container: React Native, ViroReact]")
    w, h = 210, 118
    xs = [60, 300, 540, 780]
    r1, r2, r3 = 270, 450, 630
    kw = dict(fg="#0b2545")
    s.box(xs[0], r1, w, h, "Server connection", "[src/server, modules/wifi-route]",
          "Finds the server on the Wi-Fi; heartbeat; saved address.", COMPONENT, **kw)
    s.box(xs[1], r1, w, h, "Room scan", "[src/room]", "Guided scan, recording, upload, build; saves the door.",
          COMPONENT, **kw)
    s.box(xs[2], r1, w, h, "Localisation provider", "[src/localization]",
          "Asks where the room is; rules for tracking loss and retries.", COMPONENT, **kw)
    s.box(xs[3], r1, w, h, "AR scene", "[src/ar]", "ViroReact on ARCore: camera, planes, the room plan.",
          COMPONENT, **kw)
    s.box(xs[0], r2, w, h, "Screens", "[src/ui]", "Visitor mode; staff: scan, rooms, place the door.",
          COMPONENT, **kw)
    s.box(xs[1], r2, w, h, "App state", "[src/state]", "One store for the scene and the screens; the door pose.",
          COMPONENT, **kw)
    s.box(xs[2], r2, w, h, "Door placer", "[src/door]", "Room in the session x door record = the door.",
          COMPONENT, **kw)
    s.box(xs[3], r2, w, h, "Portal", "[DoorPortal.tsx, src/environments]",
          "Door casing, the Sponza atrium; walking in and out.", COMPONENT, **kw)
    s.box(xs[0], r3, w, h, "Texts and spaces", "[src/i18n, src/spaces]", "English and Croatian; spaces behind the door.",
          COMPONENT, **kw)
    s.box(xs[1], r3, w, h, "Measurement mode", "[src/measure]", "The door against marked corners (Task 5).",
          COMPONENT, **kw)
    s.box(1050, r1, 200, h, "ARCore", "[Software System]", "Camera tracking.", EXTERNAL)
    # up to the server
    for x, label, tech in [(xs[0], "Finds it, heartbeat", "GET /health"), (xs[1], "Uploads, saves the door", "HTTP"),
                           (xs[2], "A clip + AR poses", "HTTP/JSON")]:
        s.arrow([(x + 40, r1), (x + 40, 180)], label, tech, lx=x + 50, ly=206, anchor="start", width=150, bg=True)
    yA = r1 + h / 2
    s.arrow([(xs[3] + w, yA), (1050, yA)], "", "")
    s.arrow([(xs[3], yA), (xs[2] + w, yA)])
    s.text(xs[2] + w + 15, yA - 8, "frames", 12.5, "#334155", 600, "middle")
    s.arrow([(xs[2] + w / 2, r1 + h), (xs[2] + w / 2, r2)], "the room in this session", lx=xs[2] + w / 2 + 10,
            ly=r1 + h + 30, anchor="start", width=110, bg=True)
    s.arrow([(xs[2], r2 + h / 2), (xs[1] + w, r2 + h / 2)])
    s.text(xs[2] - 15, r2 + h / 2 - 8, "pose", 12.5, "#334155", 600, "middle")
    s.arrow([(xs[0] + w, r2 + h / 2), (xs[1], r2 + h / 2)])
    s.arrow([(xs[3] + w / 2, r1 + h), (xs[3] + w / 2, r2)], "draws it", lx=xs[3] + w / 2 + 10, ly=r1 + h + 30,
            anchor="start", width=90, bg=True)
    s.arrow([(xs[1] + 160, r2 + h), (xs[1] + 160, r2 + h + 30), (xs[3] + 60, r2 + h + 30), (xs[3] + 60, r2 + h)],
            "the door pose", lx=xs[2] + w / 2, ly=r2 + h + 24, width=150, bg=True)
    s.arrow([(xs[0] + w / 2, r2 + h), (xs[0] + w / 2, r3)])
    s.arrow([(xs[1] + 60, r3), (xs[1] + 60, r2 + h)])
    s.text(xs[2] + 20, r3 + 40, "visitor:  AR scene > Localisation provider > server > Door placer > App state > Portal",
           13.5, "#334155", 600)
    s.text(xs[2] + 20, r3 + 64, "staff:  Screens > Room scan > server, then Screens > Door placer", 13.5, "#475569")
    s.legend(36, 888, [(COMPONENT, "Component (folder)", "rect"), (EXTERNAL, "Other system", "rect")])
    return s.save("c4-app-components")


def render(svg: Path) -> None:
    edge = shutil.which("msedge") or next((p for p in [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"] if Path(p).exists()), None)
    if not edge:
        print(f"{svg.name}: no Edge found, PNG not made")
        return
    vb = svg.read_text(encoding="utf-8").split('viewBox="')[1].split('"')[0].split()
    w, h = int(float(vb[2])), int(float(vb[3]))
    png = svg.with_suffix(".png")
    before = png.stat().st_mtime if png.exists() else 0
    with tempfile.TemporaryDirectory() as profile:  # own profile: never attach to an Edge that is already open
        try:
            subprocess.run([edge, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                            f"--user-data-dir={profile}", f"--window-size={w},{h}", f"--screenshot={png}",
                            svg.as_uri()], check=False, capture_output=True, timeout=90)
        except subprocess.TimeoutExpired:
            print(f"{png.name}: Edge did not finish in 90 s")
    ok = png.exists() and png.stat().st_mtime > before
    print(f"{png.name}: {'ok' if ok else 'failed'}")


if __name__ == "__main__":
    for make in (context, containers, components):
        render(make())
