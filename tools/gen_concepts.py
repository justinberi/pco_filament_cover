#!/usr/bin/env python3
"""Generate the SVG concept drawings for the Prusa CORE One magnetic spool cover (v2).

v2: no flange; 10x2x2 mm bar magnets glued into slots in the walls' rear end face;
acrylic window captured in a hidden groove behind an opaque front rim.

All geometry is derived from design/parameters.json. Run:  python3 tools/gen_concepts.py
Outputs: docs/concepts/*.svg, design/derived_dimensions.json, and a check report on stdout.
The script exits non-zero if any dimensional check fails.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = json.loads((ROOT / "design" / "parameters.json").read_text())
OUT = ROOT / "docs" / "concepts"
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- derived geometry
# Frame: x across the printer depth, y up, z out from the steel (z=0 is the contact face).
# n = distance inward from a wall's outer face.
IW, IH, ID = P["interior_width"], P["interior_height"], P["interior_depth"]
T = P["wall"]
xi, yi = IW / 2, IH / 2                    # plain-wall inner half sizes
xo, yo = xi + T, yi + T                    # outer half sizes
LT, LI = P["front_lip_thickness"], P["front_lip_inward"]
FBT, FBH = P["front_band_thickness"], P["front_band_height"]
WT, GW = P["window_thickness"], P["window_groove_width"]
GBS, WEC = P["window_groove_bottom_skin"], P["window_edge_clearance"]
ZT = ID + GW + LT                          # overall depth
ZG0, ZG1 = ID, ID + GW                     # groove z range (window seat)
ZL0 = ZT - LT                              # lip back face
ZFB = ZT - FBH                             # front band starts (plus 45 deg transition below)
N_LIP = T + LI                             # rim width seen from the front
AP_W, AP_H = 2 * (xo - N_LIP), 2 * (yo - N_LIP)        # clear aperture
GB_X, GB_Y = xo - GBS, yo - GBS            # groove bottom half sizes
WIN_W, WIN_H = 2 * (GB_X - WEC), 2 * (GB_Y - WEC)      # window
N_WIN = GBS + WEC                          # window edge, n
ZW0, ZW1 = ZL0 - WT, ZL0                   # window z (pressed against the lip)
ROOF_LOW = ZG0 - (FBT - GBS)               # groove roof meets the band face (45 deg, grows from the skin)
CB_N, CB_W, CB_D = P["capillary_break_n"], P["capillary_break_width"], P["capillary_break_depth"]
CB0, CB1 = CB_N - CB_W / 2, CB_N + CB_W / 2   # capillary-break channel in the lip back face (n range)
TOL_W, TOL_T = P["acrylic_cut_tol"], P["acrylic_thickness_tol"]  # acrylic cut and thickness tolerances
N_EDGE_MAX = GBS + 2 * WEC + TOL_W          # window edge, worst case (undersize, shifted to the other side)
GLUE = P["glue_zone_beyond_window_edge"]
TG, TD = P["seam_tongue"], P["seam_tongue_depth"]
TZ_END = ZG0 - P["seam_tongue_stop_below_groove"]   # tongue runs from z=0 to here (stays out of the groove skin)

ML, MW, MH = P["magnet_length"], P["magnet_width"], P["magnet_height"]
MC, MR = P["magnet_pocket_clearance"], P["magnet_recess"]
PL, PW, PD = ML + 2 * MC, MW + 2 * MC, MR + MH + MC    # pocket length, width, depth
MBT = PW + 2 * P["magnet_band_wall"]       # rear band thickness (n)
MBH = PD + P["magnet_band_floor"]          # rear band height (z), plus 45 deg transition
MBT_Z = MBH + (MBT - T)                    # top of transition
N_MAG = MBT / 2                            # pocket centre, n


def spread(lo, hi, k):
    return [lo + (hi - lo) * i / (k - 1) for i in range(k)] if k > 1 else [(lo + hi) / 2]


EM, SM = P["magnet_end_margin"], P["magnet_seam_margin"]
_hx = spread(SM, xo - EM, P["magnets_per_top_bottom_wall"] // 2)
_hy = spread(SM, yo - EM, P["magnets_per_side_wall"] // 2)
MAG_X = sorted([-v for v in _hx] + _hx)    # along top/bottom walls
MAG_Y = sorted([-v for v in _hy] + _hy)    # along left/right walls
MAGNETS = [(x, s * (yo - N_MAG), "h") for s in (1, -1) for x in MAG_X] + \
          [(s * (xo - N_MAG), y, "v") for s in (1, -1) for y in MAG_Y]

GL, GH, GD, GS, GY = P["grip_length"], P["grip_height"], P["grip_depth"], P["grip_skin"], P["grip_centre_y"]
GZ = P["grip_centre_z"]                    # grip mouth centre z
gz0, gz1 = GZ - GH / 2, GZ + GH / 2
GB = GD + GS                               # inward bump from outer face (n)

BL, BD, BH, BW = P["basket_length"], P["basket_depth"], P["basket_height"], P["basket_wall"]
BB, BZ0 = P["basket_base"], P["basket_z0"]
RAIL_H = P["rail_height"]
SD = P["basket_slot_depth"]
BY0 = -yi + RAIL_H - SD                    # basket underside: slot ceiling rests on the rail top
BY1 = BY0 + BH
RX = P["basket_rail_x"]
RAIL_Z0 = P["rail_z0"]
RW0, RW1, RC, RLI = P["rail_width_base"], P["rail_width_top"], P["rail_slot_clearance"], P["rail_lead_in"]
RAIL_Z1 = BZ0 + BD                         # rail ends at the stop block = basket front
RS_L, RS_H = P["rail_stop_length"], P["rail_stop_extra_height"]
RAIL_END = RAIL_Z1 + RS_L + RAIL_H + RS_H  # end of the 45 deg chamfer on the stop
BMH = RAIL_H + P["basket_magnet_centre_above_rail"]   # stop/basket magnet centre height above the floor's inner face
BMG = P["basket_magnet_gap"]
SPD, SPW = P["spool"]["diameter"], P["spool"]["width"]
SPR = SPD / 2
SPY = P["spool_offset_above_cover_centre"]
SPZ0 = P["spool_z0"]
SPZ1 = SPZ0 + SPW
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



def wall_profile(z_top=None):
    """Closed (n, z) outline of one wall's cross-section, outer face at n=0.
    Includes the rear magnet band (with 45 deg transition), plain wall, front band,
    window groove (45 deg roof) and front lip."""
    tb = FBT - T
    return [(0, 0), (0, ZT), (N_LIP, ZT), (N_LIP, ZL0),
            (CB1, ZL0), (CB1, ZL0 + CB_D), (CB0, ZL0 + CB_D), (CB0, ZL0),      # capillary break
            (GBS, ZL0), (GBS, ZG0), (FBT, ROOF_LOW),                           # groove bottom, roof from the skin
            (FBT, ZFB), (T, ZFB - tb), (T, MBT_Z), (MBT, MBH), (MBT, 0)]


def grip_pocket(nmax_extra=1.0):
    return [(-nmax_extra, gz0 - nmax_extra), (GD, gz0 + GD), (GD, gz1 + GD), (-nmax_extra, gz1 - nmax_extra)]


def grip_bump():
    """Inner bump around the pocket. Its bed-side (high-z) face slopes down from the wall
    at 45 deg, so printed front face down it grows out of the wall (no island)."""
    d = GS * math.sqrt(2)
    z_tip = gz1 + GD + GS
    return [(T, gz0 + T - d), (GB, gz0 + GB - d), (GB, z_tip), (T, z_tip + (GB - T))]


def rail_section():
    """(n, z) section of a floor rail with its end stop; n measured from the wall's outer face."""
    return [(T, RAIL_Z0), (T + RAIL_H - RLI, RAIL_Z0), (T + RAIL_H, RAIL_Z0 + RLI), (T + RAIL_H, RAIL_Z1),
            (T + RAIL_H + RS_H, RAIL_Z1), (T + RAIL_H + RS_H, RAIL_Z1 + RS_L), (T, RAIL_END)]


def rail_width(h):
    return RW0 + (RW1 - RW0) * h / RAIL_H


def stop_magnet_pocket():
    """(n, z) section of the magnet pocket in a rail stop; opens toward -z (toward the basket)."""
    nc = T + BMH
    return [(nc - PW / 2, RAIL_Z1 - 1), (nc + PW / 2, RAIL_Z1 - 1), (nc + PW / 2, RAIL_Z1 + PD), (nc - PW / 2, RAIL_Z1 + PD)]


def pair_force_N(gap, na=12, nb=4):
    """Attraction between two 10x2x2 bars, pole faces parallel at `gap` mm (surface-charge model, Br=1.45 T)."""
    mu0 = 4e-7 * math.pi
    ms = 1.45 / mu0
    a, b, h = ML, MW, MH
    pts = [((i + .5) / na * a - a / 2, (j + .5) / nb * b - b / 2) for i in range(na) for j in range(nb)]
    da = (a / na) * (b / nb)
    f = 0.0
    for z1, s1 in ((0, 1), (-h, -1)):
        for z2, s2 in ((gap, -1), (gap + h, 1)):
            dz = z2 - z1
            for x1, y1 in pts:
                for x2, y2 in pts:
                    f += s1 * s2 * dz / ((x2 - x1) ** 2 + (y2 - y1) ** 2 + dz * dz) ** 1.5
    return -f * mu0 * ms ** 2 * da * da / (4 * math.pi) * 1e-6


def _inside(pt, poly):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def layer_scan(add, cut=(), n_max=22.0, dn=0.02, dz=0.2):
    """Slice an (n, z) section into layers, printed front face down (build direction -z).
    Returns (islands, worst unsupported overhang beyond 45 deg in mm)."""
    ns = [i * dn for i in range(int(n_max / dn) + 1)]
    islands, worst = 0, 0.0
    prev = None
    k = 0
    while True:
        z = ZT - dz / 2 - k * dz
        if z < 0:
            break
        row = [any(_inside((n, z), a) for a in add) and not any(_inside((n, z), c) for c in cut) for n in ns]
        if prev is not None:
            sup = [i for i, v in enumerate(prev) if v]
            # contiguous runs in this layer
            i = 0
            while i < len(row):
                if row[i]:
                    j = i
                    while j + 1 < len(row) and row[j + 1]:
                        j += 1
                    if not any(prev[i:j + 1]):
                        islands += 1
                    for q in range(i, j + 1):
                        if not prev[q]:
                            dist = min(abs(q - t) for t in sup) * dn if sup else 99
                            worst = max(worst, dist - dz - dn)   # sampling allows one dn
                    i = j + 1
                else:
                    i += 1
        prev = row
        k += 1
    return islands, round(max(worst, 0.0), 3)


def sightline(theta_deg, t):
    """45-deg view past the rim's back corner (N_LIP, ZL0) through a window of thickness t.
    Returns (n seen on the window back face, n where the ray then meets the groove roof)."""
    th = math.radians(theta_deg)
    tr = math.asin(math.sin(th) / P["acrylic_refractive_index"])
    n_exit = N_LIP - t * math.tan(tr)
    z_exit = ZL0 - t
    a = math.tan(th)
    n_roof = (n_exit + a * (ZG0 + GBS - z_exit)) / (1 + a)
    return n_exit, n_roof


# ================================================================ 01 pictorial
def sheet_iso():
    sh = Sheet(1400, 1000, "Concept 01 — Magnetic spool cover, pictorial (v2)",
               "No flange: bar magnets glued into the wall end face · window captured in a hidden groove behind a 9 mm PETG rim · desiccant basket · finger pulls",
               "PCO-FC-01")
    pr = make_proj(690, 500, 1.6)
    sh.poly(rect3(pr, "z", -0.5, -200, 185, -190, 215), extra='fill="url(#steelg)" stroke="#111" stroke-width="1"')
    p = pr(-200, 215, 0)
    sh.text(p[0] - 6, p[1] - 10, "Printer side panel (powder-coated steel)", "lab")
    # interior faces seen through the aperture
    sh.poly(rect3(pr, "x", -xi, -yi, yi, 0, ZFB), extra='fill="#d9581a" stroke="none"')
    sh.poly(rect3(pr, "y", -yi, -xi, xi, 0, ZFB), extra='fill="#e8752f" stroke="none"')
    xb, yb = xo - FBT, yo - FBT
    sh.poly(rect3(pr, "x", -xb, -yb, yb, ZFB, ZW0), extra='fill="#c94f14" stroke="none"')
    sh.poly(rect3(pr, "y", -yb, -xb, xb, ZFB, ZW0), extra='fill="#f0843d" stroke="none"')
    # left grip bump (inside): visible faces
    bump = grip_bump()
    y0, y1 = GY - GL / 2 - 2, GY + GL / 2 + 2
    X = lambda n: -(xo - n)
    (n0, z0), (n1, z1), (n2, z2), (n3, z3) = bump
    sh.poly([pr(X(n1), y0, z1), pr(X(n2), y0, z2), pr(X(n2), y1, z2), pr(X(n1), y1, z1)], extra=f'fill="{PETG_D}" stroke="{INK}" stroke-width=".6"')
    sh.poly([pr(X(n3), y0, z3), pr(X(n2), y0, z2), pr(X(n2), y1, z2), pr(X(n3), y1, z3)], extra=f'fill="#ff8c4a" stroke="{INK}" stroke-width=".6"')
    sh.poly([pr(X(n), y1, z) for n, z in bump], extra=f'fill="{PETG_L}" stroke="{INK}" stroke-width=".6"')
    # rails
    for rx in (-RX, RX):
        sh.poly(rect3(pr, "y", -yi + RAIL_H, rx - 5, rx + 5, RAIL_Z0, RAIL_Z1), extra=f'fill="{PETG_L}" stroke="{INK}" stroke-width=".5"')
        sh.poly(rect3(pr, "y", -yi + RAIL_H + RS_H, rx - 5, rx + 5, RAIL_Z1, RAIL_Z1 + RS_L), extra=f'fill="{PETG_L}" stroke="{INK}" stroke-width=".5"')
    # basket
    bz1 = BZ0 + BD
    sh.poly(rect3(pr, "y", BY1, -BL / 2, BL / 2, BZ0, bz1), extra='fill="#5b5e66" stroke="#222" stroke-width=".8"')
    import random
    rnd = random.Random(7)
    for i in range(9):
        cx = -BL / 2 + 18 + i * 18 + rnd.uniform(-3, 3)
        cz = BZ0 + 14 + (i % 2) * 22 + rnd.uniform(-3, 3)
        sh.poly(rect3(pr, "y", BY1 - 2, cx - 8, cx + 8, cz - 11, cz + 11), extra='fill="#f7f4ec" stroke="#888" stroke-width=".6"')
        q = pr(cx, BY1 - 2, cz)
        sh.circle(q[0], q[1], 2.4, extra='fill="#f39a1e" stroke="none"')
    sh.poly(rect3(pr, "x", BL / 2, BY0, BY1, BZ0, bz1), extra=f'fill="#7c8088" stroke="{INK}" stroke-width=".8"')
    sh.poly(rect3(pr, "z", bz1, -BL / 2, BL / 2, BY0, BY1), extra=f'fill="#9da2aa" stroke="{INK}" stroke-width=".8"')
    for i in range(11):
        sx = -BL / 2 + 12 + i * 15.6
        sh.poly(rect3(pr, "z", bz1, sx - 2.5, sx + 2.5, BY0 + BB + 1, BY1 - 5), extra='fill="#3a3d43" stroke="none"')
    # spool
    sh.poly(circ3(pr, 0, SPY, SPZ0, SPR), extra='fill="#1e2024" stroke="#000" stroke-width=".8"')
    drum = hull(circ3(pr, 0, SPY, SPZ0 + 2, SPR - 12) + circ3(pr, 0, SPY, SPZ1 - 2, SPR - 12))
    sh.poly(drum, extra=f'fill="{FIL}" stroke="#123" stroke-width=".8"')
    sh.poly(circ3(pr, 0, SPY, SPZ1, SPR), extra='fill="#23262b" fill-opacity=".78" stroke="#000" stroke-width="1"')
    for a in range(0, 360, 60):
        win = [pr(r_ * math.cos(math.radians(a + t)), SPY + r_ * math.sin(math.radians(a + t)), SPZ1)
               for r_, t in ((40, -18), (86, -12), (86, 12), (40, 18))]
        sh.poly(win, extra=f'fill="{FIL}" fill-opacity=".85" stroke="none"')
    sh.poly(circ3(pr, 0, SPY, SPZ1, 27), extra='fill="#6c727b" stroke="#111" stroke-width=".8"')
    # window (only the aperture part is visible) + lip inner edges
    ax, ay = AP_W / 2, AP_H / 2
    sh.poly(rect3(pr, "x", -ax, -ay, ay, ZL0, ZT), extra=f'fill="{PETG_D}" stroke="none"')
    sh.poly(rect3(pr, "y", -ay, -ax, ax, ZL0, ZT), extra=f'fill="{PETG_L}" stroke="none"')
    sh.poly(rect3(pr, "z", ZL0, -ax, ax, -ay, ay), extra='fill="url(#glass)" stroke="#2f7fa3" stroke-width="1"')
    a1, a2, b1 = pr(-ax + 25, ay - 8, ZL0), pr(-ax + 100, ay - 8, ZL0), pr(-ax + 8, ay - 110, ZL0)
    sh.poly([a1, a2, b1], extra='fill="#fff" fill-opacity=".3" stroke="none"')
    # outer walls
    sh.poly(rect3(pr, "y", yo, -xo, xo, 0, ZT), extra=f'fill="{PETG_L}" stroke="{INK}" stroke-width="1"')
    sh.poly(rect3(pr, "x", xo, -yo, yo, 0, ZT), extra=f'fill="{PETG_D}" stroke="{INK}" stroke-width="1"')
    sh.path(ring_path(rect3(pr, "z", ZT, -xo, xo, -yo, yo), rect3(pr, "z", ZT, -ax, ax, -ay, ay)),
            extra=f'fill="{PETG}" fill-rule="evenodd" stroke="{INK}" stroke-width="1"')
    gp = [pr(xo, GY - GL / 2, gz0), pr(xo, GY + GL / 2, gz0), pr(xo, GY + GL / 2, gz1), pr(xo, GY - GL / 2, gz1)]
    sh.poly(gp, extra='fill="#3b1a08" stroke="#000" stroke-width="1"')
    sh.poly([pr(xo, GY - GL / 2 + 3, gz1), pr(xo, GY + GL / 2 - 3, gz1), pr(xo - 1, GY + GL / 2 - 3, gz1 - 7), pr(xo - 1, GY - GL / 2 + 3, gz1 - 7)],
            extra='fill="#7a3510" stroke="none"')
    for a, b in ((pr(0, yo, 0), pr(0, yo, ZT)), (pr(xo, 0, 0), pr(xo, 0, ZT)), (pr(0, yo, ZT), pr(0, ay, ZT)), (pr(xo, 0, ZT), pr(ax, 0, ZT))):
        sh.line(*a, *b, extra='stroke="#5a2306" stroke-width="1" stroke-dasharray="4 2"')

    L = sh.leader
    q = pr(-30, 60, ZL0); L(*q, 330, 135, f"{WT:g} mm cast acrylic window, edges hidden\nin a groove behind the rim (no glue visible)", "end")
    q = pr(-xo + 60, yo, 50); L(*q, 330, 225, f"PETG walls {T:g} mm, no flange;\nprinted as 4 corner parts", "end")
    q = pr(0, SPY + 60, SPZ1); L(*q, 330, 470, f"1 kg spool on the stock holder\n(Ø{SPD} × {SPW} envelope)", "end")
    q = pr(-xo + 4, -40, ZT); L(*q, 330, 600, f"Front rim {N_LIP:g} mm: opaque PETG\nover the window edge", "end")
    q = pr(xo, GY, GZ); L(*q, 1040, 300, "Finger pull, both sides:\nclosed pocket, 45° undercut hook")
    q = pr(xo, 0, ZT - 30); L(*q, 1040, 430, "Seam: glued tongue-and-groove;\nwindow bridges every seam")
    q = pr(BL / 2 - 20, (BY0 + BY1) / 2, BZ0 + BD); L(*q, 1040, 580, "Desiccant basket on dovetail rails;\nindicating gel visible through window")
    a, b = pr(-xo + 10, -yo - 10, ZT + 10), pr(-xo + 10, -yo - 10, ZT + 110)
    sh.line(*a, *b, extra=f'stroke="{INK}" stroke-width="2.4" marker-end="url(#ak)"')
    sh.text(b[0] - 10, b[1] - 4, "Pull the whole cover off", "lab", "end", 'style="font-weight:600"')
    sh.text(b[0] - 10, b[1] + 13, "to load filament", "lab", "end")
    # inset: rear (contact) face with magnet slots
    k, ox_, oy_ = 1.0, 1050, 905          # quarter of the rear face, true scale 1:1 on this sheet
    QX = lambda x: ox_ + k * x
    QY = lambda y: oy_ - k * y
    sh.rect(QX(0), QY(yo), k * xo, k * yo, "o", f'fill="{PETG}"')
    sh.rect(QX(0), QY(yo - MBT), k * (xo - MBT), k * (yo - MBT), "o2", 'fill="#3a3d43"')
    for (mx, my, o) in MAGNETS:
        if mx < 0 or my < 0:
            continue
        w, h = (PL, PW) if o == "h" else (PW, PL)
        sh.rect(QX(mx - w / 2), QY(my + h / 2), k * w, k * h, extra='fill="#e9edf1" stroke="#111" stroke-width=".6"')
    sh.text(QX(0) - 4, QY(yo) - 6, "Rear (contact) face, top-right quarter", "sm", extra='style="font-weight:600"')
    sh.text(QX(xo) + 10, QY(yo) + 14, f"{len(MAGNETS)} × {ML:g}×{MW:g}×{MH:g}", "lab", extra='style="font-weight:600"')
    sh.text(QX(xo) + 10, QY(yo) + 31, "N52 bars glued into")
    sh.text(QX(xo) + 10, QY(yo) + 48, f"slots in the {MBT:g} mm")
    sh.text(QX(xo) + 10, QY(yo) + 65, "wall end")
    y0 = 875
    specs = [("Outside", f"{2*xo:.0f} × {2*yo:.0f} × {ZT:g} mm"), ("Inside", f"{IW} × {IH} × {ID} mm"),
             ("Window", f"{WIN_W:.0f} × {WIN_H:.0f} × {WT:g} mm"), ("Magnets", f"{len(MAGNETS)} × {ML:g}×{MW:g}×{MH:g} N52"),
             ("Fasteners", "none")]
    for i, (kk, v) in enumerate(specs):
        x = 40 + i * 190
        sh.text(x, y0, kk, "st"); sh.text(x, y0 + 22, v, "lab", extra='style="font-weight:600;font-size:15px"')
    return sh.render("01-concept-pictorial.svg")


# ================================================================ 02 orthographic
def sheet_ortho():
    sh = Sheet(1400, 1000, "Concept 02 — Orthographic views & sections (v2)",
               "Front (window side), rear (contact face with magnet slots), sections A-A and B-B, top. Phantom lines show the spool envelope.",
               "PCO-FC-02")
    s = 1.2
    # ---- front view
    cx, cy = 225, 330
    X = lambda x: cx + s * x
    Y = lambda y: cy - s * y
    sh.rect(X(-xo), Y(yo), s * 2 * xo, s * 2 * yo, "o", f'fill="{PETG}"')
    sh.rect(X(-AP_W / 2), Y(AP_H / 2), s * AP_W, s * AP_H, "acr")
    sh.rect(X(-WIN_W / 2), Y(WIN_H / 2), s * WIN_W, s * WIN_H, "hid")
    sh.circle(X(0), Y(SPY), s * SPR, "ph"); sh.circle(X(0), Y(SPY), s * 27, "ph")
    sh.rect(X(-BL / 2), Y(BY1), s * BL, s * BH, "o2", 'fill="#c9ccd1"')
    for sgn in (1, -1):
        sh.rect(X(sgn * (xo - GB) if sgn > 0 else -xo), Y(GY + GL / 2), s * GB, s * GL, "hid")
        x0 = sgn * (xo - GB) if sgn > 0 else -(xo - N_LIP)
        sh.rect(X(x0), Y(GY + GL / 2 + 2), s * (GB - N_LIP), s * (GL + 4), "o2", f'fill="{PETG_D}"')
    sh.line(X(0), Y(yo + 14), X(0), Y(-yo - 14), "cl"); sh.line(X(-xo - 14), Y(0), X(xo + 14), Y(0), "cl")
    sh.line(X(-xo - 22), Y(GY), X(-xo - 8), Y(GY), "o", 'stroke-width="2"'); sh.text(X(-xo - 24), Y(GY) - 5, "A", "lab", "end")
    sh.line(X(xo + 8), Y(GY), X(xo + 22), Y(GY), "o", 'stroke-width="2"'); sh.text(X(xo + 24), Y(GY) - 5, "A", "lab")
    bx = MAG_X[len(MAG_X) // 2 + 1]
    sh.line(X(bx), Y(-yo - 8), X(bx), Y(-yo - 22), "o", 'stroke-width="2"'); sh.text(X(bx) + 4, Y(-yo - 22) + 4, "B", "lab")
    sh.dim_h(X(-xo), X(xo), Y(yo) - 26, f"{2*xo:g}", Y(yo))
    sh.dim_h(X(-AP_W / 2), X(AP_W / 2), Y(AP_H / 2) + 14, f"aperture {AP_W:g}")
    sh.dim_v(Y(yo), Y(-yo), X(-xo) - 34, f"{2*yo:g}", X(-xo))
    sh.dim_v(Y(AP_H / 2), Y(-AP_H / 2), X(AP_W / 2) - 10, f"{AP_H:g}")
    sh.text(cx, Y(-yo) + 44, "FRONT (window side)", "lab", "middle", 'style="font-weight:700"')
    sh.text(cx, Y(-yo) + 60, f"window {WIN_W:g} × {WIN_H:g} (dashed) behind the {N_LIP:g} mm rim; finger-pull bumps visible inside", "sm", "middle")

    # ---- rear view (seen from the printer side: x mirrored)
    rx0 = 605
    RX_ = lambda x: rx0 - s * x
    sh.rect(RX_(xo), Y(yo), s * 2 * xo, s * 2 * yo, "o", f'fill="{PETG}"')
    sh.rect(RX_(xo - MBT), Y(yo - MBT), s * 2 * (xo - MBT), s * 2 * (yo - MBT), "o2", 'fill="#3a3d43"')
    sh.rect(RX_(BL / 2), Y(BY1), s * BL, s * BH, "o2", 'fill="#9da2aa"')
    for (mx, my, o) in MAGNETS:
        w, h = (PL, PW) if o == "h" else (PW, PL)
        sh.rect(RX_(mx + w / 2), Y(my + h / 2), s * w, s * h, extra='fill="#d7dde3" stroke="#111" stroke-width=".6"')
    sh.line(RX_(0), Y(yo + 14), RX_(0), Y(-yo - 14), "cl"); sh.line(RX_(xo + 14), Y(0), RX_(-xo - 14), Y(0), "cl")
    xs = sorted(v for v in MAG_X if v > 0)
    sh.dim_h(RX_(xs[0]), RX_(xs[1]), Y(yo) - 14, f"{xs[1]-xs[0]:.1f}")
    sh.dim_h(RX_(0), RX_(xs[0]), Y(yo) - 30, f"{xs[0]:g}")
    sh.dim_h(RX_(xs[-1]), RX_(xo), Y(yo) - 30, f"{xo - xs[-1]:g}")
    ys = sorted(v for v in MAG_Y if v > 0)
    sh.dim_v(Y(ys[1]), Y(ys[0]), RX_(-xo) + 16, f"{ys[1]-ys[0]:.1f}")
    sh.text(rx0, Y(-yo) + 44, "REAR (contact face, seen from printer)", "lab", "middle", 'style="font-weight:700"')
    sh.text(rx0, Y(-yo) + 60, f"{len(MAGNETS)} slots {PL:g} × {PW:g} × {PD:g} deep, band {MBT:g} wide", "sm", "middle")

    # ---- section B-B at x = bx (z right, y up)
    bz0 = 840
    BZ = lambda z: bz0 + s * z
    prof = wall_profile()
    for sgn in (1, -1):
        sh.poly([(BZ(z), Y(sgn * (yo - n))) for n, z in prof], "hatch")
        sh.rect(BZ(MR), Y(sgn * (yo - N_MAG) + PW / 2), s * MH, s * PW, "mag")
    sh.rect(BZ(ZW0), Y(WIN_H / 2), s * WT, s * WIN_H, "acr")
    sh.poly([(BZ(z), Y(-yo + n)) for n, z in rail_section()], "petgs")
    sh.rect(BZ(BZ0), Y(BY1), s * BD, s * BH, "o", 'fill="#c9ccd1"')
    sh.rect(BZ(BZ0 + BW), Y(BY1), s * (BD - 2 * BW), s * (BH - BB), "o2", 'fill="#f7f4ec"')
    sh.rect(BZ(SPZ0), Y(SPY + SPR), s * SPW, s * SPD, "ph")
    sh.rect(BZ(-6), Y(yo + 6), 6, s * 2 * yo + 12, "steelh")
    sh.text(BZ(ZT / 2), Y(-yo) + 44, "SECTION B-B", "lab", "middle", 'style="font-weight:700"')
    sh.dim_h(BZ(0), BZ(ZT), Y(yo) - 26, f"{ZT:g}", Y(yo))
    sh.dim_v(Y(BY1), Y(SPY - SPR), BZ(ZT) + 20, f"{(SPY - SPR) - BY1:.0f} clr")
    sh.dim_h(BZ(SPZ1), BZ(ZW0), Y(SPY), f"{ZW0 - SPZ1:.0f}")

    # ---- section A-A at y = GY (x right, z up)
    k = 0.9
    ax0, az0 = 1195, 230
    AX = lambda x: ax0 + k * x
    AZ = lambda z: az0 - k * z
    for sgn in (1, -1):
        sh.poly([(AX(sgn * (xo - n)), AZ(z)) for n, z in prof], "hatch")
        sh.poly([(AX(sgn * (xo - n)), AZ(z)) for n, z in grip_bump()], "hatch")
        sh.poly([(AX(sgn * (xo - n)), AZ(z)) for n, z in grip_pocket()], extra='fill="#fff" stroke="#1b1d21" stroke-width="1"')
    sh.rect(AX(-WIN_W / 2), AZ(ZW1), k * WIN_W, k * WT, "acr")
    hw = math.sqrt(max(SPR ** 2 - (GY - SPY) ** 2, 0))
    sh.rect(AX(-hw), AZ(SPZ1), k * 2 * hw, k * SPW, "ph")
    sh.rect(AX(-xo - 6), AZ(0), k * (2 * xo + 12), 6, "steelh")
    sh.text(ax0, AZ(0) + 26, "SECTION A-A (through finger pulls)", "lab", "middle", 'style="font-weight:700"')
    sh.dim_h(AX(-(xo - GB)), AX(-hw), AZ(SPZ1) - 6, f"{(xo - GB) - hw:.0f} clr")

    # ---- top view
    tx0, tz0 = 1195, 330
    TX = lambda x: tx0 + k * x
    TZ = lambda z: tz0 + k * z
    sh.rect(TX(-xo), TZ(0), k * 2 * xo, k * ZT, "o", f'fill="{PETG_L}"')
    sh.line(TX(0), TZ(-8), TX(0), TZ(ZT + 8), "cl")
    sh.rect(TX(-xo - 6), TZ(-6), k * (2 * xo + 12), 6, "steelh")
    sh.text(tx0, TZ(ZT) + 26, "TOP (printer side up)", "lab", "middle", 'style="font-weight:700"')
    notes = [f"Wall {T:g} mm; rear band {MBT:g} × {MBH:g} mm for the magnets; front band {FBT:g} × {FBH:g} mm for the groove",
             f"Groove {GW:g} wide, bottom {GBS:g} mm from the outside; 45° roof grows from the skin; window seats against the {LT:g} mm lip",
             f"Window {WIN_W:g} × {WIN_H:g} × {WT:g}: {WEC:g} mm edge gap; undersize and shifted, its edge still sits {FBT - N_EDGE_MAX:g} mm inside the band",
             f"Interior {IW} × {IH} × {ID} mm (steel face to back of window); spool position VERIFY"]
    for i, n in enumerate(notes):
        sh.text(60, 780 + i * 20, "• " + n, "lab")
    return sh.render("02-orthographic.svg")


# ================================================================ 03 details
def sheet_details():
    sh = Sheet(1400, 1000, "Concept 03 — Construction details (v2)",
               "Enlarged sections. Nothing is screwed: magnets, window and seams are bonded with clear two-part epoxy, all out of sight.",
               "PCO-FC-03")

    def box(x, y, w, h, title):
        sh.rect(x, y, w, h, "o2", 'fill="#fff" stroke="#bbb"')
        sh.text(x + 12, y + 22, title, "lab", extra='style="font-weight:700"')

    # A — magnet slot in the wall end (scale 16)
    s = 16.0
    box(40, 90, 420, 360, "A  Magnet slot in the wall end  (16:1)")
    ox, oy = 110, 390
    N = lambda n: ox + s * n
    Zz = lambda z: oy - s * z
    sh.rect(N(-1.5), Zz(0), s * 9, s * 1.0, "steelh")
    prof = [(0, 0), (0, 15), (T, 15), (T, MBT_Z), (MBT, MBH), (MBT, 0)]
    sh.poly([(N(a), Zz(b)) for a, b in prof], "hatch")
    pn0 = N_MAG - PW / 2
    sh.rect(N(pn0), Zz(PD), s * PW, s * PD, "epx")
    sh.rect(N(N_MAG - MW / 2), Zz(MR + MH), s * MW, s * MH, "mag")
    sh.text(N(N_MAG), Zz(MR + MH / 2) + 4, "N", "sm", "middle")
    sh.leader(N(N_MAG + .6), Zz(MR + 1.2), N(9), Zz(8), f"{ML:g}×{MW:g}×{MH:g} N52 bar, pole face down")
    sh.leader(N(pn0 + .1), Zz(PD - .05), N(9), Zz(6), "epoxy behind; set flush on a steel bar")
    sh.leader(N(MBT - .3), Zz(MBH + .5), N(9), Zz(10.5), f"band {MBT:g} wide, 45° step: no support")
    sh.leader(N(1.5), Zz(12), N(9), Zz(13), f"plain wall {T:g}")
    sh.dim_h(N(0), N(MBT), Zz(0) + 34, f"{MBT:g}")
    sh.dim_h(N(pn0), N(pn0 + PW), Zz(PD) - 12, f"{PW:g}")
    sh.dim_v(Zz(PD), Zz(0), N(-1.5) - 6, f"{PD:g}")
    sh.text(56, 436, f"Slot {PL:g} long along the wall; {len(MAGNETS)} slots. Pole face (marked) flush with the wall end.", "sm")

    # B — hidden window groove (scale 8)
    s = 8.0
    box(500, 90, 420, 360, "B  Hidden window groove  (8:1)")
    ox, oy = 560, 420
    N = lambda n: ox + s * n
    z_lo = ZT - 30
    Zz = lambda z: oy - s * (z - z_lo)
    poly = [(0, z_lo)] + [q for q in wall_profile()[1:] if q[1] >= z_lo] + [(T, z_lo)]
    sh.poly([(N(a), Zz(b)) for a, b in poly], "hatch")
    sh.rect(N(GBS), Zz(ZW1), s * (N_WIN - GBS), s * WT, "epx")
    sh.rect(N(N_WIN), Zz(ZW1), s * 36, s * WT, "acr")
    ne, nr = sightline(P["view_angle_deg"], WT)
    v = P["view_angle_deg"]
    sh.path(f"M{N(N_LIP + 10):.1f},{Zz(ZL0 + 10):.1f} L{N(N_LIP):.1f},{Zz(ZL0):.1f} L{N(ne):.1f},{Zz(ZW0):.1f} L{N(nr):.1f},{Zz(ZG0 + GBS - nr):.1f}",
            extra='fill="none" stroke="#c2185b" stroke-width="1.2" stroke-dasharray="5 3"')
    sh.text(N(N_LIP + 10.5), Zz(ZL0 + 10) + 4, f"{v:g}° sight line (refracted): misses the glue", "sm", extra='fill="#c2185b"')
    sh.leader(N(20), Zz(ZW0 + 1.5), N(24), Zz(ZW0 - 4), f"{WT:g} mm cast acrylic,\nedge {N_WIN:g} mm from outside")
    sh.leader(N(GBS + .5), Zz(ZW0 + 1), N(24), Zz(ZG0 - 8), "epoxy dabs on the groove bottom,\nplaced before the corners close")
    sh.leader(N(CB_N), Zz(ZL0 + CB_D / 2), N(24), Zz(ZT + 0.6), f"capillary break {CB_W:g} × {CB_D:g}:\nglue stops here")
    sh.leader(N(N_LIP - 1), Zz(ZT - 1), N(24), Zz(ZT + 3.0), f"rim {N_LIP:g} mm, lip {LT:g} thick")
    sh.leader(N((GBS + FBT) / 2 + .3), Zz((ROOF_LOW + ZG0) / 2 - .3), N(24), Zz(ZFB - 9), "45° roof grows from the skin:\nprints face-down, no support")
    sh.dim_h(N(0), N(N_LIP), Zz(ZT) - 20, f"{N_LIP:g}")
    sh.dim_v(Zz(ZG1), Zz(ZG0), N(GBS) - 10, f"{GW:g}")
    sh.text(516, 436, "Window: held between the lip and the 45° wedge; dabs stop it rattling.", "sm")

    # C — finger pull (scale 3.2)
    s3 = 3.2
    box(960, 90, 400, 360, "C  Finger pull section  (3.2:1)")
    ox, oy = 1130, 390
    N = lambda n: ox + s3 * n
    Zz = lambda z: oy - s3 * (z - 22)
    wall = [(0, 22), (0, gz0), (GD, gz0 + GD), (GD, gz1 + GD), (0, gz1), (0, 95), (T, 95)] + \
           [grip_bump()[3], grip_bump()[2], grip_bump()[1], grip_bump()[0]] + [(T, 22)]
    sh.poly([(N(a), Zz(b)) for a, b in wall], "hatch")
    sh.text(N(-4), Zz(22) + 4, "outside", "sm", "end"); sh.text(N(GB + 4), Zz(32), "inside", "sm")
    sh.line(N(-26), Zz(gz0 + GH / 2), N(-26), Zz(gz0 + GH / 2 + 30), extra=f'stroke="{INK}" stroke-width="2" marker-end="url(#ak)"')
    sh.text(N(-29), Zz(gz0 + GH / 2 + 30) - 6, "pull", "lab", "end")
    sh.leader(N(GD - 3), Zz(gz1 + GD - 2), N(GB + 8), Zz(gz1 + GD + 16), "45° undercut hook")
    sh.leader(N(GB), Zz(gz0 + GD + 10), N(GB + 8), Zz(gz0 + 20), "closed back:\ncover stays sealed")
    sh.dim_v(Zz(gz1), Zz(gz0), N(-12), f"{GH:g}")
    sh.dim_h(N(0), N(GD), Zz(gz0) + 18, f"{GD:g}")
    sh.text(976, 436, "Front face down: both bump faces grow from the wall at 45°.", "sm")

    # D — basket (scale 2.1)
    s4 = 2.1
    box(40, 480, 640, 360, "D  Desiccant basket on dovetail rails  (2.1:1, section at mid-depth)")
    ox, oy = 360, 720
    X = lambda x: ox + s4 * x
    Yy = lambda y: oy - s4 * (y + yi)
    sh.rect(X(-130), Yy(-yi), s4 * 260, s4 * T, "hatch")
    sh.rect(X(-BL / 2), Yy(BY1), s4 * BL, s4 * BH, "o", 'fill="#c9ccd1"')
    sh.rect(X(-BL / 2 + BW), Yy(BY1), s4 * (BL - 2 * BW), s4 * (BH - BB), "o2", 'fill="#fff"')
    for rx in (-RX, RX):
        hb = BY0 - (-yi)
        wb, wt = rail_width(hb) / 2 + RC, RW1 / 2 + RC
        slot = [(rx - wb, BY0), (rx + wb, BY0), (rx + wt, -yi + RAIL_H), (rx - wt, -yi + RAIL_H)]
        sh.poly([(X(a), Yy(b)) for a, b in slot], extra='fill="#fff" stroke="#1b1d21" stroke-width=".8"')
        tail = [(rx - RW0 / 2, -yi), (rx + RW0 / 2, -yi), (rx + RW1 / 2, -yi + RAIL_H), (rx - RW1 / 2, -yi + RAIL_H)]
        sh.poly([(X(a), Yy(b)) for a, b in tail], "petg")
    for i in range(8):
        cx = -BL / 2 + 16 + i * 21
        y0 = BY0 + BB + (i % 2) * 6
        sh.rect(X(cx - 8), Yy(y0 + 12), s4 * 16, s4 * 12, "o2", 'fill="#f7f4ec" rx="4"')
        sh.circle(X(cx), Yy(y0 + 6), 3, extra='fill="#f39a1e" stroke="none"')
    sh.leader(X(RX + 4), Yy(-yi + RAIL_H + 1), X(RX) - 10, 600, f"end stop on each rail, each with\na magnet pair: {2 * pair_force_N(BMG):.1f} N in total")
    sh.dim_h(X(-BL / 2), X(BL / 2), Yy(BY1) - 14, f"{BL:g}")
    sh.dim_v(Yy(BY1), Yy(BY0), X(BL / 2) + 24, f"{BH:g}")
    sh.leader(X(RX), Yy(-yi + 2), X(RX) + 30, 770, "printed dovetail rail on the floor")
    sh.leader(X(-RX), Yy(BY0 + 1.5), X(-RX) - 30, 770, "matching slot in basket base", "end")
    sh.leader(X(-BL / 2 + 1), Yy(BY1 - 4), 90, 560, "open top, slotted front/back walls")
    sh.leader(X(26), Yy(BY0 + 14), X(26) + 60, 560, "10 g silica gel packs (≈ 8–10)")
    sh.text(56, 800, f"Slides in from the printer side over the {MBT - T:g} mm band step to an end stop; magnets in the stops hold it.", "sm")
    sh.text(56, 818, f"Basket {BL:g} × {BD:g} × {BH:g} mm holds ≈ {int((BL-2*BW)*(BD-2*BW)*(BH-BB)/1000)} cm³ of packs.", "sm")

    # E — seam tongue and groove (scale 9, plan view across the wall)
    s5 = 9.0
    box(720, 480, 640, 360, "E  Seam between corner parts  (9:1, section through the wall)")
    ox, oy = 1040, 680
    X = lambda x: ox + s5 * x
    Yy = lambda n: oy - s5 * (n - T / 2) * 3
    tg, td = P["seam_tongue"], P["seam_tongue_depth"]
    wpx = 3 * s5 * T
    sh.rect(X(-30), oy - wpx / 2, s5 * 30, wpx, "hatch")
    sh.rect(X(0), oy - wpx / 2, s5 * 30, wpx, "petgs")
    sh.rect(X(0), oy - 3 * s5 * tg / 2, s5 * td, 3 * s5 * tg, "petg")
    sh.rect(X(td), oy - 3 * s5 * (tg + .2) / 2, s5 * .3, 3 * s5 * (tg + .2), "epx")
    sh.text(X(-28), oy - wpx / 2 - 8, "corner part 1 (tongue)", "sm")
    sh.text(X(2), oy - wpx / 2 - 8, "corner part 2 (groove)", "sm")
    sh.text(X(-28), oy + wpx / 2 + 16, "outside", "sm"); sh.text(X(-28), oy - wpx / 2 - 24, "inside", "sm")
    sh.leader(X(td / 2), oy, X(8), oy + 70, f"tongue {tg:g} × {td:g} mm, ends {P['seam_tongue_stop_below_groove']:g} mm\nshort of the groove; epoxy on\nthe whole seam face")
    sh.leader(X(0), oy + wpx / 2 - 2, X(-12), oy + 90, "hairline seam outside; wipe squeeze-out", "end")
    sh.text(736, 818, f"Shown 3× exaggerated across the {T:g} mm wall. The captured window ties all four seams.", "sm")
    return sh.render("03-construction-details.svg")


# ================================================================ 04 print plan
def corner_dims():
    tg = P["seam_tongue_depth"]
    lx, ly = xo + tg, yo + tg
    w_flat = N_LIP          # width on the bed (front face down: the rim)
    w_max = max(GB, T + RAIL_H + RS_H)   # widest point (finger-pull bump or rail stop)
    return lx, ly, w_flat, w_max


def sheet_print():
    sh = Sheet(1400, 1000, "Concept 04 — Print plan (CORE One bed 250 × 220 × 270)",
               f"Four corner parts, two per plate, FRONT FACE DOWN so the visible rim gets the smooth sheet finish. {ZT:g} mm tall, no supports.",
               "PCO-FC-04")
    s = 1.55
    bx, by = P["bed_x"], P["bed_y"]
    lx, ly, wf, wm = corner_dims()

    def L_pts(top):
        w2 = wm if top else wf
        return [(0, 0), (lx, 0), (lx, wf), (w2, wf), (w2, ly), (0, ly)]

    def plate(ox, oy, label, pieces):
        sh.rect(ox, oy, s * bx, s * by, "o", 'fill="#eef0f2"')
        sh.text(ox, oy - 10, label, "lab", extra='style="font-weight:700"')
        for rot, name, top in pieces:
            pts = L_pts(top)
            pts = [(bx - 6 - x, by - 6 - y) for x, y in pts] if rot else [(x + 6, y + 6) for x, y in pts]
            sh.poly([(ox + s * x, oy + s * y) for x, y in pts], "petg", 'fill-opacity=".9"')
            tx, ty = (pts[0][0] + 70, pts[0][1] + 60) if not rot else (pts[0][0] - 70, pts[0][1] - 60)
            sh.text(ox + s * tx, oy + s * ty, name, "lab", "middle", 'style="font-weight:600"')

    plate(60, 140, "Plate 1 — corners TL + BR", [(False, "TL (grip)", True), (True, "BR (rails)", False)])
    plate(500, 140, "Plate 2 — corners TR + BL", [(False, "BL (rails)", False), (True, "TR (grip)", True)])
    ox, oy = 940, 140
    sh.rect(ox, oy, s * bx, s * by, "o", 'fill="#eef0f2"')
    sh.text(ox, oy - 10, "Plate 3 — basket, magnet coupons", "lab", extra='style="font-weight:700"')
    sh.rect(ox + s * 10, oy + s * 10, s * BL, s * BD, "o", 'fill="#c9ccd1"')
    sh.text(ox + s * (10 + BL / 2), oy + s * (10 + BD / 2) + 4, f"basket {BL:g}×{BD:g}×{BH:g}", "lab", "middle")
    for i in range(2):
        sh.rect(ox + s * (12 + i * 45), oy + s * 100, s * 36, s * 18, "o2", f'fill="{PETG}" fill-opacity=".6"')
    sh.text(ox + s * 10, oy + s * 136, "2 coupons: a 36 mm wall stub with 2 slots each", "lab")
    notes = [
        f"Each corner is an L, {lx:g} × {ly:g} mm, {ZT:g} mm tall; the rim ({wf:g} mm) is the first layer.",
        "Front face down: the face you see gets the sheet finish; magnet slots open upward (plain pockets).",
        "Every down-facing face is ≥45° (groove roof, band steps, finger-pull bump, rail stop): a layer scan checks it.",
        "Top corners carry the finger pulls, bottom corners the basket rails; seams carry tongue or groove.",
        f"PETG: walls are {T:g} mm (≈7 lines of 0.45 mm), 0.2 mm layers; iron the top (contact) face if your profile allows.",
        "Print a coupon first, glue 2 magnets in, and check pull-off AND sliding on the printer before the big parts.",
    ]
    for i, n in enumerate(notes):
        sh.text(60, 560 + i * 24, "• " + n, "lab")
    sh.text(60, 560 + len(notes) * 24 + 20, f"Estimated PETG: ≈ {petg_grams()*1.1:.0f} g including 10 % for infill/brims (all plates).",
            "lab", extra='style="font-weight:700"')
    return sh.render("04-print-plan.svg")


# ================================================================ 05 installed
def sheet_installed():
    sh = Sheet(1400, 1000, "Concept 05 — Installed on the CORE One (v2)",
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
    sh.rect(X(cxd - xo), Y(cyh + yo), s * 2 * xo, s * 2 * yo, "o", f'fill="{PETG}"')
    sh.rect(X(cxd - AP_W / 2), Y(cyh + AP_H / 2), s * AP_W, s * AP_H, "acr")
    sh.circle(X(hub_d), Y(hub_h), s * SPR, "ph"); sh.circle(X(hub_d), Y(hub_h), 4, extra=f'fill="{INK}"')
    sh.dim_h(X(0), X(pd), Y(ph) - 24, f"{pd} depth (VERIFY)", Y(ph))
    sh.dim_v(Y(ph), Y(0), X(0) - 26, f"{ph} height (VERIFY)", X(0))
    sh.dim_h(X(cxd - xo), X(cxd + xo), Y(cyh - yo) + 22, f"cover {2*xo:g}")
    sh.leader(X(hub_d) + 4, Y(hub_h) - 4, X(pd) + 40, Y(hub_h) + 60, "spool hub — cover centre sits")
    sh.text(X(pd) + 44, Y(hub_h) + 80, f"{SPY} mm below it (VERIFY position)", "lab")
    sh.leader(X(cxd + xo - 2), Y(cyh + yo - 2), X(pd) + 40, Y(cyh + yo) - 30, f"{MBT:g} mm wall end on flat steel")
    sh.text(X(pd / 2), Y(0) + 26, "SIDE ELEVATION (right side)", "lab", "middle", 'style="font-weight:700"')
    ox2, oy2 = 890, 190
    k = 0.8
    PX = lambda x: ox2 + k * x
    PY = lambda y: oy2 + k * y
    sh.rect(PX(0), PY(0), k * pw, k * pd, "o", 'fill="url(#steelg)" rx="8"')
    sh.text(PX(pw / 2), PY(pd) + 18, "front", "sm", "middle")
    sh.rect(PX(pw), PY(pd - (cxd + xo)), k * ZT, k * 2 * xo, "petg")
    sh.rect(PX(pw + ZW0), PY(pd - (cxd + xo) + N_WIN), k * WT, k * WIN_W, "acr")
    sh.dim_h(PX(0), PX(pw), PY(0) - 20, f"{pw}", PY(0))
    sh.dim_h(PX(pw), PX(pw + ZT), PY(pd - (cxd + xo)) - 14, f"+{ZT:g}")
    sh.text(PX(pw / 2), PY(0) - 46, "PLAN", "lab", "middle", 'style="font-weight:700"')
    a1, a2 = (PX(pw + ZT + 8), PY(pd / 2)), (PX(pw + ZT + 70), PY(pd / 2))
    sh.line(*a1, *a2, extra=f'stroke="{INK}" stroke-width="2.2" marker-end="url(#ak)"')
    sh.text(a2[0] - 50, a2[1] - 10, "pull off", "lab")
    sh.text(PX(0), PY(pd) + 48, f"Width with cover ≈ {pw + ZT:.0f} mm (flat side, worst case).", "lab")
    checks = ["Measure before CAD freeze:",
              f"1. Is a {2*xo:g} × {2*yo:g} band of flat steel free of screws/vents?",
              "2. Spool hub position (from front edge, floor).",
              "3. How far a full spool stands proud (depth).",
              "4. PTFE inlet inside footprint, or notch?",
              "5. Steel thickness/coating (coupon test).",
              "6. Door and lid swing clearance."]
    for i, c in enumerate(checks):
        sh.text(890, 690 + i * 24, c, "lab", extra='style="font-weight:700"' if i == 0 else "")
    return sh.render("05-installed.svg")


# ---------------------------------------------------------------- estimates
def poly_area(pts):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2


def basket_petg_g():
    return ((2 * BL * BH + 2 * BD * BH) * BW + (BL - 2 * BW) * (BD - 2 * BW) * BB * 0.7) / 1000 * P["petg_density"]


def petg_volume_mm3(coupons=True):
    perim = 2 * (2 * xo + 2 * yo) - 4 * FBT       # rough centreline-ish perimeter
    walls = poly_area(wall_profile()) * perim
    pockets = len(MAGNETS) * PL * PW * PD
    grips = 2 * (poly_area(grip_bump()) * (GL + 4) - (GD - T) * GH * GL)
    rails = 2 * 8 * poly_area(rail_section())
    basket = (2 * BL * BH + 2 * BD * BH) * BW + (BL - 2 * BW) * (BD - 2 * BW) * BB * 0.7
    coupons = 2 * 36 * 18 * MBT if coupons else 0   # 2 test coupons (cad: magnet_coupon.stl)
    return walls - pockets + grips + rails + basket + coupons


def petg_grams(coupons=True):
    return petg_volume_mm3(coupons) / 1000 * P["petg_density"]


# ---------------------------------------------------------------- dimensional checks
def check():
    res = []

    def chk(name, value, op, limit, unit="mm"):
        ok = value >= limit if op == ">=" else value <= limit
        res.append({"check": name, "value": round(value, 2), "rule": f"{op} {limit}", "unit": unit, "ok": ok})

    # -- window retention and fit
    chk("window +1 mm still fits between groove bottoms (total gap)", 2 * GB_X - (WIN_W + TOL_W), ">=", 0.5)
    chk("window -1 mm, shifted to one side: far edge inside the band (retained)", FBT - N_EDGE_MAX, ">=", 2.0)
    chk("window -1 mm, shifted: far edge still behind the lip", N_LIP - N_EDGE_MAX, ">=", 3.0)
    chk("window fits lip-to-roof at the groove-bottom corner (nominal)", GW - WT, ">=", 0.5)
    chk("thick window (+tol) fits lip-to-roof at the groove-bottom corner", GW - (WT + TOL_T), ">=", 0.2)
    chk("smallest window can't fall inward past the band (overlap per side)", ((WIN_W - TOL_W) - 2 * (xo - FBT)) / 2, ">=", 2.0)
    chk("front band continues below groove roof", ROOF_LOW - ZFB, ">=", 1.0)
    # -- glue hidden from outside
    v = P["view_angle_deg"]
    ne_min = min(sightline(v, t)[0] for t in (WT - TOL_T, WT, WT + TOL_T))
    nr_min = min(sightline(v, t)[1] for t in (WT - TOL_T, WT, WT + TOL_T))
    chk(f"glue on window back face hidden at {v:g}° (worst edge)", ne_min - (N_EDGE_MAX + GLUE), ">=", 0.5)
    chk(f"dab squeeze-out on the roof corner hidden at {v:g}°", nr_min - (GBS + GLUE), ">=", 0.5)
    chk("seam tongue stops short of the groove skin", ZG0 - TZ_END, ">=", 0.5)
    chk("capillary break beyond worst-case window edge", CB0 - N_EDGE_MAX, ">=", 0.5)
    chk("capillary break hidden behind the rim", N_LIP - CB1, ">=", 1.0)
    # -- magnets
    chk("magnet clear of seam tongue/groove (gap)", min(abs(x) for x in MAG_X) - PL / 2 - (TD + 0.2), ">=", 3.0)
    chk("magnet clear of corner band (top/bottom walls)", (xo - MBT) - (max(MAG_X) + PL / 2), ">=", 3.0)
    chk("magnet clear of corner band (side walls)", (yo - MBT) - (max(MAG_Y) + PL / 2), ">=", 3.0)
    chk("pocket wall each side (input)", (MBT - PW) / 2, ">=", 1.0)
    chk("pocket floor (input)", MBH - PD, ">=", 1.2)
    chk("stop-magnet pocket: skin to the stop top", (RAIL_H + RS_H) - (BMH + PW / 2), ">=", 0.5)
    chk("stop-magnet pocket: above the rail top", (BMH - PW / 2) - RAIL_H, ">=", 0.4)
    chk("stop-magnet pocket: back skin", RS_L - PD, ">=", 0.8)
    chk("basket magnet clear of the slot ceiling", (BMH - PW / 2) - RAIL_H, ">=", 0.4)
    chk("basket magnet below the basket floor (skin)", (BY0 + BB) - (-yi + BMH + PW / 2), ">=", 0.8)
    chk("stop below the basket floor top", (BY0 + BB) - (-yi + RAIL_H + RS_H), ">=", 0.3)
    basket_kg = basket_petg_g() / 1000 + P["basket_desiccant_kg"]
    chk("stop magnets hold basket, open side straight down", 2 * pair_force_N(BMG) / (basket_kg * 9.81), ">=", 1.5, "×")
    chk("basket pull-out force (by hand)", 2 * pair_force_N(BMG) / 9.81, "<=", 1.0, "kgf")
    if P["ptfe_notch"]:
        nx, nw = P["ptfe_notch"]["x"], P["ptfe_notch"]["width"]
        chk("optional PTFE notch site clear of magnets", min(abs(abs(nx) - abs(m)) for m in MAG_X) - nw / 2 - PL / 2, ">=", 3.0)
    # -- grips, spool, basket
    chk("grip pocket above rear band", gz0 - MBT_Z, ">=", 5.0)
    hw_dy = min(abs(SPY - (GY - GL / 2)), abs(SPY - (GY + GL / 2))) if not (GY - GL / 2 <= SPY <= GY + GL / 2) else 0
    chk("spool to finger-pull bump", math.hypot(xo - GB, hw_dy) - SPR, ">=", 10.0)
    chk("spool to side walls", xi - SPR, ">=", 15.0)
    chk("spool to ceiling", yi - (SPY + SPR), ">=", 15.0)
    chk("spool to basket top", (SPY - SPR) - BY1, ">=", 10.0)
    chk("spool front to window back", ZW0 - SPZ1, ">=", 10.0)
    chk("basket slides over rear band step", BY0 - (-yi + MBT - T), ">=", 0.5)
    chk("slot flank clearance (input)", (rail_width(BY0 + yi) / 2 + RC) - rail_width(BY0 + yi) / 2, ">=", 0.15)
    chk("dovetail undercut retains the basket (per side)", RW1 / 2 - (rail_width(BY0 + yi) / 2 + RC), ">=", 0.5)
    chk("rail engagement in basket base", (-yi + RAIL_H) - BY0, ">=", 1.5)
    chk("rail top below basket floor", (BY0 + BB) - (-yi + RAIL_H), ">=", 1.0)
    chk("end stop engages basket front wall", (-yi + RAIL_H + RS_H) - BY0, ">=", 3.0)
    chk("rails start past rear band", RAIL_Z0 - MBT_Z, ">=", 0.5)
    # -- printability, front face down: layer scan of every distinct wall section
    wall = wall_profile()
    sections = {"plain wall": ([wall], []), "finger-pull section": ([wall, grip_bump()], [grip_pocket()]),
                "floor at rail and stop magnet": ([wall, rail_section()], [stop_magnet_pocket()])}
    scan = {}
    for name, (add, cut) in sections.items():
        isl, ovh = layer_scan(add, cut)
        scan[name] = {"islands": isl, "overhang_beyond_45deg_mm": ovh}
        chk(f"no islands printing face-down: {name}", -isl, ">=", 0, "count")
        chk(f"no overhang beyond 45°: {name}", ovh, "<=", 0.0)
    lx, ly, wf, wm = corner_dims()
    chk("corner length + bump on bed X", lx + wm + 12, "<=", P["bed_x"])
    chk("corner height + bump on bed Y", ly + wm + 12, "<=", P["bed_y"])
    chk("print height", ZT, "<=", P["bed_z"])
    chk("basket on bed", BL + 20, "<=", P["bed_x"])
    chk("cover width vs printer depth margin", P["printer"]["depth"] - 2 * xo, ">=", 40)
    chk("cover height vs printer height margin", P["printer"]["height"] - 2 * yo, ">=", 40)
    pull = len(MAGNETS) * P["magnet_pull_rated_kg"] * P["magnet_derate"]
    n_mag = len(MAGNETS) + 4
    mass = (petg_grams(coupons=False) / 1000 + WIN_W * WIN_H * WT / 1e6 * P["acrylic_density"] + P["basket_desiccant_kg"]
            + n_mag * ML * MW * MH / 1e6 * P["magnet_density"] + P["epoxy_kg"])
    chk("estimated pull-off", pull, ">=", 6.0, "kgf")
    chk(f"sliding ({P['magnet_friction']:.0%} of pull) / cover mass", P["magnet_friction"] * pull / mass, ">=", 1.5, "×")
    derived = {
        "outside_mm": [2 * xo, 2 * yo, ZT], "interior_mm": [IW, IH, ID], "aperture_mm": [AP_W, AP_H],
        "window_mm": [WIN_W, WIN_H, WT], "window_order_note": "cast acrylic, ±1 mm cut tolerance is covered",
        "rim_width_mm": N_LIP, "groove": {"width": GW, "bottom_from_outside": GBS, "z": [ZG0, ZG1], "roof_meets_band_z": ROOF_LOW,
                                          "capillary_break_n": [CB0, CB1], "window_edge_n_worst": N_EDGE_MAX},
        "sightline": {f"{a}deg": {"back_face_n": round(sightline(a, WT)[0], 2), "roof_n": round(sightline(a, WT)[1], 2)} for a in (30, 45, 60)},
        "front_band": {"thickness": FBT, "z": [ZFB, ZT]}, "rear_band": {"thickness": MBT, "height": MBH, "step_top_z": MBT_Z},
        "magnet": {"size": [ML, MW, MH], "pocket": [PL, PW, PD], "count": len(MAGNETS),
                   "x_positions_top_bottom": [round(v, 2) for v in MAG_X], "y_positions_sides": [round(v, 2) for v in MAG_Y],
                   "centre_from_outside": N_MAG},
        "grip": {"length": GL, "mouth": GH, "depth": GD, "z_mouth": [gz0, gz1], "y": [GY - GL / 2, GY + GL / 2]},
        "basket": {"size": [BL, BD, BH], "underside_y": BY0, "z": [BZ0, BZ0 + BD]},
        "rails": {"x": [-RX, RX], "z": [RAIL_Z0, RAIL_Z1], "height": RAIL_H, "stop": {"z": [RAIL_Z1, RAIL_Z1 + RS_L], "height": RAIL_H + RS_H, "chamfer_to_z": RAIL_END}},
        "basket_magnets": {"count": 4, "where": "2 in the rail stops (flush), 2 in the basket front face (recessed)", "gap_mm": BMG,
                           "pull_N_total": round(2 * pair_force_N(BMG), 2), "centre_above_floor": BMH},
        "seam_tongue": {"size": [TG, TD], "z": [0, TZ_END]},
        "layer_scan": scan,
        "corner_part_mm": [lx, ly, ZT], "petg_g_est": round(petg_grams()), "acrylic_g_est": round(WIN_W * WIN_H * WT / 1000 * P["acrylic_density"]),
        "pull_off_kgf_est": round(pull, 1), "cover_mass_kg_est": round(mass, 2),
        "checks": res,
    }
    def rnd(v):
        if isinstance(v, float):
            return round(v, 3)
        if isinstance(v, list):
            return [rnd(x) for x in v]
        if isinstance(v, dict):
            return {k: rnd(x) for k, x in v.items()}
        return v
    (ROOT / "design" / "derived_dimensions.json").write_text(json.dumps(rnd(derived), indent=2) + "\n")
    return res, derived


def main():
    res, derived = check()
    files = [sheet_iso(), sheet_ortho(), sheet_details(), sheet_print(), sheet_installed()]
    print("wrote:", ", ".join(files))
    bad = [r for r in res if not r["ok"]]
    for r in res:
        print(f"  [{'ok' if r['ok'] else 'FAIL'}] {r['check']}: {r['value']} {r['unit']} ({r['rule']})")
    print(f"outside {derived['outside_mm']}, window {derived['window_mm']}, magnets {derived['magnet']['count']}, "
          f"pull ~{derived['pull_off_kgf_est']} kgf, PETG ~{derived['petg_g_est']} g, mass ~{derived['cover_mass_kg_est']} kg")
    if bad:
        print(f"{len(bad)} check(s) FAILED", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
