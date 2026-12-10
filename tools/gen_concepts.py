#!/usr/bin/env python3
"""Generate the SVG concept drawings for the Prusa CORE One magnetic spool cover.

All geometry is derived from design/parameters.json so the drawings stay in step
with the CAD model. Run:  python3 tools/gen_concepts.py
Outputs go to docs/concepts/*.svg and a summary (mass, magnet pull) to stdout.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = json.loads((ROOT / "design" / "parameters.json").read_text())
OUT = ROOT / "docs" / "concepts"
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- derived geometry
IW, IH, ID = P["interior_width"], P["interior_height"], P["interior_depth"]
T, FW, FT = P["wall"], P["flange_width"], P["flange_thickness"]
LW, LT = P["lip_width"], P["lip_thickness"]
WT, WC = P["window_thickness"], P["window_clearance"]
xi, yi = IW / 2, IH / 2                 # interior half sizes
xo, yo = xi + T, yi + T                 # wall outer half sizes
xf, yf = xo + FW, yo + FW               # flange outer half sizes
ZL0, ZL1 = ID, ID + LT                  # lip z range
ZT = ZL1 + WT                           # total depth (window flush with rim)
WIN_W, WIN_H = IW - 2 * WC, IH - 2 * WC
AP_W, AP_H = IW - 2 * LW, IH - 2 * LW   # clear aperture
MD, MTk = P["magnet_diameter"], P["magnet_thickness"]
MPD = MD + P["magnet_pocket_clearance"]
SKIN = P["magnet_skin"]
GL, GH, GD, GY = P["grip_length"], P["grip_height"], P["grip_depth"], P["grip_centre_y"]
GZ = ID / 2                             # grip mouth centre (z)
GB = GD + 2                             # inward bump incl. 2 mm skin
BL, BD, BH, BW = P["basket_length"], P["basket_depth"], P["basket_height"], P["basket_wall"]
BZ0 = 20
SPD, SPW = P["spool"]["diameter"], P["spool"]["width"]
SPR = SPD / 2
SPY = P["spool_offset_above_cover_centre"]
SPZ0, SPZ1 = 8, 8 + SPW
FLC_X, FLC_Y = xo + FW / 2, yo + FW / 2  # magnet ring centre line

# magnet positions on the flange (avoid the split lines at x=0, y=0)
MAGNETS = [(x, s * FLC_Y) for s in (1, -1) for x in (-120, -60, 60, 120)] + \
          [(s * FLC_X, y) for s in (1, -1) for y in (-135, -60, 60, 135)]
assert len(MAGNETS) == P["magnet_count"]

# ---------------------------------------------------------------- palette / css
PETG, PETG_D, PETG_L = "#f26a21", "#c4500f", "#ff9a5c"
STEEL, STEEL_L = "#2d3036", "#4a4f57"
ACRYL = "#9fd3ea"
INK = "#1b1d21"
FIL = "#2b7bbf"
CSS = f"""
text{{font-family:'Inter','Helvetica Neue',Arial,sans-serif;fill:{INK};font-size:13px}}
.t{{font-size:20px;font-weight:700}} .st{{font-size:13px;fill:#555}} .sm{{font-size:11px}}
.lab{{font-size:12.5px}} .lab-w{{font-size:12.5px;fill:#fff}}
.o{{stroke:{INK};stroke-width:1.6}} .o2{{stroke:{INK};stroke-width:1}}
.hid{{fill:none;stroke:{INK};stroke-width:0.9;stroke-dasharray:5 3}}
.ph{{fill:none;stroke:#7a7f87;stroke-width:0.9;stroke-dasharray:10 3 2 3}}
.cl{{fill:none;stroke:#c2185b;stroke-width:0.8;stroke-dasharray:14 3 2 3}}
.dim{{stroke:#3b6ea5;stroke-width:0.8;fill:none}} .dimt{{fill:#3b6ea5;font-size:11.5px}}
.lead{{stroke:{INK};stroke-width:0.8;fill:none}}
.petg{{fill:{PETG};stroke:{INK};stroke-width:1}} .petgs{{fill:#fbd3bb;stroke:{INK};stroke-width:1}}
.hatch{{fill:url(#hatch);stroke:{INK};stroke-width:1}} .steelh{{fill:url(#shatch);stroke:{INK};stroke-width:1}}
.acr{{fill:{ACRYL};fill-opacity:.55;stroke:#3a8fb5;stroke-width:1}}
.mag{{fill:#aab3bd;stroke:{INK};stroke-width:.8}} .epx{{fill:#f4e7a1;stroke:#a08a2a;stroke-width:.6}}
.frame{{fill:none;stroke:{INK};stroke-width:1.2}}
"""
DEFS = f"""<defs>
<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<rect width="6" height="6" fill="#fbd3bb"/><line x1="0" y1="0" x2="0" y2="6" stroke="{PETG_D}" stroke-width="1.2"/></pattern>
<pattern id="shatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
<rect width="5" height="5" fill="#cfd3d8"/><line x1="0" y1="0" x2="0" y2="5" stroke="#555" stroke-width="1"/></pattern>
<marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
<path d="M0,1 L9,5 L0,9 z" fill="#3b6ea5"/></marker>
<marker id="ak" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
<path d="M0,1 L9,5 L0,9 z" fill="{INK}"/></marker>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#e6f6fd" stop-opacity=".75"/><stop offset=".45" stop-color="{ACRYL}" stop-opacity=".25"/>
<stop offset="1" stop-color="#5fb3d6" stop-opacity=".4"/></linearGradient>
<linearGradient id="steelg" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="{STEEL_L}"/><stop offset="1" stop-color="{STEEL}"/></linearGradient>
</defs>"""


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Sheet:
    def __init__(self, w, h, title, subtitle, code):
        self.w, self.h, self.parts = w, h, []
        self.title, self.subtitle, self.code = title, subtitle, code

    def add(self, s):
        self.parts.append(s)

    @staticmethod
    def _f(cls, extra):
        if cls in ("o", "o2") and "fill=" not in extra:
            extra += ' fill="none"'
        return extra

    @staticmethod
    def _c(cls, extra):
        # an explicit stroke attribute must not be overridden by the outline class
        return "x" if cls in ("o", "o2") and "stroke=" in extra else cls

    def text(self, x, y, s, cls="lab", anchor="start", extra=""):
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}" {extra}>{esc(s)}</text>')

    def line(self, x1, y1, x2, y2, cls="o2", extra=""):
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{cls}" {extra}/>')

    def rect(self, x, y, w, h, cls="o", extra=""):
        cls, extra = self._c(cls, extra), self._f(cls, extra)
        x, w = (x, w) if w >= 0 else (x + w, -w)
        y, h = (y, h) if h >= 0 else (y + h, -h)
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" class="{cls}" {extra}/>')

    def poly(self, pts, cls="o", extra=""):
        cls, extra = self._c(cls, extra), self._f(cls, extra)
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.add(f'<polygon points="{d}" class="{cls}" {extra}/>')

    def path(self, d, cls="o", extra=""):
        cls, extra = self._c(cls, extra), self._f(cls, extra)
        self.add(f'<path d="{d}" class="{cls}" {extra}/>')

    def circle(self, x, y, r, cls="o", extra=""):
        cls, extra = self._c(cls, extra), self._f(cls, extra)
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" class="{cls}" {extra}/>')

    def leader(self, x1, y1, x2, y2, s, anchor="start", cls="lab"):
        self.add(f'<polyline points="{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" class="lead"/>')
        self.circle(x1, y1, 2, extra=f'fill="{INK}" stroke="none"')
        dx = 4 if anchor == "start" else -4
        for i, ln in enumerate(s.split("\n")):
            self.text(x2 + dx, y2 + 4 + i * 17, ln, cls, anchor)

    def dim_h(self, x1, x2, y, s, ext_from=None):
        if ext_from is not None:
            for x in (x1, x2):
                self.line(x, ext_from, x, y + (3 if y > ext_from else -3), "dim")
        self.line(x1, y, x2, y, "dim", 'marker-start="url(#ar)" marker-end="url(#ar)"')
        self.text((x1 + x2) / 2, y - 4, s, "dimt", "middle", 'style="paint-order:stroke;stroke:#fff;stroke-width:3px"')

    def dim_v(self, y1, y2, x, s, ext_from=None):
        if ext_from is not None:
            for y in (y1, y2):
                self.line(ext_from, y, x + (3 if x > ext_from else -3), y, "dim")
        self.line(x, y1, x, y2, "dim", 'marker-start="url(#ar)" marker-end="url(#ar)"')
        cx, cy = x - 5, (y1 + y2) / 2
        self.text(cx, cy, s, "dimt", "middle",
                  f'transform="rotate(-90 {cx:.1f} {cy:.1f})" style="paint-order:stroke;stroke:#fff;stroke-width:3px"')

    def render(self, name):
        tb_w = 360
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" font-family="Inter, Arial, sans-serif">'
                f'<style>{CSS}</style>{DEFS}<rect width="100%" height="100%" fill="#fff"/>'
                f'<rect x="10" y="10" width="{self.w-20}" height="{self.h-20}" class="frame"/>')
        tb = (f'<g><rect x="{self.w-10-tb_w}" y="{self.h-70}" width="{tb_w}" height="60" class="frame" fill="#fff"/>'
              f'<line x1="{self.w-10-tb_w}" y1="{self.h-40}" x2="{self.w-10}" y2="{self.h-40}" class="o2"/>'
              f'<text x="{self.w-tb_w}" y="{self.h-49}" style="font-weight:700;font-size:13px">{esc(self.code)}  ·  CORE One spool cover</text>'
              f'<text x="{self.w-tb_w}" y="{self.h-20}" class="sm">Concept only · dims mm · values from design/parameters.json</text></g>')
        title = (f'<text x="28" y="44" class="t">{esc(self.title)}</text>'
                 f'<text x="28" y="64" class="st">{esc(self.subtitle)}</text>')
        svg = head + title + "".join(self.parts) + tb + "</svg>\n"
        (OUT / name).write_text(svg)
        return name


# ---------------------------------------------------------------- 3D projection for the pictorial
YAW, PITCH = math.radians(34), math.radians(24)
V = (math.sin(YAW) * math.cos(PITCH), math.sin(PITCH), math.cos(YAW) * math.cos(PITCH))
R = (math.cos(YAW), 0, -math.sin(YAW))
U = (-math.sin(YAW) * math.sin(PITCH), math.cos(PITCH), -math.cos(YAW) * math.sin(PITCH))


def make_proj(ox, oy, s):
    def pr(x, y, z):
        return (ox + s * (x * R[0] + y * R[1] + z * R[2]), oy - s * (x * U[0] + y * U[1] + z * U[2]))
    return pr


def rect3(pr, plane, c, a0, a1, b0, b1):
    """Rectangle in an axis plane. plane 'z': x in a, y in b at z=c; 'x': y in a, z in b; 'y': x in a, z in b."""
    if plane == "z":
        pts = [(a0, b0, c), (a1, b0, c), (a1, b1, c), (a0, b1, c)]
    elif plane == "x":
        pts = [(c, a0, b0), (c, a1, b0), (c, a1, b1), (c, a0, b1)]
    else:
        pts = [(a0, c, b0), (a1, c, b0), (a1, c, b1), (a0, c, b1)]
    return [pr(*p) for p in pts]


def circ3(pr, cx, cy, z, r, n=72):
    return [pr(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def hull(pts):
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def ring_path(outer, inner):
    f = lambda pts: "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
    return f(outer) + " " + f(inner)


# ================================================================ 01 pictorial
def sheet_iso():
    sh = Sheet(1400, 1000, "Concept 01 — Magnetic spool cover, pictorial",
               "PETG frame + epoxied 3 mm cast acrylic window; magnets in the rear flange; desiccant basket on the floor; finger pulls both sides",
               "PCO-FC-01")
    pr = make_proj(700, 500, 1.5)
    # printer side panel backdrop
    sh.poly(rect3(pr, "z", -0.5, -215, 200, -200, 230), extra='fill="url(#steelg)" stroke="#111" stroke-width="1"')
    p = pr(-215, 230, 0)
    sh.text(p[0] - 6, p[1] - 10, "Printer side panel (powder-coated steel)", "lab")
    # flange ring (front face z=FT)
    sh.path(ring_path(rect3(pr, "z", FT, -xf, xf, -yf, yf), rect3(pr, "z", FT, -xi, xi, -yi, yi)),
            extra=f'fill="{PETG}" fill-rule="evenodd" stroke="{INK}" stroke-width="1"')
    sh.poly(rect3(pr, "x", xf, -yf, yf, 0, FT), extra=f'fill="{PETG_D}" stroke="{INK}" stroke-width="1"')
    sh.poly(rect3(pr, "y", yf, -xf, xf, 0, FT), extra=f'fill="{PETG_L}" stroke="{INK}" stroke-width="1"')
    for (mx, my) in MAGNETS:
        sh.poly(circ3(pr, mx, my, FT, MPD / 2, 24), extra='fill="#f4e7a1" stroke="#7d6a1a" stroke-width=".8"')
    # interior faces visible through the window: left wall inner (+x normal), floor (+y normal)
    sh.poly(rect3(pr, "x", -xi, -yi, yi, 0, ID), extra='fill="#d9581a" stroke="none"')
    sh.poly(rect3(pr, "y", -yi, -xi, xi, 0, ID), extra='fill="#e8752f" stroke="none"')
    # left grip bump (inside)
    gz0, gz1 = GZ - GH / 2, GZ + GH / 2
    bx = -xi + GB
    sh.poly([pr(-xi, GY - GL / 2, gz0), pr(bx, GY - GL / 2, gz0 + GD), pr(bx, GY + GL / 2, gz0 + GD), pr(-xi, GY + GL / 2, gz0)],
            extra=f'fill="{PETG_D}" stroke="{INK}" stroke-width=".6"')
    sh.poly([pr(bx, GY - GL / 2, gz0 + GD), pr(bx, GY - GL / 2, gz1 + GD + 2), pr(bx, GY + GL / 2, gz1 + GD + 2), pr(bx, GY + GL / 2, gz0 + GD)],
            extra=f'fill="#ff8c4a" stroke="{INK}" stroke-width=".6"')
    sh.poly([pr(-xi, GY + GL / 2, gz0), pr(bx, GY + GL / 2, gz0 + GD), pr(bx, GY + GL / 2, gz1 + GD + 2), pr(-xi, GY + GL / 2, gz1 + 2)],
            extra=f'fill="{PETG_L}" stroke="{INK}" stroke-width=".6"')
    # rails
    for rx in (-P["basket_rail_x"], P["basket_rail_x"]):
        sh.poly(rect3(pr, "y", -yi + 4, rx - 5, rx + 5, 6, ID - 4), extra=f'fill="{PETG_L}" stroke="{INK}" stroke-width=".5"')
    # basket
    b_y0, b_y1 = -yi + 5, -yi + 5 + BH
    bz1 = BZ0 + BD
    sh.poly(rect3(pr, "y", b_y1, -BL / 2, BL / 2, BZ0, bz1), extra='fill="#5b5e66" stroke="#222" stroke-width=".8"')
    import random
    rnd = random.Random(7)
    for i in range(9):
        cx = -BL / 2 + 18 + i * 18 + rnd.uniform(-3, 3)
        cz = BZ0 + 14 + (i % 2) * 22 + rnd.uniform(-3, 3)
        sh.poly(rect3(pr, "y", b_y1 - 2, cx - 8, cx + 8, cz - 11, cz + 11), extra='fill="#f7f4ec" stroke="#888" stroke-width=".6"')
        q = pr(cx, b_y1 - 2, cz)
        sh.circle(q[0], q[1], 2.4, extra='fill="#f39a1e" stroke="none"')
    sh.poly(rect3(pr, "x", BL / 2, b_y0, b_y1, BZ0, bz1), extra=f'fill="#7c8088" stroke="{INK}" stroke-width=".8"')
    sh.poly(rect3(pr, "z", bz1, -BL / 2, BL / 2, b_y0, b_y1), extra=f'fill="#9da2aa" stroke="{INK}" stroke-width=".8"')
    for i in range(11):
        sx = -BL / 2 + 12 + i * 15.6
        sh.poly(rect3(pr, "z", bz1, sx - 2.5, sx + 2.5, b_y0 + 6, b_y1 - 6), extra='fill="#3a3d43" stroke="none"')
    # spool (axis along z)
    back, front = circ3(pr, 0, SPY, SPZ0, SPR), circ3(pr, 0, SPY, SPZ1, SPR)
    sh.poly(back, extra='fill="#1e2024" stroke="#000" stroke-width=".8"')
    drum = hull(circ3(pr, 0, SPY, SPZ0 + 2, SPR - 12) + circ3(pr, 0, SPY, SPZ1 - 2, SPR - 12))
    sh.poly(drum, extra=f'fill="{FIL}" stroke="#123" stroke-width=".8"')
    for k in range(1, 6):
        sh.poly(circ3(pr, 0, SPY, SPZ1 - 2, SPR - 12 - k * 9), extra='fill="none" stroke="#5aa0d8" stroke-width=".5"')
    sh.poly(front, extra='fill="#23262b" fill-opacity=".78" stroke="#000" stroke-width="1"')
    for a in range(0, 360, 60):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        win = [pr(r_ * math.cos(math.radians(a + t)), SPY + r_ * math.sin(math.radians(a + t)), SPZ1)
               for r_, t in ((40, -18), (86, -12), (86, 12), (40, 18))]
        sh.poly(win, extra=f'fill="{FIL}" fill-opacity=".85" stroke="none"')
    sh.poly(circ3(pr, 0, SPY, SPZ1, 27), extra='fill="#6c727b" stroke="#111" stroke-width=".8"')
    # lip ring + inner edge strips
    sh.path(ring_path(rect3(pr, "z", ZL1, -xi, xi, -yi, yi), rect3(pr, "z", ZL1, -AP_W / 2, AP_W / 2, -AP_H / 2, AP_H / 2)),
            extra=f'fill="{PETG}" fill-rule="evenodd" stroke="{INK}" stroke-width=".8"')
    sh.poly(rect3(pr, "x", -AP_W / 2, -AP_H / 2, AP_H / 2, ZL0, ZL1), extra=f'fill="{PETG_D}" stroke="none"')
    sh.poly(rect3(pr, "y", -AP_H / 2, -AP_W / 2, AP_W / 2, ZL0, ZL1), extra=f'fill="{PETG_L}" stroke="none"')
    # window
    win = rect3(pr, "z", ZT, -WIN_W / 2, WIN_W / 2, -WIN_H / 2, WIN_H / 2)
    sh.poly(win, extra='fill="url(#glass)" stroke="#2f7fa3" stroke-width="1.2"')
    a1, a2 = pr(-WIN_W / 2 + 30, WIN_H / 2 - 10, ZT), pr(-WIN_W / 2 + 110, WIN_H / 2 - 10, ZT)
    b1, b2 = pr(-WIN_W / 2 + 10, WIN_H / 2 - 120, ZT), pr(-WIN_W / 2 + 10, WIN_H / 2 - 40, ZT)
    sh.poly([a1, a2, b1, b2][:2] + [b1], extra='fill="#fff" fill-opacity=".28" stroke="none"')
    # outer walls
    sh.poly(rect3(pr, "y", yo, -xo, xo, FT, ZT), extra=f'fill="{PETG_L}" stroke="{INK}" stroke-width="1"')
    sh.poly(rect3(pr, "x", xo, -yo, yo, FT, ZT), extra=f'fill="{PETG_D}" stroke="{INK}" stroke-width="1"')
    sh.path(ring_path(rect3(pr, "z", ZT, -xo, xo, -yo, yo), rect3(pr, "z", ZT, -xi, xi, -yi, yi)),
            extra=f'fill="{PETG}" fill-rule="evenodd" stroke="{INK}" stroke-width="1"')
    # right grip pocket (slanted 45 deg toward the window)
    gp = [pr(xo, GY - GL / 2, gz0), pr(xo, GY + GL / 2, gz0), pr(xo, GY + GL / 2, gz1), pr(xo, GY - GL / 2, gz1)]
    sh.poly(gp, extra='fill="#3b1a08" stroke="#000" stroke-width="1"')
    sh.poly([pr(xo, GY - GL / 2 + 3, gz1), pr(xo, GY + GL / 2 - 3, gz1), pr(xo - 1, GY + GL / 2 - 3, gz1 - 7), pr(xo - 1, GY - GL / 2 + 3, gz1 - 7)],
            extra='fill="#7a3510" stroke="none"')
    # seams
    for a, b in ((pr(0, yo, FT), pr(0, yo, ZT)), (pr(xo, 0, FT), pr(xo, 0, ZT)), (pr(xf, 0, 0), pr(xf, 0, FT)), (pr(0, yf, 0), pr(0, yf, FT))):
        sh.line(*a, *b, extra='stroke="#5a2306" stroke-width="1.1" stroke-dasharray="4 2"')

    # labels
    L = sh.leader
    q = pr(-60, 90, ZT); L(*q, 330, 140, "3 mm cast acrylic window,\nepoxied onto a 10 mm printed lip", "end")
    q = pr(-xo + 40, yo, 60); L(*q, 330, 225, "PETG walls 3 mm,\nprinted as 4 corner parts", "end")
    q = pr(0, SPY + 60, SPZ1); L(*q, 330, 470, f"1 kg spool on the stock holder\n(Ø{SPD} × {SPW} envelope)", "end")
    q = pr(xo, GY, GZ); L(*q, 1040, 300, "Finger pull, both sides:\nclosed pocket, 45° undercut hook")
    q = pr(xf, 120, FT / 2); L(*q, 1040, 380, f"Rear flange {FW} mm wide,\n{len(MAGNETS)} × Ø{MD}×{MTk} N52 magnets")
    q = pr(*MAGNETS[3], FT); L(*q, 1040, 450, "Pockets open to the front, 0.6 mm skin\non the steel side, capped with epoxy")
    q = pr(xo, 0, ZT - 20); L(*q, 1040, 560, "Split seam: glued printed key\n+ splice plate")
    q = pr(BL / 2 - 20, -yi + 5 + BH / 2, BZ0 + BD); L(*q, 1040, 720, "Desiccant basket on dovetail rails;\nindicating gel visible through window")
    # pull arrow from the bottom-left front corner, straight out (+z)
    a, b = pr(-xo + 10, -yo - 10, ZT + 10), pr(-xo + 10, -yo - 10, ZT + 150)
    sh.line(*a, *b, extra=f'stroke="{INK}" stroke-width="2.4" marker-end="url(#ak)"')
    sh.text(b[0] - 8, b[1] + 22, "Pull the whole cover off", "lab", "middle", 'style="font-weight:600"')
    sh.text(b[0] - 8, b[1] + 39, "to load filament", "lab", "middle")
    # spec strip
    y0 = 870
    specs = [("Outside", f"{2*xf:.0f} × {2*yf:.0f} × {ZT:.0f} mm"), ("Inside", f"{IW} × {IH} × {ID} mm"),
             ("Window", f"{WIN_W:.0f} × {WIN_H:.0f} × {WT} mm"), ("Magnets", f"{len(MAGNETS)} × Ø{MD}×{MTk} N52"),
             ("Fasteners", "none")]
    for i, (k, v) in enumerate(specs):
        x = 40 + i * 200
        sh.text(x, y0, k, "st"); sh.text(x, y0 + 22, v, "lab", extra='style="font-weight:600;font-size:15px"')
    return sh.render("01-concept-pictorial.svg")


# ================================================================ 02 orthographic
def sheet_ortho():
    sh = Sheet(1400, 1000, "Concept 02 — Orthographic views & sections",
               "Front (window side), right side, top, and sections A-A / B-B. Phantom lines show the spool envelope.",
               "PCO-FC-02")
    s = 1.15
    # ---- front view (x right, y up) centred at (cx, cy)
    cx, cy = 300, 420
    X = lambda x: cx + s * x
    Y = lambda y: cy - s * y
    sh.rect(X(-xf), Y(yf), s * 2 * xf, s * 2 * yf, "petgs")
    sh.rect(X(-xo), Y(yo), s * 2 * xo, s * 2 * yo, "o")
    sh.rect(X(-xi), Y(yi), s * IW, s * IH, "o2", f'fill="{PETG}"')
    sh.rect(X(-AP_W / 2), Y(AP_H / 2), s * AP_W, s * AP_H, "o2", 'fill="#e9f6fb"')
    sh.rect(X(-WIN_W / 2), Y(WIN_H / 2), s * WIN_W, s * WIN_H, "acr")
    sh.circle(X(0), Y(SPY), s * SPR, "ph"); sh.circle(X(0), Y(SPY), s * 27, "ph")
    sh.rect(X(-BL / 2), Y(-yi + 5 + BH), s * BL, s * BH, "o2", 'fill="#c9ccd1"')
    for i in range(11):
        sx = -BL / 2 + 12 + i * 15.6
        sh.rect(X(sx - 2.5), Y(-yi + 5 + BH - 6), s * 5, s * (BH - 12), "o2", 'fill="#5a5e66" stroke="none"')
    for sgn in (1, -1):
        sh.rect(X(sgn * xi - (GB if sgn > 0 else 0)), Y(GY + GL / 2), s * GB, s * GL, "hid")
    for (mx, my) in MAGNETS:
        sh.circle(X(mx), Y(my), s * MPD / 2, "mag")
    sh.line(X(0), Y(yf + 12), X(0), Y(-yf - 12), "cl"); sh.line(X(-xf - 12), Y(0), X(xf + 12), Y(0), "cl")
    sh.line(X(60), Y(yf) - 50, X(60), Y(yf) - 36, "o", 'stroke-width="2"'); sh.text(X(60) + 4, Y(yf) - 40, "B", "lab")
    sh.line(X(60), Y(-yf - 6), X(60), Y(-yf - 20), "o", 'stroke-width="2"'); sh.text(X(60) + 4, Y(-yf - 14) + 8, "B", "lab")
    sh.line(X(-xf - 20), Y(GY), X(-xf - 6), Y(GY), "o", 'stroke-width="2"'); sh.text(X(-xf - 22), Y(GY) - 5, "A", "lab", "end")
    sh.line(X(xf + 6), Y(GY), X(xf + 20), Y(GY), "o", 'stroke-width="2"'); sh.text(X(xf + 22), Y(GY) - 5, "A", "lab")
    sh.dim_h(X(-xf), X(xf), Y(yf) - 30, f"{2*xf:.0f}", Y(yf))
    sh.dim_h(X(-xo), X(xo), Y(yf) - 14, f"{2*xo:.0f}", Y(yo))
    sh.dim_h(X(-AP_W / 2), X(AP_W / 2), Y(AP_H / 2) + 14, f"aperture {AP_W:.0f}")
    sh.dim_v(Y(yf), Y(-yf), X(-xf) - 36, f"{2*yf:.0f}", X(-xf))
    sh.dim_v(Y(yo), Y(-yo), X(-xf) - 18, f"{2*yo:.0f}", X(-xo))
    sh.dim_v(Y(AP_H / 2), Y(-AP_H / 2), X(AP_W / 2) - 10, f"{AP_H:.0f}")
    sh.text(cx, Y(-yf) + 52, "FRONT (window side)", "lab", "middle", 'style="font-weight:700"')
    sh.text(cx, Y(-yf) + 68, "split lines (dash-dot) at x=0, y=0 · magnets avoid the seams", "sm", "middle")

    # ---- right side view (z right, y up)
    rx0 = 640
    Z = lambda z: rx0 + s * z
    sh.rect(Z(0), Y(yf), s * FT, s * 2 * yf, "petgs")
    sh.rect(Z(FT), Y(yo), s * (ZT - FT), s * 2 * yo, "o", f'fill="{PETG}"')
    sh.rect(Z(ZL1), Y(yo), s * WT, s * 2 * yo, "o2")
    gz0 = GZ - GH / 2
    sh.rect(Z(gz0), Y(GY + GL / 2), s * GH, s * GL, "o", 'fill="#3b1a08"')
    sh.line(Z(0), Y(0), Z(ZT), Y(0), "cl")
    sh.dim_h(Z(0), Z(ZT), Y(yf) - 14, f"{ZT:.0f}", Y(yo))
    sh.dim_h(Z(gz0), Z(gz0 + GH), Y(GY + GL / 2) - 8, f"{GH}")
    sh.dim_v(Y(GY + GL / 2), Y(GY - GL / 2), Z(ZT) + 30, f"grip {GL}", Z(ZT))
    sh.text(Z(ZT / 2), Y(-yf) + 52, "RIGHT SIDE", "lab", "middle", 'style="font-weight:700"')

    # ---- section A-A (horizontal, at y = GY), x right, z up
    ax0, az0 = 1200, 250
    AX = lambda x: ax0 + 0.92 * x
    AZ = lambda z: az0 - 0.92 * z
    k = 0.92
    for sgn in (1, -1):
        # flange + wall
        pts = [(sgn * xf, 0), (sgn * xf, FT), (sgn * xo, FT), (sgn * xo, ZT), (sgn * xi, ZT), (sgn * xi, ZL1),
               (sgn * (AP_W / 2), ZL1), (sgn * (AP_W / 2), ZL0), (sgn * xi, ZL0 - LW), (sgn * xi, 0)]
        sh.poly([(AX(x), AZ(z)) for x, z in pts], "hatch")
        # grip pocket cut (parallelogram)
        g = [(sgn * xo, gz0), (sgn * (xo - GD), gz0 + GD), (sgn * (xo - GD), gz0 + GD + GH), (sgn * xo, gz0 + GH)]
        bump = [(sgn * xi, gz0 - 2), (sgn * (xi - GB), gz0 + GD - 2 + 2), (sgn * (xi - GB), gz0 + GD + GH + 2), (sgn * xi, gz0 + GH + 4)]
        sh.poly([(AX(x), AZ(z)) for x, z in bump], "hatch")
        sh.poly([(AX(x), AZ(z)) for x, z in g], extra='fill="#fff" stroke="#1b1d21" stroke-width="1"')
        mx = sgn * FLC_X
        sh.rect(AX(mx - MPD / 2), AZ(FT), k * MPD, k * (FT - SKIN), "o2", 'fill="#f4e7a1"')
        sh.rect(AX(mx - MD / 2), AZ(SKIN + MTk), k * MD, k * MTk, "mag")
    sh.rect(AX(-WIN_W / 2), AZ(ZT), k * WIN_W, k * WT, "acr")
    hw = math.sqrt(max(SPR ** 2 - (GY - SPY) ** 2, 0))
    sh.rect(AX(-hw), AZ(SPZ1), k * 2 * hw, k * SPW, "ph")
    sh.rect(AX(-xf - 6), AZ(0), k * (2 * xf + 12), 6, "steelh")
    sh.text(ax0, AZ(0) + 26, "SECTION A-A (through finger pulls & side magnets)", "lab", "middle", 'style="font-weight:700"')
    sh.dim_h(AX(-xi + GB), AX(-hw), AZ(SPZ1) - 6, f"{(xi - GB) - hw:.0f} clr")
    sh.text(AX(0), AZ(SPZ0 + SPW / 2) + 4, "spool envelope", "sm", "middle")

    # ---- section B-B (vertical at x = 60), z right, y up
    bx0, by0 = 830, 420
    BZ = lambda z: bx0 + s * z
    BY = lambda y: by0 - s * y
    for sgn in (1, -1):
        pts = [(0, sgn * yf), (FT, sgn * yf), (FT, sgn * yo), (ZT, sgn * yo), (ZT, sgn * yi), (ZL1, sgn * yi),
               (ZL1, sgn * AP_H / 2), (ZL0, sgn * AP_H / 2), (ZL0 - LW, sgn * yi), (0, sgn * yi)]
        sh.poly([(BZ(z), BY(y)) for z, y in pts], "hatch")
        sh.rect(BZ(SKIN), BY(sgn * FLC_Y + MD / 2), s * MTk, s * MD, "mag")
    sh.rect(BZ(ZL1), BY(WIN_H / 2), s * WT, s * WIN_H, "acr")
    sh.rect(BZ(6), BY(-yi + 4), s * (ID - 10), s * 4, "petg")
    sh.rect(BZ(BZ0), BY(-yi + 5 + BH), s * BD, s * BH, "o", 'fill="#c9ccd1"')
    sh.rect(BZ(BZ0 + BW), BY(-yi + 5 + BH), s * (BD - 2 * BW), s * (BH - 5), "o2", 'fill="#f7f4ec"')
    sh.rect(BZ(SPZ0), BY(SPY + SPR), s * SPW, s * SPD, "ph")
    sh.rect(BZ(-6), BY(yf + 6), 6, s * (2 * yf) + 12, "steelh")
    sh.text(BZ(ZT / 2), BY(-yf) + 52, "SECTION B-B", "lab", "middle", 'style="font-weight:700"')
    sh.dim_v(BY(-yi + 5 + BH), BY(SPY - SPR), BZ(ZT) + 22, f"{(SPY - SPR) - (-yi + 5 + BH):.0f} clr")
    sh.dim_h(BZ(SPZ1), BZ(ZL0 - LW), BY(SPY) , f"{ZL0 - LW - SPZ1:.0f}")

    # ---- top view (x right, z down from flange)
    tx0, tz0 = 1200, 330
    TX = lambda x: tx0 + 0.92 * x
    TZ = lambda z: tz0 + 0.92 * z
    sh.rect(TX(-xf), TZ(0), k * 2 * xf, k * FT, "petgs")
    sh.rect(TX(-xo), TZ(FT), k * 2 * xo, k * (ZT - FT), "o", f'fill="{PETG_L}"')
    sh.line(TX(0), TZ(-8), TX(0), TZ(ZT + 8), "cl")
    sh.rect(TX(-xf - 6), TZ(-6), k * (2 * xf + 12), 6, "steelh")
    sh.text(tx0, TZ(ZT) + 26, "TOP (printer side up)", "lab", "middle", 'style="font-weight:700"')
    sh.dim_v(TZ(0), TZ(FT), TX(-xf) - 10, f"{FT}")
    # notes
    notes = [f"Wall {T} mm · flange {FW} × {FT} mm · lip {LW} × {LT} mm with 45° under-chamfer (prints unsupported)",
             f"Window {WIN_W:.0f} × {WIN_H:.0f} × {WT} mm sits flush in the rim, {WC} mm epoxy gap all round",
             f"Interior {IW} × {IH} × {ID} mm; spool clearance driven by spool_protrusion_from_side_face (VERIFY)",
             f"{len(MAGNETS)} magnet pockets Ø{MPD:.1f} × {FT - SKIN:.1f} deep from the front face, {SKIN} mm skin to steel"]
    for i, n in enumerate(notes):
        sh.text(830, 720 + i * 20, "• " + n, "sm")
    return sh.render("02-orthographic.svg")


# ================================================================ 03 details
def sheet_details():
    sh = Sheet(1400, 1000, "Concept 03 — Construction details",
               "Enlarged sections. Nothing is screwed: magnets and acrylic are bonded with clear two-part epoxy.",
               "PCO-FC-03")

    def box(x, y, w, h, title):
        sh.rect(x, y, w, h, "o2", 'fill="#fff" stroke="#bbb"')
        sh.text(x + 12, y + 22, title, "lab", extra='style="font-weight:700"')

    # Detail A — magnet pocket (scale 7)
    s = 7.0
    ox, oy = 90, 360
    box(40, 90, 420, 360, "A  Flange magnet pocket  (7:1)")
    N = lambda n: ox + s * n
    Zz = lambda z: oy - s * z
    sh.rect(N(-3), Zz(0), s * 30, s * 1.5, "steelh")
    sh.text(N(26), Zz(-1.5) + 18, "steel side panel", "sm", "end")
    prof = [(0, 0), (0, 32), (T, 32), (T, FT + 2), (T + 2, FT), (T + FW, FT), (T + FW, 0)]
    sh.poly([(N(a), Zz(b)) for a, b in prof], "hatch")
    pc = T + FW / 2
    sh.rect(N(pc - MPD / 2), Zz(FT), s * MPD, s * (FT - SKIN), "epx")
    sh.rect(N(pc - MD / 2), Zz(SKIN + MTk), s * MD, s * MTk, "mag")
    sh.leader(N(pc + 3), Zz(SKIN + 1.5), N(27), Zz(16), f"Ø{MD}×{MTk} N52 magnet")
    sh.leader(N(pc - 2), Zz(FT - 0.5), N(27), Zz(12), "epoxy cap, flush")
    sh.leader(N(pc), Zz(SKIN / 2), N(27), Zz(8), f"{SKIN} mm PETG skin to steel")
    sh.leader(N(1.5), Zz(24), N(8), Zz(24), f"wall {T}")
    sh.dim_h(N(T), N(T + FW), Zz(FT) - 30, f"{FW}")
    sh.dim_v(Zz(FT), Zz(0), N(T + FW) + 22, f"{FT}")
    sh.text(56, 430, "Print with contact face on the bed: pockets are plain blind holes, no pause.", "sm")

    # Detail B — window lip (scale 7)
    ox, oy = 600, 380
    box(500, 90, 420, 360, "B  Window lip & bond  (7:1)")
    N = lambda n: ox + s * n
    Zz = lambda z: oy - s * (z - (ZT - 30))
    prof = [(0, ZT - 30), (0, ZT), (T, ZT), (T, ZL1), (T + LW, ZL1), (T + LW, ZL0), (T, ZL0 - LW), (T, ZT - 30)]
    sh.poly([(N(a), Zz(b)) for a, b in prof], "hatch")
    sh.rect(N(T + WC), Zz(ZT), s * 30, s * WT, "acr")
    sh.rect(N(T), Zz(ZL1 + 0.25), s * LW, s * 0.25 + 1, "epx")
    sh.poly([(N(T), Zz(ZT)), (N(T + WC), Zz(ZT)), (N(T + WC), Zz(ZL1)), (N(T), Zz(ZL1))], "epx")
    sh.leader(N(T + 22), Zz(ZT - 1.5), N(28), Zz(ZT + 6), f"{WT} mm cast acrylic,\nflush with rim")
    sh.leader(N(T + 6), Zz(ZL1 + .1), N(28), Zz(ZL1 - 5), "epoxy bond line,\nscuffed acrylic")
    sh.leader(N(T + .25), Zz(ZT - 1), N(-1), Zz(ZT + 6), f"{WC} gap, filled", "end")
    sh.leader(N(T + 5), Zz(ZL0 - 5), N(28), Zz(ZL0 - 14), "45° chamfer:\nno support needed")
    sh.dim_h(N(T), N(T + LW), Zz(ZL0 - LW) + 22, f"lip {LW}")
    sh.text(516, 430, "Mask the aperture before gluing; clamp with tape/weights, 24 h cure.", "sm")

    # Detail C — grip pocket (scale 3.2)
    s3 = 3.2
    ox, oy = 1130, 380
    box(960, 90, 400, 360, "C  Finger pull section  (3.2:1)")
    N = lambda n: ox + s3 * n
    Zz = lambda z: oy - s3 * (z - 20)
    gz0 = GZ - GH / 2
    wall = [(0, 20), (0, gz0), (GD, gz0 + GD), (GD, gz0 + GD + GH), (0, gz0 + GH), (0, 95), (T, 95),
            (T, gz0 + GH + 2), (GB, gz0 + GD + GH + 2), (GB, gz0 + GD - 2), (T, gz0 - 2 + 2), (T, 20)]
    wall = [(0, 20), (0, gz0), (GD, gz0 + GD), (GD, gz0 + GD + GH), (0, gz0 + GH), (0, 95), (T, 95),
            (T, gz0 + GH + 2), (GB, gz0 + GH + GD + 2), (GB, gz0 + GD - 2), (T, gz0 - 2), (T, 20)]
    sh.poly([(N(a), Zz(b)) for a, b in wall], "hatch")
    sh.text(N(-4), Zz(20) + 4, "outside", "sm", "end"); sh.text(N(GB + 4), Zz(30), "inside", "sm")
    sh.path(f"M{N(-38):.1f},{Zz(gz0 + 6):.1f} q {s3*30:.1f},{-s3*2:.1f} {s3*44:.1f},{-s3*14:.1f}", "o",
            'stroke="#555" stroke-width="7" stroke-linecap="round" fill="none" opacity=".35"')
    sh.line(N(-30), Zz(gz0 + GH / 2), N(-30), Zz(gz0 + GH / 2 + 30), extra=f'stroke="{INK}" stroke-width="2" marker-end="url(#ak)"')
    sh.text(N(-33), Zz(gz0 + GH / 2 + 30) - 6, "pull", "lab", "end")
    sh.leader(N(GD - 3), Zz(gz0 + GD + GH - 2), N(GB + 8), Zz(gz0 + GD + GH + 16), "45° undercut hook")
    sh.leader(N(GB), Zz(gz0 + GD + 10), N(GB + 8), Zz(gz0 + 20), "closed back:\ncover stays sealed")
    sh.dim_v(Zz(gz0 + GH), Zz(gz0), N(-12), f"{GH}")
    sh.dim_h(N(0), N(GD), Zz(gz0) + 18, f"{GD}")
    sh.text(976, 430, "Print vertical (z up): every down-facing surface is ≥45°.", "sm")

    # Detail D — basket & rails (scale 2.1)
    s4 = 2.1
    ox, oy = 360, 720
    box(40, 480, 640, 360, "D  Desiccant basket on dovetail rails  (2.1:1, section at mid-depth)")
    X = lambda x: ox + s4 * x
    Yy = lambda y: oy - s4 * y
    sh.rect(X(-130), Yy(0), s4 * 260, s4 * T, "hatch")
    base = 6
    sh.rect(X(-BL / 2), Yy(1 + BH), s4 * BL, s4 * BH, "o", 'fill="#c9ccd1"')
    sh.rect(X(-BL / 2 + BW), Yy(1 + BH), s4 * (BL - 2 * BW), s4 * (BH - base), "o2", 'fill="#fff"')
    for rx in (-P["basket_rail_x"], P["basket_rail_x"]):
        slot = [(rx - 3.4, 0.6), (rx + 3.4, 0.6), (rx + 5.4, 5), (rx - 5.4, 5)]
        sh.poly([(X(a), Yy(b)) for a, b in slot], extra='fill="#fff" stroke="#1b1d21" stroke-width=".8"')
        tail = [(rx - 3, 0), (rx + 3, 0), (rx + 5, 4.4), (rx - 5, 4.4)]
        sh.poly([(X(a), Yy(b)) for a, b in tail], "petg")
    for i in range(8):
        cx = -BL / 2 + 16 + i * 21
        y0 = 1 + base + (i % 2) * 6
        sh.rect(X(cx - 8), Yy(y0 + 12), s4 * 16, s4 * 12, "o2", 'fill="#f7f4ec" rx="4"')
        sh.circle(X(cx), Yy(y0 + 6), 3, extra='fill="#f39a1e" stroke="none"')
    sh.dim_h(X(-BL / 2), X(BL / 2), Yy(1 + BH) - 14, f"{BL}")
    sh.dim_v(Yy(1 + BH), Yy(1), X(BL / 2) + 24, f"{BH}")
    sh.leader(X(P["basket_rail_x"]), Yy(2), X(P["basket_rail_x"]) + 30, 770, "printed dovetail rail on the floor")
    sh.leader(X(-P["basket_rail_x"]), Yy(3), X(-P["basket_rail_x"]) - 30, 770, "matching slot in basket base", "end")
    sh.leader(X(-BL / 2 + 1), Yy(BH - 4), 90, 560, "open top, slotted front/back walls", "start")
    sh.leader(X(26), Yy(14), X(26) + 60, 560, "10 g silica gel packs (≈ 8–10)")
    sh.text(56, 800, "Slides in from the printer side when the cover is off; trapped by the steel once mounted.", "sm")
    sh.text(56, 818, f"Basket {BL} × {BD} × {BH} mm holds ≈ {int((BL-2*BW)*(BD-2*BW)*(BH-base)/1000)} cm³ of packs.", "sm")

    # Detail E — seam joint (scale 2.6)
    s5 = 2.6
    ox, oy = 1000, 700
    box(720, 480, 640, 360, "E  Seam between corner parts  (2.6:1, viewed from inside)")
    X = lambda x: ox + s5 * x
    Yy = lambda y: oy - s5 * y
    sh.rect(X(-90), Yy(FW + T), s5 * 180, s5 * (FW + T), "petgs")
    sh.rect(X(-90), Yy(FW + T + 40), s5 * 180, s5 * 40, "petgs")
    sh.line(X(0), Yy(FW + T + 40), X(0), Yy(FW + T - 2), "o", 'stroke-dasharray="6 3"')
    key = [(-8, 6), (0, 7), (0, 11), (-8, 12)]
    tail = [(0, 5), (9, 3.5), (9, 14.5), (0, 13)]
    sh.poly([(X(a), Yy(b)) for a, b in tail], "petg")
    sh.rect(X(-20), Yy(FW + T + 36), s5 * 40, s5 * 32, "o", f'fill="{PETG}" fill-opacity=".85"')
    sh.leader(X(6), Yy(9), X(40), Yy(-10), "dovetail key in flange, glued")
    sh.leader(X(14), Yy(FW + T + 20), X(60), Yy(FW + T + 50), "2 mm splice plate inside\nwall, glued across seam")
    sh.text(X(-88), Yy(-6), "flange", "sm"); sh.text(X(-88), Yy(FW + T + 44), "wall", "sm")
    sh.text(736, 830, "The window also bridges all four seams, so the frame is stiff once bonded.", "sm")
    return sh.render("03-construction-details.svg")


# ================================================================ 04 print layout
def corner_footprint(top=True):
    """L-shaped footprint (x, y) of one corner part laid contact-face-down, origin at outer corner."""
    leg_x, leg_y = xf, yf
    wide = FW + T + LW
    grip = FW + T + GB if top else wide
    return leg_x, leg_y, wide, grip


def sheet_print():
    sh = Sheet(1400, 1000, "Concept 04 — Print plan (CORE One bed 250 × 220 × 270)",
               "Four corner parts, two per plate, contact face down. PETG, 4+ perimeters, 0.2 mm layers. Basket and splices on plate 3.",
               "PCO-FC-04")
    s = 1.55
    bx, by = P["bed_x"], P["bed_y"]
    lx, ly, wide, grip = corner_footprint()

    def plate(ox, oy, label, pieces):
        sh.rect(ox, oy, s * bx, s * by, "o", 'fill="#eef0f2"')
        sh.text(ox, oy - 10, label, "lab", extra='style="font-weight:700"')
        for kind, rot, name, top in pieces:
            g = []
            if kind == "L":
                w2 = grip if top else wide
                pts = [(0, 0), (lx, 0), (lx, FW + T + LW), (wide, FW + T + LW), (wide, ly), (0, ly)]
                pts = [(0, 0), (lx, 0), (lx, wide), (w2, wide), (w2, ly), (0, ly)]
                pts += []
                tab = [(lx, 6), (lx + 9, 4.5), (lx + 9, 15.5), (lx, 14)]
                if rot:
                    pts = [(bx - 4 - x, by - 4 - y) for x, y in pts]
                    tab = [(bx - 4 - x, by - 4 - y) for x, y in tab]
                else:
                    pts = [(x + 4, y + 4) for x, y in pts]
                    tab = [(x + 4, y + 4) for x, y in tab]
                sh.poly([(ox + s * x, oy + s * y) for x, y in pts], "petg", 'fill-opacity=".9"')
                sh.poly([(ox + s * x, oy + s * y) for x, y in tab], "petg")
                cxp = sum(p[0] for p in pts[:2]) / 2
                tx, ty = (pts[0][0] + 85, pts[0][1] + 70) if not rot else (pts[0][0] - 85, pts[0][1] - 70)
                sh.text(ox + s * tx, oy + s * ty, name, "lab", "middle", 'style="font-weight:600"')
            elif kind == "basket":
                sh.rect(ox + s * 10, oy + s * 10, s * BL, s * BD, "o", 'fill="#c9ccd1"')
                sh.text(ox + s * (10 + BL / 2), oy + s * (10 + BD / 2) + 4, f"basket {BL}×{BD}×{BH}", "lab", "middle")
                for i in range(4):
                    sh.rect(ox + s * (10 + i * 48), oy + s * 100, s * 40, s * 80, "o2", f'fill="{PETG}" fill-opacity=".35"')
                sh.text(ox + s * 10, oy + s * 196, "4 × splice plates 40 × 80 × 2 (lay flat)", "lab")
                for i in range(4):
                    sh.rect(ox + s * (205 + 0), oy + s * (20 + i * 22), s * 30, s * 14, "o2", f'fill="{PETG}" fill-opacity=".6"')
                sh.text(ox + s * 220, oy + s * 120, "magnet", "sm", "middle"); sh.text(ox + s * 220, oy + s * 129, "coupons", "sm", "middle")

    plate(60, 140, "Plate 1 — corners TL + BR", [("L", False, "TL (grip)", True), ("L", True, "BR (rails)", False)])
    plate(500, 140, "Plate 2 — corners TR + BL", [("L", False, "BL (rails)", False), ("L", True, "TR (grip)", True)])
    plate(940, 140, "Plate 3 — basket, splices, coupon", [("basket", False, "", False)])
    notes = [
        f"Each corner is an L: {xf:.0f} × {yf:.0f} mm footprint, {ZT:.0f} mm tall — two nest rotated 180° on one plate.",
        "Contact (magnet) face down on a smooth sheet = flattest possible seal face.",
        "Lip chamfer and the 45° finger pull mean no supports anywhere.",
        "Top corners carry the finger pulls; bottom corners carry the basket rails.",
        "PETG: 4 perimeters, 25 % gyroid, 0.2 mm layers; wall is 3.0 mm ≈ 6–7 lines at 0.45 mm.",
        "Print the magnet coupon first and check pull-off force on the printer before the big parts.",
        "Footprint figures assume interior 260 × 300; check fit in PrusaSlicer before committing.",
    ]
    for i, n in enumerate(notes):
        sh.text(60, 560 + i * 24, "• " + n, "lab")
    vol = petg_volume_cm3()
    sh.text(60, 560 + len(notes) * 24 + 20, f"Estimated PETG: ≈ {vol*P['petg_density']*1.1:.0f} g including 10 % for infill/brims (all plates).",
            "lab", extra='style="font-weight:700"')
    return sh.render("04-print-plan.svg")


# ================================================================ 05 installed
def sheet_installed():
    sh = Sheet(1400, 1000, "Concept 05 — Installed on the CORE One",
               "Right-hand side (spool side). Printer outline from published overall size; side panel features to be measured.",
               "PCO-FC-05")
    pw, pd, ph = P["printer"]["width"], P["printer"]["depth"], P["printer"]["height"]
    s = 1.2
    ox, oy = 90, 860
    X = lambda d: ox + s * d
    Y = lambda h: oy - s * h
    sh.rect(X(0), Y(ph), s * pd, s * ph, "o", 'fill="url(#steelg)" rx="10"')
    sh.text(X(10), Y(ph) - 8, "front", "sm"); sh.text(X(pd) - 10, Y(ph) - 8, "rear", "sm", "end")
    hub_d, hub_h = pd / 2, ph * 0.55
    cxd, cyh = hub_d, hub_h - SPY
    sh.rect(X(cxd - xf), Y(cyh + yf), s * 2 * xf, s * 2 * yf, "petgs")
    sh.rect(X(cxd - xi), Y(cyh + yi), s * IW, s * IH, "acr")
    sh.circle(X(hub_d), Y(hub_h), s * SPR, "ph"); sh.circle(X(hub_d), Y(hub_h), 4, extra=f'fill="{INK}"')
    for (mx, my) in MAGNETS:
        sh.circle(X(cxd + mx), Y(cyh + my), s * MPD / 2, "mag")
    sh.dim_h(X(0), X(pd), Y(ph) - 24, f"{pd} depth (VERIFY)", Y(ph))
    sh.dim_v(Y(ph), Y(0), X(0) - 26, f"{ph} height (VERIFY)", X(0))
    sh.dim_h(X(cxd - xf), X(cxd + xf), Y(cyh - yf) + 22, f"cover {2*xf:.0f}")
    sh.leader(X(hub_d) + 4, Y(hub_h) - 4, X(pd) + 40, Y(hub_h) + 60, "spool hub — cover centre sits", "start")
    sh.text(X(pd) + 44, Y(hub_h) + 80, f"{SPY} mm below it (VERIFY position)", "lab")
    sh.leader(X(cxd + xf - 4), Y(cyh + yf - 4), X(pd) + 40, Y(cyh + yf) - 30, "flange must land on flat steel all round")
    sh.text(X(pd / 2), Y(0) + 26, "SIDE ELEVATION (right side)", "lab", "middle", 'style="font-weight:700"')

    # plan view
    ox2, oy2 = 890, 190
    k = 0.8
    PX = lambda x: ox2 + k * x
    PY = lambda y: oy2 + k * y
    sh.rect(PX(0), PY(0), k * pw, k * pd, "o", 'fill="url(#steelg)" rx="8"')
    sh.text(PX(pw / 2), PY(pd) + 18, "front", "sm", "middle")
    sh.rect(PX(pw), PY(pd - (cxd + xf)), k * FT, k * 2 * xf, "petgs")
    sh.rect(PX(pw + FT), PY(pd - (cxd + xo)), k * (ZT - FT), k * 2 * xo, "petg")
    sh.rect(PX(pw + ZL1), PY(pd - (cxd + xi)), k * WT, k * IW, "acr")
    sh.dim_h(PX(0), PX(pw), PY(0) - 20, f"{pw}", PY(0))
    sh.dim_h(PX(pw), PX(pw + ZT), PY(pd - (cxd + xf)) - 14, f"+{ZT:.0f}")
    sh.text(PX(pw / 2), PY(0) - 46, "PLAN", "lab", "middle", 'style="font-weight:700"')
    a1, a2 = (PX(pw + ZT + 8), PY(pd / 2)), (PX(pw + ZT + 70), PY(pd / 2))
    sh.line(*a1, *a2, extra=f'stroke="{INK}" stroke-width="2.2" marker-end="url(#ak)"')
    sh.text(a2[0] - 50, a2[1] - 10, "pull off", "lab")
    sh.text(PX(0), PY(pd) + 48, f"Width with cover ≈ {pw + ZT:.0f} mm (flat side, worst case).", "lab")
    sh.text(PX(0), PY(pd) + 68, "A recessed holder lets interior_depth shrink.", "lab")

    checks = ["Measure before CAD freeze:",
              f"1. Is a {2*xf:.0f} × {2*yf:.0f} flat steel ring free of screws/vents?",
              "2. Spool hub position (from front edge, floor).",
              "3. How far a full spool stands proud (depth).",
              "4. PTFE inlet inside footprint, or notch?",
              "5. Steel thickness/coating (coupon test).",
              "6. Door and lid swing clearance."]
    for i, c in enumerate(checks):
        sh.text(890, 690 + i * 24, c, "lab", extra='style="font-weight:700"' if i == 0 else "")
    return sh.render("05-installed.svg")


# ---------------------------------------------------------------- estimates
def petg_volume_cm3():
    walls = 2 * (2 * xo + 2 * yo) / 2 * T * (ZT - FT)          # perimeter * t * h (approx)
    walls = (2 * (2 * xo) + 2 * (2 * yo)) * T * (ZT - FT)
    flange = (2 * xf * 2 * yf - 2 * xi * 2 * yi) * FT
    lip = (IW * IH - AP_W * AP_H) * LT + (2 * IW + 2 * IH) * LW * LW / 2
    grips = 2 * (GL * (GH + 2 * GB) * 2)
    rails = 2 * (ID - 10) * 8 * 4
    basket = (2 * BL * BH + 2 * BD * BH) * BW + BL * BD * 5 * 0.6
    splices = 4 * 40 * 80 * 2
    return (walls + flange + lip + grips + rails + basket + splices) / 1000


def main():
    files = [sheet_iso(), sheet_ortho(), sheet_details(), sheet_print(), sheet_installed()]
    vol = petg_volume_cm3()
    acr_g = WIN_W * WIN_H * WT / 1000 * P["acrylic_density"]
    pull = len(MAGNETS) * P["magnet_pull_rated_kg"] * P["magnet_derate"]
    print("wrote:", ", ".join(files))
    print(f"outside {2*xf:.0f} x {2*yf:.0f} x {ZT:.0f} mm, window {WIN_W:.0f} x {WIN_H:.0f} x {WT} mm")
    print(f"PETG ~{vol*P['petg_density']:.0f} g solid-equivalent, acrylic ~{acr_g:.0f} g")
    print(f"estimated pull-off ~{pull:.0f} kgf ({len(MAGNETS)} magnets x {P['magnet_pull_rated_kg']} kg x {P['magnet_derate']})")


if __name__ == "__main__":
    main()
