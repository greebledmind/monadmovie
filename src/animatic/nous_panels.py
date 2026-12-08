"""First and second NOUS for the animatic: shared overlays keyed to engine time, disclosures, the gold figure, bridges."""
import math, sys
import numpy as np
import skia
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import aq
from core import *
import tl

TURNS = {a: aq.turn(a, 240) for a in (0.2, 0.3, 0.35, 0.42, 0.45)}
ETA = aq.HOME                                   # half-height / radius of the home vessel (1 = the sphere)
TILT = 0.34                                     # sine of the elevation from which the plates see the still ring
SIL = math.sqrt(ETA * ETA * (1 - TILT * TILT) + TILT * TILT)   # outline of the vessel from that viewpoint (a sphere's is a circle)
NR = RING * math.sqrt(2)                        # the plates' gold ring is the still ring, at radius / sqrt 2: this fixes the wall
_rng = np.random.default_rng(5)
SHEAF = np.clip(_rng.normal(size=36), -2.2, 2.2)
CLOUD = _rng.random((3, 34, 2))

def sect(u, w, cx, cy, RX, RY, side=1):
    return cx + side * RX * np.sqrt(u), cy - RY * w

def along(arr, pos):
    """An array sampled round one turn (241 points, the last equal to the first), read at a fractional sample position: a mark moves evenly, not sample to sample."""
    return float(np.interp(pos % 240.0, np.arange(241), arr))

def vessel(c, a, cx=CX, cy=CY, RX=NR, RY=None, ring=True, col=SILVER):
    if RY is None: RY = RX * (SIL if ring else ETA)
    oval(c, cx, cy, RX, RY, col, 0.55 * a, 1.0); oval(c, cx, cy, RX - 3, RY - 3, col, 0.22 * a, 0.8)
    if ring:
        oval(c, cx, cy, RX / math.sqrt(2), RX / math.sqrt(2) * TILT, GOLD, 0.8 * a, 1.1, dash=(4, 4))

def streamlines(c, a, phase, cx=CX, cy=CY, RX=NR, RY=None, dots=True, col=CYAN, surfaces=(0.2, 0.35, 0.45)):
    if RY is None: RY = RX * ETA
    for k in surfaces:
        u, w, v, P = TURNS[k]
        for side in (1, -1):
            x, y = sect(u, w, cx, cy, RX, RY, side)
            line(c, list(zip(x, y)), col, 0.26 * a, 0.9)
            if dots:
                for j in range(3):
                    i = ((phase / P + j / 3.0) % 1.0) * 240
                    circ(c, along(x, i), along(y, i), 1.6, col, 0.75 * a, fill=True)

def overlays(c, o, first=False):
    """Everything this revision adds to the first NOUS, keyed to engine time so both NOUS films share it."""
    a = win(o, 79.0, 89.8, 2.5)                                   # Plate V: the vessel, holding the torus
    if a > 0: vessel(c, a)
    a = win(o, 106.0, 119.6, 2.0)                                 # Plate VII: warm below, cool above
    if a > 0:
        sh = skia.GradientShader.MakeLinear([skia.Point(0, 40), skia.Point(0, 330)], [skia.Color(COOL[0], COOL[1], COOL[2], int(34 * a)), skia.Color(WARM[0], WARM[1], WARM[2], int(46 * a))])
        c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))
        b = ss(111.0, 114.0, o) * a
        if b > 0:
            vessel(c, 0.5 * b, ring=False); streamlines(c, b, (o - 111.0) * 0.55)
        m = win(o, 114.5, 119.6, 1.0)
        if m > 0:
            L = [0, 1, 2, 1][int((o - 115.0) / 1.1) % 4] if o >= 115 else 0
            jx, jy = 548.0, 288.0
            seg(c, jx - 46, jy - 26, jx, jy, CYAN, m * (0.9 if L >= 1 else 0.3), 1.3); seg(c, jx - 46, jy + 26, jx, jy, CYAN, m * (0.9 if L >= 2 else 0.3), 1.3)
            seg(c, jx, jy, jx + 50, jy, SILVER, m * 0.5, 1.3)
            circ(c, jx, jy, 2.5 + 2.2 * L, (255, 255, 255), m * (0.25 + 0.3 * L), fill=True); circ(c, jx, jy, 2.2, (255, 255, 255), m, fill=True)
    a = win(o, 122.5, 134.4, 1.5)                                 # Plate VIII: the ring, three oscillations, the sheaf
    if a > 0:
        circ(c, CX, CY, RING, CYAN, 0.2 * a, 1.0)
        seg(c, CX, CY - RING - 6, CX, CY - RING + 6, SILVER, 0.5 * a, 1.0)
        e = ss(123.5, 125.5, o) * a
        for k, (ph0, fr) in enumerate(((3.6, 0.9), (5.6, 1.35), (1.4, 2.25))):
            pts = []
            for q in np.linspace(-0.38, 0.38, 40):
                r = RING + 4.5 * math.sin(16 * q - 2 * math.pi * fr * (o - 123.5)) * math.cos(q / 0.38 * math.pi / 2) ** 2
                pts.append((CX + r * math.cos(ph0 + q), CY + r * math.sin(ph0 + q)))
            line(c, pts, CYAN, 0.7 * e, 1.1)
        p = ss(127.0, 131.0, o)
        if o >= 126.5:
            for i, z in enumerate(SHEAF):
                ang = -math.pi / 2 + 2 * math.pi * p + math.radians((3.5 + 12.0 * z)) * p
                al = a * ss(126.5, 127.2, o) * 0.85
                circ(c, CX + RING * math.cos(ang), CY + RING * math.sin(ang), 1.5, GOLD if p >= 1 else CYAN, al, fill=True)
                if p < 1: circ(c, CX + RING * math.cos(ang + math.pi), CY + RING * math.sin(ang + math.pi), 1.2, CYAN, al * 0.45, fill=True)
    a = ss(137.5, 138.5, o) * (1 - ss(148.85, 149.05, o))          # Plate IX: the copy
    if first: a = 0.0                                              # decision of 6 Dec: the first NOUS keeps the vessel and the sheaf, not the gold mark
    if a > 0:
        f = ss(148.2, 148.95, o)
        x, y = 443 + (CX - 443) * f, 94 + (CY - 94) * f
        line(c, [(x, y - 5), (x + 4, y), (x, y + 5), (x - 4, y)], GOLD, a, 1.2, close=True, fill=True)

def notate(c, s, a, y=340.0, size=15):
    if a <= 0: return
    wd = skia.Font(TF, size).measureText(s)
    rect(c, CX - wd / 2 - 10, y - size - 3, CX + wd / 2 + 10, y + 7, INK, 0.78 * a * TEXT_GAIN[0], fill=True, r=4)
    text(c, s, CX, y, size, (255, 255, 255), a, 'c')

# ---------------------------------------------------------------- disclosures (structural, then notation)
def D1(c, u, t):
    a = win(u, 0.02, 0.98, 0.08)
    cx, cy, RX = 106.0, 180.0, 64.0; RY = RX * ETA
    vessel(c, a, cx, cy, RX, RY, ring=False)
    uu, ww, vv, P = TURNS[0.3]
    i = (t / 4.0 % 1.0) * 240
    for side in (1, -1):
        x, y = sect(uu, ww, cx, cy, RX, RY, side); line(c, list(zip(x, y)), CYAN, 0.6 * a, 1.0)
    x, y = sect(uu, ww, cx, cy, RX, RY, 1); xi, yi, ui, vi = along(x, i), along(y, i), along(uu, i), along(vv, i)
    circ(c, xi, yi, 2.2, CYAN, a, fill=True)
    k = RING / 0.5
    circ(c, CX, CY, RING, SILVER, 0.7 * a, 1.0, dash=(3, 4)); circ(c, CX, CY, 0.3 * k, CYAN, 0.7 * a, 1.0)
    circ(c, CX + (ui - 0.5) * k, CY - vi * k, 2.4, CYAN, a, fill=True)
    seg(c, xi, yi, CX + (ui - 0.5) * k, CY - vi * k, SILVER, 0.18 * a, 0.8, dash=(2, 4))
    g_ = a * ss(0.3, 0.5, u)                                       # the one ring at rest: cut twice by the section, the centre of the chart
    for sd in (1, -1): circ(c, cx + sd * RX / math.sqrt(2), cy, 2.8, GOLD, g_, fill=True)
    circ(c, CX, CY, 3.2, GOLD, g_, fill=True); circ(c, CX, CY, 8.0, GOLD, 0.6 * g_, 1.0)
    notate(c, 'one mark · one ring at rest', a * ss(0.55, 0.7, u))

def D2(c, u, t):
    a = win(u, 0.02, 0.98, 0.08)
    k = RING / 0.5; aa = 0.3; cc = 0.25 - aa * aa
    uu, ww, vv, P = TURNS[0.3]
    i = (0.08 + 0.3 * ss(0.1, 0.9, u)) * 240
    ui, vi, wi = along(uu, i), along(vv, i), along(ww, i)
    px, py = CX + (ui - 0.5) * k, CY - vi * k
    u2 = cc / ui; v2 = -wi * math.sqrt(u2)
    qx, qy = CX + (u2 - 0.5) * k, CY - v2 * k
    circ(c, CX, CY, aa * k, CYAN, 0.55 * a, 1.0); seg(c, CX - RING - 20, CY, CX + RING + 20, CY, VIOLET, 0.6 * a, 1.0)
    s1 = ss(0.2, 0.45, u); s2 = ss(0.45, 0.7, u)
    seg(c, px, py, px, py + (2 * CY - 2 * py) * s1, VIOLET, 0.9 * a, 1.1, dash=(3, 3))
    mx, my = px, 2 * CY - py
    seg(c, mx, my, mx + (qx - mx) * s2, my + (qy - my) * s2, VIOLET, 0.9 * a * (s1 >= 1), 1.1, dash=(3, 3))
    circ(c, px, py, 3.0, CYAN, a, fill=True); circ(c, qx, qy, 3.0, CYAN, a * s2, fill=True); circ(c, mx, my, 2.0, VIOLET, 0.8 * a * s1, 1.0)
    notate(c, 'ι : (u, w) ↦ (c/u, −w)      ι² = 1', a * ss(0.7, 0.82, u))

def _tess():
    pts = []
    for n in range(16):
        b = [(n >> k) & 1 for k in range(4)]
        x = (b[0] - 0.5) * 2 * 60 * (1.0 if b[3] else 0.52) + (b[2] - 0.5) * 34
        y = (b[1] - 0.5) * 2 * 60 * (1.0 if b[3] else 0.52) - (b[2] - 0.5) * 26
        pts.append((CX + x, CY - 20 + y))
    return pts
TESS = _tess()
# Plate III as held at 44: its sixteen vertices, measured on the frame. Address bits: gold edge, then the two edges of the base, then the upright.
PLATE3 = [(181.5, 256.5), (373.5, 224.0), (247.4, 218.9), (342.6, 201.1), (289.6, 292.0), (439.6, 273.3), (300.1, 245.0), (382.9, 231.3),
          (202.2, 83.9), (363.8, 29.4), (253.5, 127.7), (339.8, 103.7), (293.2, 155.0), (424.2, 122.1), (301.2, 164.3), (378.2, 146.4)]

def D3(c, u, t, pts=PLATE3):
    a = win(u, 0.02, 0.98, 0.08); m = ss(0.25, 0.7, u)
    leaves = [(CX - 232.5 + 31 * n, 268.0) for n in range(16)]
    lev = [leaves]
    while len(lev[-1]) > 1:
        p_ = lev[-1]; lev.append([((p_[2 * i][0] + p_[2 * i + 1][0]) / 2, p_[2 * i][1] - 34) for i in range(len(p_) // 2)])
    e = ss(0.55, 0.85, u)
    for k in range(len(lev) - 1):
        for i, q in enumerate(lev[k]):
            par = lev[k + 1][i // 2]; seg(c, q[0], q[1], par[0], par[1], SILVER, 0.5 * a * e, 0.9)
    for n in range(16):
        x = pts[n][0] + (leaves[n][0] - pts[n][0]) * m; y = pts[n][1] + (leaves[n][1] - pts[n][1]) * m
        lit = ss(0.03 + 0.012 * n, 0.06 + 0.012 * n, u)             # the sixteen light in address order
        circ(c, x, y, 2.6, CYAN, a * (0.3 + 0.7 * lit), fill=True); circ(c, x, y, 7.0, CYAN, 0.8 * a * win(u, 0.03 + 0.012 * n, 0.10 + 0.012 * n, 0.02), 1.0)
    notate(c, '2 × 2 × 2 × 2 = 16', a * ss(0.8, 0.9, u))

def D4(c, u, t):
    a = win(u, 0.02, 0.98, 0.08)
    for k in range(12):                                             # twelve faces, counted one at a time round the solid
        g = -math.pi / 2 + k * math.pi / 6; lit = ss(0.08 + 0.035 * k, 0.11 + 0.035 * k, u)
        seg(c, CX + (RING + 7) * math.cos(g), CY + (RING + 7) * math.sin(g), CX + (RING + 16) * math.cos(g), CY + (RING + 16) * math.sin(g), GOLD if lit > 0 else SILVER, a * (0.3 + 0.7 * lit), 1.2 + 0.8 * lit)
    f = a * ss(0.55, 0.8, u)
    line(c, [(86, 232), (150, 232), (118, 150)], GOLD, 0.9 * f, 1.3, close=True)
    line(c, [(86, 232), (150, 232), (118, 150)], GOLD, 0.12 * f, 1, close=True, fill=True)
    text(c, 'every face folds onto one triangle', 118, 252, 10.5, GOLD, 0.9 * f, 'c')
    notate(c, 'V − E + F  =  20 − 30 + 12  =  2', a * ss(0.7, 0.82, u))

def D5a(c, u, t):
    a = win(u, 0.02, 0.98, 0.08); m = ss(0.42, 0.8, u)
    hand = -math.pi / 2 + 2 * math.pi * ss(0.04, 0.34, u); ha = a * win(u, 0.03, 0.40, 0.03)
    seg(c, CX, CY, CX + RING * math.cos(hand), CY + RING * math.sin(hand), CYAN, 0.9 * ha, 1.4)      # a travelling hand numbers the twelve
    for n in range(12):
        ang = -math.pi / 2 + n * math.pi / 6; lit = ss(0.04 + 0.025 * n, 0.06 + 0.025 * n, u)
        x0, y0 = CX + RING * math.cos(ang), CY + RING * math.sin(ang)
        x1, y1 = 470 + 34 * (n % 4), 130 + 34 * (n % 3)
        x, y = x0 + (x1 - x0) * m, y0 + (y1 - y0) * m
        circ(c, x, y, 3.0, GOLD, a * lit, fill=True)
        g0 = TEXT_GAIN[0]; TEXT_GAIN[0] = 1.0; text(c, str(n), x + 5, y - 4, 9, SILVER, 0.75 * a * lit); TEXT_GAIN[0] = g0     # numerals are part of the figure
    e = a * ss(0.7, 0.88, u)
    rect(c, 454, 114, 588, 214, SILVER, 0.4 * e, 0.9, r=4)
    notate(c, 'n ↦ (n mod 3, n mod 4)        12 = 3 × 4', a * ss(0.72, 0.84, u))

def D5b(c, u, t):
    a = ss(0.03, 0.15, u); uu = min(1.0, u / 0.9)                   # a hold's disclosure runs to 0.9 and rests there (frame_n2, which also withdraws it): full strength, and the hands closed
    for k, (x, n) in enumerate(((110, 3), (530, 4))):
        circ(c, x, 180, 34, SILVER, 0.6 * a, 1.0)
        for j in range(n):
            g = -math.pi / 2 + 2 * math.pi * j / n; seg(c, x + 28 * math.cos(g), 180 + 28 * math.sin(g), x + 34 * math.cos(g), 180 + 34 * math.sin(g), SILVER, 0.8 * a, 1.2)
        g = -math.pi / 2 + 2 * math.pi * (uu * (3 if n == 3 else 4))
        seg(c, x, 180, x + 28 * math.cos(g), 180 + 28 * math.sin(g), CYAN, a, 1.4)
    notate(c, 'two clocks, 3 : 4', a * ss(0.3, 0.5, u))

def _mode_dial(c, x, y, turns, a, r=15.0):
    circ(c, x, y, r, SILVER, 0.4 * a, 0.9); ang = 2 * math.pi * turns
    seg(c, x, y, x + r * math.sin(ang), y - r * math.cos(ang), GOLD, a, 1.6)
    for lap in range(int(turns) + 1):
        f = min(1.0, turns - lap)
        if f > 0: line(c, [(x + (r + 4 + 3 * lap) * math.sin(q), y - (r + 4 + 3 * lap) * math.cos(q)) for q in np.linspace(0, 2 * math.pi * f, 40)], GOLD, 0.85 * a, 1.2)

def D6(c, u, t):
    """Motion study 6, its second-NOUS stage: what LOGOS found, lit inside the plate. One at rest, one holding all; sum and difference beside them."""
    a = win(u, 0.02, 0.98, 0.08); k = ss(0.14, 0.82, u)
    circ(c, 270, 220, 11, GOLD, 0.9 * a, 1.2); circ(c, 433, 208, 11, GOLD, 0.9 * a, 1.2)
    p = skia.Path(); p.moveTo(284, 226); p.quadTo(352, 262, 422, 220); c.drawPath(p, paint(GOLD, 0.8 * a, 1.3)); arrow(c, 414, 226, 423, 219, GOLD, 0.8 * a, 1.3, 5)
    seg(c, 192, 157, 236, 157, SILVER, 0.5 * a, 0.9, (3, 3))                       # beside the image, tied by a dashed link: structural, not identical
    _mode_dial(c, 100, 118, 1.0 * k, a); _mode_dial(c, 100, 196, 1.5 * k, a)
    for yy, v in ((118.0, 0.5 * math.cos(2 * math.pi * k)), (196.0, 0.5 * math.cos(3 * math.pi * k))):
        seg(c, 136, yy, 184, yy, SILVER, 0.3 * a, 0.8); seg(c, 160, yy - 5, 160, yy + 5, SILVER, 0.5 * a, 0.8); seg(c, 160, yy, 160 + 46 * v, yy, GOLD, 0.95 * a, 2.4)
    notate(c, '3 : 2', a * ss(0.84, 0.9, u))

def D7(c, u, t):
    a = win(u, 0.02, 0.98, 0.08)
    x, y = 132.0, 196.0
    s1, s2, s3 = ss(0.08, 0.25, u), ss(0.25, 0.42, u), ss(0.45, 0.7, u)
    arrow(c, x, y + 40, x, y + 40 - 80 * s1, WARM, a * (s1 > 0), 1.6); text(c, '∇T', x - 30, y - 34, 12, WARM, a * s1)
    arrow(c, x - 46, y, x - 46 + 92 * s2, y, COOL, a * (s2 > 0), 1.6); text(c, '∇|B|²', x + 40, y + 18, 12, COOL, a * s2)
    for d in (0, 3):                                                # the twist, drawn in glass: a tendency, not a flow
        pts = [(x + (26 + d) * math.cos(g), y + (26 + d) * math.sin(g)) for g in np.linspace(-0.4, -0.4 - 4.6 * s3, 40)]
        line(c, pts, SILVER, 0.75 * a * (s3 > 0), 0.9)
    notate(c, '∇T × ∇|B|²', a * ss(0.7, 0.82, u))

def D8(c, u, t):
    a = win(u, 0.02, 0.98, 0.06)
    cx, cy, Rr = CX, 250.0, 190.0                                   # the top of the ring, magnified
    psi_ = 2 * math.pi * ss(0.5, 0.86, u) * 1.0
    arc = [(cx + Rr * math.sin(g), cy - Rr * math.cos(g)) for g in np.linspace(-0.75, 0.75, 60)]
    line(c, arc, CYAN, 0.35 * a, 1.0)
    seg(c, cx, cy - Rr - 16, cx, cy - Rr + 16, SILVER, 0.8 * a * ss(0.08, 0.16, u), 1.0, dash=(3, 3))
    shift = -math.radians(3.5) * math.cos(psi_); n = int(1 + 35 * ss(0.05, 0.44, u))      # returns land one by one; their centre settles
    for i, z in enumerate(SHEAF[:n]):
        g = shift + math.radians(12.0) * z
        circ(c, cx + Rr * math.sin(g), cy - Rr * math.cos(g), 2.2, GOLD, 0.8 * a, fill=True)
    mean = shift + math.radians(12.0) * float(SHEAF[:n].mean())
    gx, gy = cx + (Rr - 12) * math.sin(mean), cy - (Rr - 12) * math.cos(mean)
    b = a * ss(0.40, 0.50, u); b0_ = a * ss(0.08, 0.16, u)
    line(c, [(gx - 5, gy + 7), (gx + 5, gy + 7), (gx, gy)], GOLD, b0_, 1.2, close=True, fill=True)
    circ(c, 560, 110, 22, SILVER, 0.6 * b, 1.0); seg(c, 560, 110, 560 + 20 * math.sin(psi_), 110 - 20 * math.cos(psi_), VIOLET, b, 1.5); text(c, 'ψ', 560, 148, 13, VIOLET, b, 'c')
    for k in range(3):                                              # any two phases: unchanged by psi
        x0 = 44 + 62 * k
        rect(c, x0, 86, x0 + 50, 136, SILVER, 0.45 * b, 0.9)
        for j in range(34):
            circ(c, x0 + 4 + 42 * CLOUD[k, j, 0], 90 + 42 * ((CLOUD[k, j, 1] + (psi_ / (2 * math.pi) if k else 0)) % 1.0), 1.0, CYAN, 0.7 * b, fill=True)
    text(c, 'any two of the three: unchanged', 44, 150, 10, SILVER, 0.8 * b)
    notate(c, '⟨ΔΘ⟩ − reference  ∝  −K cos ψ      to leading order, over the ensemble', a * ss(0.5, 0.6, u), size=13)

def square(c, a, x=CX, y=150.0, s=1.0):
    bx = [(-150, -34), (-50, -34), (50, -34), (150, -34), (-50, 34), (50, 34)]
    for i, (dx, dy) in enumerate(bx):
        col = GOLD if i >= 4 else SILVER
        rect(c, x + (dx - 36) * s, y + (dy - 13) * s, x + (dx + 36) * s, y + (dy + 13) * s, col, 0.85 * a, 1.1, r=4)
        if i >= 4: rect(c, x + (dx - 36) * s, y + (dy - 13) * s, x + (dx + 36) * s, y + (dy + 13) * s, col, 0.12 * a, fill=True, r=4)
    for i in range(3): arrow(c, x + (-114 + 100 * i) * s, y - 34 * s, x + (-86 + 100 * i) * s, y - 34 * s, SILVER, 0.8 * a, 1.1, 5)
    arrow(c, x - 14 * s, y + 34 * s, x + 14 * s, y + 34 * s, GOLD, 0.9 * a, 1.1, 5)
    for dx in (-50, 50): arrow(c, x + dx * s, y - 21 * s, x + dx * s, y + 21 * s, GOLD, 0.8 * a, 1.1, 5)
    for i, (lab, dx, dy) in enumerate((('input', -150, -34), ('carrier', -50, -34), ('carrier, later', 50, -34), ('output', 150, -34), ('kept', -50, 34), ('kept, later', 50, 34))):
        text(c, lab, x + dx * s, y + dy * s + 4, 10 * s, (255, 255, 255), 0.9 * a, 'c')
    for lab, dx in (('write', -100), ('turn', 0), ('read', 100)): text(c, lab, x + dx * s, y - 54 * s, 10 * s, SILVER, 0.8 * a, 'c', TFI)

WALL_R, OUT_XY = 139.0, (478.0, 140.0)                             # Plate IX held at 141: the outer edge of its band, and the medallion beyond it
_wa = math.atan2(OUT_XY[1] - CY, OUT_XY[0] - CX); WALL_PT = (CX + WALL_R * math.cos(_wa), CY + WALL_R * math.sin(_wa))

def D9a(c, u, t):
    """Inside, wall, outside, lit on the plate's own rings: the picture Part V was drawn in."""
    a = win(u, 0.02, 0.98, 0.08); i_, w_, o_ = a * ss(0.08, 0.28, u), a * ss(0.32, 0.5, u), a * ss(0.54, 0.76, u)
    circ(c, CX, CY, 120, CYAN, 0.07 * i_, fill=True); circ(c, CX, CY, 120, CYAN, 0.5 * i_, 1.0)
    k = int(t / 0.8)
    for j in range(35):
        g = -math.pi / 2 + 2 * math.pi * j / 35; circ(c, CX + 96 * math.cos(g), CY + 96 * math.sin(g), 1.4, CYAN, 0.6 * i_, fill=True)
    g = -math.pi / 2 + 2 * math.pi * ((3 * k + 1) % 35) / 35; circ(c, CX + 96 * math.cos(g), CY + 96 * math.sin(g), 3.6, CYAN, i_, fill=True)
    circ(c, CX, CY, WALL_R, GOLD, w_, 1.6); circ(c, WALL_PT[0], WALL_PT[1], 4.0, GOLD, w_, fill=True)
    circ(c, OUT_XY[0], OUT_XY[1], 22, GOLD, 0.9 * o_, 1.2)
    dx, dy = OUT_XY[0] - WALL_PT[0], OUT_XY[1] - WALL_PT[1]; L = math.hypot(dx, dy)
    seg(c, WALL_PT[0] + dx * 5 / L, WALL_PT[1] + dy * 5 / L, OUT_XY[0] - dx * 22 / L, OUT_XY[1] - dy * 22 / L, GOLD, 0.8 * o_, 1.1)
    notate(c, 'inside · wall · outside', a * ss(0.8, 0.9, u))

def D9b(c, u, t):
    a = win(u, 0.02, 0.98, 0.08)
    square(c, a * ss(0.1, 0.4, u), CX, 196.0, 0.92)
    notate(c, 'f = D ∘ Φ ∘ E, by the lower road', a * ss(0.6, 0.72, u), size=13.5)

def END(c, u, t):
    pass
DISC = dict(D1=D1, D2=D2, D3=D3, D4=D4, D5a=D5a, D5b=D5b, D6=D6, D7=D7, D8=D8, D9a=D9a, D9b=D9b, END=END)

# ---------------------------------------------------------------- the gold figure: the spine, built fold by fold
NPART = 11
PARTS_AT = dict(D1=(0,), D2=(1,), D3=(2,), D4=(3,), D5a=(4,), D6=(5,), D7=(6,), D8=(7,), D9a=(8, 9), D9b=(10,))
PART_FROM = {0: (CX, CY), 1: (CX, CY), 2: (CX, 132.0), 3: (118.0, 205.0), 4: (521.0, 164.0), 5: (100.0, 157.0), 6: (132.0, 196.0), 7: (CX, 72.0),
             8: WALL_PT, 9: OUT_XY, 10: (CX, 227.0)}                 # where on its plate each part is first lit
APPEAR = {}
for s in tl.N2_SEGS:
    for j, k in enumerate(PARTS_AT.get(s[6], ())): APPEAR[k] = (s[2] + (0.80 + 0.05 * j) * s[3], s[2] + (0.94 + 0.04 * j) * s[3])
FOLD0 = next(s[2] for s in tl.N2_SEGS if s[6] == 'END')
def seat(k): return 22.0, 44.0 + 27.0 * k                            # the spine stands at the left edge, first part uppermost

def _part(c, k, x, y, a):
    if k == 0: circ(c, x, y, 2.6, GOLD, a, fill=True)
    elif k == 1: seg(c, x - 7, y, x + 7, y, GOLD, a, 1.3); circ(c, x - 7, y, 2.2, GOLD, a, 1.1); circ(c, x + 7, y, 2.2, GOLD, a, fill=True)
    elif k == 2:
        for d in (-7, 0, 7): seg(c, x - 5, y + d, x + 5, y + d, GOLD, a, 1.5)
    elif k == 3: line(c, [(x - 7, y + 6), (x + 7, y + 6), (x, y - 7)], GOLD, a, 1.3, close=True)
    elif k == 4:
        for i in range(4):
            for j in range(3): circ(c, x - 6 + 4 * i, y - 4 + 4 * j, 1.1, GOLD, a, fill=True)
    elif k == 5:
        for i in range(7): seg(c, x - 9 + 3 * i, y + 7, x - 9 + 3 * i, y + 6 - 2 * i, GOLD, a, 1.3)
    elif k == 6:
        seg(c, x, y - 8, x, y + 8, GOLD, a, 1.2); seg(c, x - 6, y - 1, x + 6, y - 1, GOLD, a, 1.2, dash=(2, 2))
    elif k == 7: circ(c, x, y - 2, 6, GOLD, a, 1.2); seg(c, x - 6, y + 8, x + 6, y + 8, GOLD, a, 1.3)
    elif k == 8: circ(c, x, y, 6.5, GOLD, a, 1.2); seg(c, x + 4, y, x + 10, y, GOLD, a, 1.6)                      # an interior and its wall, read at one place
    elif k == 9: seg(c, x - 9, y, x - 1.5, y, GOLD, a, 2.2); seg(c, x + 1.5, y, x + 9, y, GOLD, a, 2.2); seg(c, x, y - 5, x, y + 5, GOLD, 0.8 * a, 1.0)   # two shares meeting
    elif k == 10:                                                                                                  # the lower road: two kept states, joined
        for d in (-7, 7): rect(c, x + d - 4.5, y - 3.5, x + d + 4.5, y + 3.5, GOLD, a, 1.2, r=1.5)
        seg(c, x - 2.5, y, x + 2.5, y, GOLD, a, 1.2)

FOLD_STEP, FOLD_LAP = 0.42, 2.0                                    # one fold begins every 0.42 s and lasts two such steps
def figure(c, t):
    """Each part is born where its plate lit it, travels to its seat on the spine and is hinged to the part before.
    At the end the spine folds, last part first, each onto the one before; the first part goes to the point and stays there."""
    tf = t - FOLD0; pos = {}
    for k in range(NPART):
        if k not in APPEAR or t < APPEAR[k][0]: continue
        ta, tb = APPEAR[k]; g = ss(ta, tb, t); a = ss(ta, ta + 0.3 * (tb - ta), t)
        (x0, y0), (x1, y1) = PART_FROM[k], seat(k); x, y = x0 + (x1 - x0) * g, y0 + (y1 - y0) * g
        if k >= 1:                                                  # the folds overlap: each part sets out before the one after it has landed, toward wherever the part before it now is
            f = ss(0.6 + FOLD_STEP * (NPART - 1 - k), 0.6 + FOLD_STEP * (NPART - 1 - k + FOLD_LAP), tf); xs, ys = pos[k - 1][:2] if k - 1 in pos else seat(k - 1)
            x, y = x + (xs - x) * f, y + (ys - y) * f; a *= 1 - ss(0.75, 1.0, f)
        else:
            f = ss(5.2, 7.2, tf); x, y = x + (CX - x) * f, y + (CY - y) * f
            if f > 0: circ(c, x, y, 2.6 + 4.4 * f, GOLD, 0.28 * f, fill=True)
        pos[k] = (x, y, a, g, ss(tb, tb + 0.6, t))
    for k, (x, y, a, g, h) in pos.items():
        if k - 1 in pos and g >= 1 and y - pos[k - 1][1] > 19: seg(c, x, pos[k - 1][1] + 9.5, x, y - 9.5, GOLD, 0.45 * a * h * min(1.0, (y - pos[k - 1][1] - 19) / 6), 0.9)      # the hinge: drawn in once the part is seated, drawn out as the fold closes it
        if a > 0: _part(c, k, x, y, a)

# ---------------------------------------------------------------- frames
SURF = skia.Surface(W, FH)
DIM_ILL, DIM_NOTE = 0.12, 0.40                                      # how far the plate is dimmed under an illumination, and under its line of notation

def frame_n1(t, T):
    GRAIN[0] = int(round(T * FPS))
    o = min(149.1, tl.n1_old(t))
    c = base_canvas(SURF, o); overlays(c, o, first=True)
    i = max(k for k in range(9) if t >= tl.N1_START[k])
    ev = [k for k, v in tl.EVENT_OLD.items() if 0 <= o - v < 1.5 * (tl.OLD[i + 1] - tl.OLD[i]) / tl.N1_DUR[i]]
    slug(c, T, 'FIRST NOUS · perception', tl.PLATES[i], ('event: ' + ev[0].lower().replace('_', ' ')) if ev else '')

def frame_n2(t, T):
    GRAIN[0] = int(round(T * FPS))
    s = tl.n2_seg(t); i, kind, t0, dur, o0, o1, dname, zoom = s
    u = min(1.0, max(0.0, (t - t0) / dur))
    if kind == 'run':
        o = tl.n2_run(s, t)
        c = base_canvas(SURF, o); overlays(c, o); note = ''
    else:
        z = None
        if zoom:
            k = win(u, 0.0, 1.0, min(0.25, 1.7 / dur)); z = (CX + (zoom[0] - CX) * k, CY + (zoom[1] - CY) * k, 1 + (zoom[2] - 1) * k)
        c = base_canvas(SURF, o0, z)
        if not zoom: overlays(c, o0)
        elif k < 1:                                                 # under a zoom the plate's overlays travel with the plate and withdraw as it closes in
            c.save(); c.translate(CX, CY); c.scale(z[2], z[2]); c.translate(-z[0], -z[1]); layer(c, 1 - k, lambda: overlays(c, o0)); c.restore()
        if dname != 'END':                                          # recognition first: geometry alone on the plate, then one line, then withdrawal
            ug = 0.9 * min(1.0, u / 0.52); gate = ss(0.50, 0.58, u) * (1 - ss(0.84, 0.92, u)); lay = ss(0.02, 0.10, u) * (1 - ss(0.88, 0.98, u))
            dim(c, DIM_ILL * lay + (DIM_NOTE - DIM_ILL) * gate)
            TEXT_GAIN[0] = gate; layer(c, lay, lambda: DISC[dname](c, ug, t - t0)); TEXT_GAIN[0] = 1.0
            import logos_x; logos_x.n2_expr(c, dname, u, t - t0)       # the architecture strand: for a moment the lit object is the machine it was in LOGOS
        note = 'held: illumination without words, one line, withdrawal' if dname != 'END' else 'the figure folds into the point'
    figure(c, t)
    slug(c, T, 'SECOND NOUS · recognition', tl.PLATES[i], note)

def frame_bridge(t, T, first):
    GRAIN[0] = int(round(T * FPS))
    u = t / tl.BRIDGE
    c = base_canvas(SURF, 149.1 if first else 3.0)                # start from, or arrive at, the film's own point
    g = ss(0.0, 0.22, u) if first else 1 - ss(0.78, 1.0, u)
    if g > 0:
        c.saveLayerAlpha(None, int(255 * g)); ground(c); c.restore()
    k = ss(0.12, 0.88, u) if first else ss(0.0, 0.3, u) * (1 - ss(0.42, 0.9, u))      # at the second bridge the point opens once more into the horizon, and the horizon folds
    seg(c, CX - 320 * k, CY, CX + 320 * k, CY, (255, 255, 255), 0.75 * min(1.0, 4 * k), 1.0)
    glow_point(c, a=g)
    slug(c, T, 'BRIDGE', 'the point becomes the horizon' if first else 'the horizon folds to the One', 'the horizon is the mirror plane, seen edge on')

def grab():
    return SURF.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
