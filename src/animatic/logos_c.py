"""LOGOS, version 2 of the animatic: one continuous visual argument.
Orientation first; a map that fills as the film builds; objects that persist and transform; notation after observation."""
import math, sys
import numpy as np
import skia
from core import *
import tl
import nous_panels as NP
import logos_a as LA
import logos_b as LB
from nous_panels import TURNS, sect, vessel, streamlines, along
SURF = skia.Surface(W, FH)
WH = (255, 255, 255)

# ------------------------------------------------------------ the map: write, turn, read; and what is kept
DONE = {'states': 3, 'read': 4, 'keep': 4, 'kept': 5, 'turn': 8, 'write': 9}
ASK = {1: ('states',), 2: ('states',), 3: ('states',), 4: ('read', 'keep'), 5: ('kept',), 6: ('turn',), 7: ('turn',), 8: ('turn',), 9: ('write', 'read'), 10: ('turn',), 11: ('kept',), 12: ('read', 'write')}
ALL0, ALLG = {k: 0 for k in DONE}, {k: 2 for k in DONE}
def map_state(n):
    return {k: (2 if n > v else (1 if k in ASK.get(n, ()) else 0)) for k, v in DONE.items()}, ASK.get(n, ())

def draw_map(c, st, pulse=(), t=0.0, x=538.0, y=28.0, s=1.0, labels=0, a=1.0, dim0=0.35, only=None):
    bw, bh, gx, gy = 16 * s, 9 * s, 24 * s, 17 * s
    lw = 1.0 if s < 2 else 1.3
    def col(key):
        v = st[key]; return (SILVER, dim0) if v == 0 else ((CYAN, 0.95) if v == 1 else (GOLD, 0.95))
    def box(i, row, key):
        if only is not None and key not in only: return
        cl, al = col(key); X, Y = x + gx * i, y + gy * row
        if st[key] == 2: rect(c, X, Y, X + bw, Y + bh, cl, 0.28 * a, fill=True, r=2 * s)
        rect(c, X, Y, X + bw, Y + bh, cl, al * a, lw, r=2 * s)
        if key in pulse: rect(c, X - 2, Y - 2, X + bw + 2, Y + bh + 2, CYAN, a * (0.45 + 0.3 * math.sin(t * 3.0)), lw, r=2 * s + 1)
    def arr(x0, y0, x1, y1, key):
        if only is not None and key not in only: return
        cl, al = col(key); arrow(c, x0, y0, x1, y1, cl, al * a, lw, 3 if s < 2 else 6)
    box(0, 0, 'states'); box(1, 0, 'states'); box(2, 0, 'turn'); box(3, 0, 'read'); box(1, 1, 'kept'); box(2, 1, 'kept')
    my = y + bh / 2
    arr(x + bw + 1, my, x + gx - 1, my, 'write'); arr(x + gx + bw + 1, my, x + 2 * gx - 1, my, 'turn'); arr(x + 2 * gx + bw + 1, my, x + 3 * gx - 1, my, 'read')
    for i in (1, 2): arr(x + gx * i + bw / 2, y + bh + 1, x + gx * i + bw / 2, y + gy - 1, 'keep')
    arr(x + gx + bw + 1, y + gy + bh / 2, x + 2 * gx - 1, y + gy + bh / 2, 'kept')
    if labels:
        for i, lab in enumerate(('write', 'turn', 'read')): text(c, lab, x + gx * i + bw + (gx - bw) / 2, y - 7, 11, WH, 0.9 * a, 'c', TFI)
        if labels == 2:
            for i, lab in enumerate(('input', 'carrier', 'carrier, later', 'output')): text(c, lab, x + gx * i + bw / 2, y + bh / 2 + 4, 10.5, WH, 0.9 * a, 'c')
        if only is None or 'kept' in only:
            text(c, 'what is kept', x + gx * 1.5 + bw / 2, y + gy + bh + 15, 11, GOLD, 0.95 * a, 'c', TFI)

# ------------------------------------------------------------ prologue: what you are watching
PX, PY, PRX = CX, 150.0, 96.0; PRY = PRX * NP.ETA
PHRASES = [('what can be written', ('states',)), ('what a reading keeps', ('read', 'keep')), ('when the kept part runs by itself', ('kept',)), ('a carrier that returns', ('turn',)), ('what drives it', ('turn',)),
           ('what many do together', ('turn',)), ('how it decides', ('write', 'read')), ('how it remembers', ('turn',)), ('what one return reads', ('read', 'write'))]

def _turn(cx, cy, RX, RY):
    uu, ww, vv, P = TURNS[0.35]
    return sect(uu, ww, cx, cy, RX, RY, 1)

def carrier(c, name, tau, a, tq, cx=PX, cy=PY, RX=PRX, RY=PRY, mark=1.0):
    """One carrier, and its mark a fraction tau of the way through one return. On all three carriers the mark leaves from
    and comes back to the same point S of the picture: 'dial' a hand stepping five places on twelve, 'vessel' a parcel on
    one surface of the turning water, 'lattice' the same twelve states as three by four sites."""
    if a <= 0: return
    x, y = _turn(cx, cy, RX, RY); sx, sy = x[0], y[0]; k = RX / PRX
    tau = min(1.0, max(0.0, tau)); sf = step(min(12.0, tau * 12 + 1e-6), 0.65); s0 = min(12, int(sf)); se = sf - s0      # twelve steps of five places, each an eased move
    if name == 'vessel':
        vessel(c, a, cx, cy, RX, RY, ring=False); streamlines(c, 0.7 * a, tq * 0.7, cx, cy, RX, RY, dots=False)
        seg(c, cx - RX, cy, cx + RX, cy, VIOLET, 0.3 * a, 0.9, dash=(3, 4))
        i = tau * 240
        if 0 < tau < 1:
            for n in range(1, 22): circ(c, along(x, i - n), along(y, i - n), 1.2 * k, WH, 0.5 * a * (1 - n / 22), fill=True)
        mx, my = along(x, i), along(y, i)
    elif name == 'dial':
        R = 70.0 * k; dx = sx - R
        circ(c, dx, sy, R, SILVER, 0.55 * a, 1.0)
        for n in range(12):
            g = 2 * math.pi * n / 12
            seg(c, dx + (R - 5 * k) * math.cos(g), sy + (R - 5 * k) * math.sin(g), dx + R * math.cos(g), sy + R * math.sin(g), SILVER, 0.85 * a, 1.2)
        g = 2 * math.pi * 5 * sf / 12; mx, my = dx + R * math.cos(g), sy + R * math.sin(g)
        seg(c, dx, sy, mx, my, CYAN, a, 1.6); circ(c, dx, sy, 2.2, SILVER, 0.8 * a, fill=True)
    else:
        d = 44.0 * k
        site = lambda q: (sx + (((q % 4) + 2) % 4 - 2) * d, sy + (((q % 3) + 1) % 3 - 1) * d)
        rect(c, sx - 2.5 * d, sy - 1.5 * d, sx + 1.5 * d, sy + 1.5 * d, SILVER, 0.3 * a, 0.9, r=6)
        for q in range(12): circ(c, site(q)[0], site(q)[1], 3.2 * k, CYAN, 0.32 * a, fill=True)
        (xa, ya), (xb, yb) = site((5 * s0) % 12), site((5 * (s0 + 1)) % 12); mx, my = xa + (xb - xa) * se, ya + (yb - ya) * se
    circ(c, mx, my, 3.5, WH, a * mark, fill=True)

def acts_kept(c, r_, a=1.0, lit=(1.0, 1.0, 1.0), cx=PX, cy=PY, RX=PRX, RY=PRY, words_y=None):
    """What the three acts leave: the gold tick where the mark is read, the gold reading, and the three words."""
    x, y = _turn(cx, cy, RX, RY); sx, sy = x[0], y[0]
    wy = cy + RY + 44 if words_y is None else words_y
    seg(c, sx, sy - 9, sx, sy + 9, GOLD, r_ * a, 1.5)
    f = ss(0.3, 1.0, r_)
    circ(c, sx + (cx + 90 - sx) * f, sy + (wy - 20 - sy) * f, 3.5, GOLD, r_ * a, fill=True)
    for lab, al, xx in (('write', lit[0], cx - 90), ('turn', lit[1], cx), ('read', lit[2], cx + 90)):
        text(c, lab, xx, wy, 14, WH, a * (0.22 + 0.78 * al), 'c', TFI)
    for xx in (cx - 45, cx + 45): arrow(c, xx - 14, wy - 5, xx + 14, wy - 5, SILVER, 0.5 * a, 1.0, 5)

def three_acts(c, f, a=1.0, cx=PX, cy=PY, RX=PRX, RY=PRY, words_y=None, name='vessel', tq=0.0):
    """One whole event on one carrier: a mark is written, carried once round, and read where it set out. f in [0,1]."""
    x, y = _turn(cx, cy, RX, RY); sx, sy = x[0], y[0]
    w_, t_, r_ = ss(0.06, 0.14, f), ss(0.2, 0.7, f), ss(0.72, 0.9, f)
    carrier(c, name, t_, a, tq, cx, cy, RX, RY, mark=w_)                          # before the writing there is no mark
    if 0 < w_ < 1: circ(c, sx, sy, 4 + 14 * w_, WH, 0.7 * a * (1 - w_), 1.2)
    acts_kept(c, r_, a, (w_, ss(0.2, 0.3, f), r_), cx, cy, RX, RY, words_y)

def swap_taus(u, n):
    k, f = swap_phase(u, n)
    return [1.0 if j < k else (ss(0.08, 0.58, f) if j == k else 0.0) for j in range(n)]

CARRIERS = ('dial', 'vessel', 'lattice')
def acts_swap(c, u, tq, cx=PX, cy=PY, RX=PRX, RY=PRY, words_y=None, a=1.0):
    """The same return on a dial, in turning water, in a lattice: the carrier changes, the reading stays where it is."""
    taus = swap_taus(u, 3)
    carrier_swap(c, u, [(lambda nm=nm, t=t: carrier(c, nm, t, a, tq, cx, cy, RX, RY)) for nm, t in zip(CARRIERS, taus)],
                 lambda: acts_kept(c, 1.0, a, (1.0, 1.0, 1.0), cx, cy, RX, RY, words_y))

def pro(c, kind, u, tb, tq):
    sx = _turn(PX, PY, PRX, PRY)[0][0]; dx = sx - 70.0
    if kind == 'p1':                                                # the horizon shortens to one hand on a dial of twelve
        yl = CY + (PY - CY) * ss(0.0, 0.25, u); s = ss(0.08, 0.3, u)
        seg(c, dx * s, yl, W + (sx - W) * s, yl, WH, 0.75 * (1 - ss(0.28, 0.4, u)), 1.0)
        glow_point(c, PX + (dx - PX) * s, yl, 1 - ss(0.1, 0.3, u))
        three_acts(c, min(1.0, max(0.0, (u - 0.4) / 0.56)), ss(0.2, 0.4, u), name='dial', tq=tq); return
    if kind == 'p2':
        acts_swap(c, u, tq); return
    if kind == 'p3':
        a = 1 - 0.75 * ss(0.0, 0.25, u)
        layer(c, a, lambda: carrier(c, 'lattice', 1.0, 1.0, tq)); acts_kept(c, 1.0)
        draw_map(c, ALL0, x=CX - 242, y=84, s=5.5, labels=2, a=ss(0.1, 0.35, u), dim0=0.85, only=('states', 'turn', 'read', 'write'))
        draw_map(c, dict(ALL0, kept=2, keep=2), x=CX - 242, y=84, s=5.5, labels=1, a=ss(0.45, 0.7, u), only=('kept', 'keep')); return
    if kind == 'p4':
        x9 = u * 9.4; k0 = min(8, int(x9)); e = ss(0.0, 0.3, x9 - k0) if 0 < k0 == int(x9) else 1.0      # each phrase is taken up over a third of its turn
        st = dict(ALL0, kept=2, keep=2); mp = lambda pulse: draw_map(c, st, pulse, tq, x=CX - 202, y=74, s=4.6, labels=2, dim0=0.85)
        xfade(c, e, lambda: mp(PHRASES[max(0, k0 - 1)][1]), lambda: mp(PHRASES[k0][1]))
        for k, (lab, _) in enumerate(PHRASES):
            cur = e if k == k0 else ((1 - e) if k == k0 - 1 else 0.0)
            text(c, lab, 115 + 205 * (k % 3), 236 + 22 * (k // 3), 11.5, tuple(int(SILVER[j] + (255 - SILVER[j]) * cur) for j in range(3)), 0.95 if k < k0 else (0.28 + 0.67 * e if k == k0 else 0.28), 'c')
        return
    f = ss(0.08, 0.8, u)                                            # p5: the map goes to its corner; one mark remains
    s = 4.6 + (1.0 - 4.6) * f
    mp = lambda st, lab: draw_map(c, st, x=(CX - 202) + (538 - (CX - 202)) * f, y=74 + (28 - 74) * f, s=s, labels=lab, dim0=0.85 + (0.35 - 0.85) * f)
    gold = dict(ALL0, kept=2, keep=2)                               # on the way the labels leave, then the kept row goes grey: neither at a cut
    xfade(c, ss(0.35, 0.6, f), lambda: xfade(c, ss(0.12, 0.35, f), lambda: mp(gold, 2), lambda: mp(gold, 0)), lambda: mp(ALL0, 0))
    LA.lamp(c, CX, 170, False, ss(0.5, 1.0, u), 16)

# ------------------------------------------------------------ marks, the square, its fold
HS, SQX, SQY, GX = 50.0, 250.0, 176.0, 470.0
E3, E4 = (40.0, -30.0), (150.0, 0.0)
GY = lambda L: 226.0 - 50.0 * L

def marks(c, n, state, a=1.0, y=84.0, fade_last=1.0):
    for k in range(n):
        LA.lamp(c, CX - 13 * (n - 1) + 26 * k, y, (state >> k) & 1, a * (fade_last if k == n - 1 else 1.0), 7)

def hyper(c, f3, f4, cx, cy, sc=1.0, a=1.0, hi=None, glyphs=0.0):
    hs = HS * sc
    def P(n):
        b = [(n >> k) & 1 for k in range(4)]
        return (cx + (2 * b[0] - 1) * hs + sc * (b[2] - 0.5) * E3[0] * f3 + sc * (b[3] - 0.5) * E4[0] * f4, cy - (2 * b[1] - 1) * hs + sc * (b[2] - 0.5) * E3[1] * f3)
    live = lambda n: not ((n >> 2) & 1 and f3 <= 0.01) and not ((n >> 3) & 1 and f4 <= 0.01)
    wt = lambda n: (ss(0.0, 0.3, f3) if (n >> 2) & 1 else 1.0) * (ss(0.0, 0.3, f4) if (n >> 3) & 1 else 1.0)      # a new copy of the figure grows out of the old one: it does not double it at a stroke
    for n in range(16):
        if not live(n): continue
        for k in range(4):
            m = n | (1 << k)
            if m != n and live(m):
                p, q = P(n), P(m); seg(c, p[0], p[1], q[0], q[1], CYAN, 0.6 * a * (1, 1, f3, f4)[k] * min(wt(n), wt(m)), 1.1)
    for n in range(16):
        if not live(n): continue
        p = P(n); circ(c, p[0], p[1], 2.0 + 1.2 * sc, CYAN, a * wt(n), fill=True)
    for h, ha in (hi or ()): p = P(h % 16); circ(c, p[0], p[1], 7, WH, a * ha, 1.3)
    if glyphs > 0:
        for n in range(4):
            p = P(n); dx, dy = (22 if n & 1 else -22), (-14 if n & 2 else 14)
            LA.lamp(c, p[0] + dx - 6, p[1] + dy, n & 1, glyphs * a, 4); LA.lamp(c, p[0] + dx + 6, p[1] + dy, (n >> 1) & 1, glyphs * a, 4)

def sq_pts(fold=0.0):
    p00, p10, p01, p11 = (SQX - HS, SQY + HS), (SQX + HS, SQY + HS), (SQX - HS, SQY - HS), (SQX + HS, SQY - HS)
    return p00, p10, (p01[0] + (p10[0] - p01[0]) * fold, p01[1] + (p10[1] - p01[1]) * fold), p11

def square_obj(c, fold=0.0, levels=0.0, gauge=0.0, glyphs=1.0, a=1.0):
    p00, p10, m, p11 = sq_pts(fold)
    line(c, [p00, p10, p11], CYAN, 0.75 * a, 1.2); line(c, [p00, m, p11], CYAN, 0.75 * a, 1.2)
    if fold > 0: seg(c, p00[0], p00[1], p11[0], p11[1], VIOLET, 0.7 * a * min(1, 4 * fold), 1.0, dash=(4, 3))
    mid = ((p10[0] + m[0]) / 2, (p10[1] + m[1]) / 2)
    if levels > 0:
        for L, P_ in enumerate((p00, mid, p11)):
            hl = 9.0 if L != 1 else max(9.0, 0.5 * math.hypot(p10[0] - m[0], p10[1] - m[1]) + 9)
            seg(c, P_[0] - hl * 0.7071, P_[1] - hl * 0.7071, P_[0] + hl * 0.7071, P_[1] + hl * 0.7071, GOLD, levels * a, 1.6)
    for p in (p00, p10, m, p11): circ(c, p[0], p[1], 3.2, CYAN, a, fill=True)
    if glyphs > 0:
        for (p, b0, b1, dx, dy) in ((p00, 0, 0, -22, 14), (p10, 1, 0, 22, 14), (m, 0, 1, -22 + 44 * fold, -14 + 44 * fold), (p11, 1, 1, 22, -14)):
            LA.lamp(c, p[0] + dx - 6, p[1] + dy, b0, glyphs * a, 4); LA.lamp(c, p[0] + dx + 6, p[1] + dy, b1, glyphs * a, 4)
    if gauge > 0:
        seg(c, GX, GY(0) + 12, GX, GY(2) - 12, GOLD, 0.6 * gauge * a, 1.2)
        for L, lab in enumerate(('none on', 'one on', 'both on')):
            seg(c, GX - 7, GY(L), GX + 7, GY(L), GOLD, gauge * a, 1.8); text(c, lab, GX + 14, GY(L) + 4, 11, GOLD, gauge * a)
            P_ = (p00, mid, p11)[L]; seg(c, P_[0] + 14, P_[1], GX - 10, GY(L), GOLD, 0.3 * gauge * a, 0.9, dash=(2, 4))

def darrow(c, p, q, col, a, off=5.0):
    dx, dy = q[0] - p[0], q[1] - p[1]; n = math.hypot(dx, dy); ox, oy = -dy / n * off, dx / n * off; k = 10 / n
    arrow(c, p[0] + ox + dx * k, p[1] + oy + dy * k, q[0] + ox - dx * k, q[1] + oy - dy * k, col, a, 1.3, 5)
    arrow(c, q[0] - ox - dx * k, q[1] - oy - dy * k, p[0] - ox + dx * k, p[1] - oy + dy * k, col, a, 1.3, 5)

_BD = lambda n: [b[0] for b in tl.Q[n]['beats']]                   # the beat lengths of scene n
def _mark1(tq): return blink((tq - _BD(1)[0]) / 1.4 + 0.65)         # the one mark of Q1: off through its title, then on and off, each change eased
def q1(c, kind, u, tb, tq):
    LA.lamp(c, CX, 170, 0.0 if kind == 'title' else _mark1(tq), 1.0, 16)

def _count2(kind, tq):                                              # the running count of Q2: slow while there are two marks, quicker after; it never jumps
    t0, tc = _BD(2)[0], _BD(2)[1]
    return step((tq - t0) / 1.3 if kind == 'case' else tc / 1.3 + (tq - t0 - tc) / 0.45, 0.4)

def _marks2(c, s, a3, a4, a=1.0):
    """The row of marks at count s (between whole counts, on its way). A third and a fourth mark ease into the row. Returns the two corners to light."""
    k0 = int(s); e = s - k0; nf = 2 + a3 + a4
    for b in range(4):
        al = (1.0, 1.0, a3, a4)[b]
        if al > 0: LA.lamp(c, CX - 13 * (nf - 1) + 26 * b, 84, ((k0 >> b) & 1) * (1 - e) + (((k0 + 1) >> b) & 1) * e, a * al, 7)
    return [(k0, 1 - e), (k0 + 1, e)]

def q2(c, kind, u, tb, tq):
    if kind == 'title':
        f = ss(0.1, 0.8, u); on = _mark1(sum(_BD(1))) * (1 - ss(0.0, 0.15, u))
        for sd in (-1, 1): LA.lamp(c, CX + sd * 13 * f, 170 - 86 * f, on, 1.0, 16 - 9 * f)
        hyper(c, 0, 0, CX, 182, a=ss(0.6, 1.0, u)); return
    f3, f4 = (0.0, 0.0) if kind == 'case' else ((ss(0.08, 0.32, u), ss(0.5, 0.76, u)) if kind == 'show' else (1.0, 1.0))
    g = ss(0.0, 0.1, u) if kind == 'case' else 1.0
    hi = _marks2(c, _count2(kind, tq), ss(0.0, 0.3, f3), ss(0.0, 0.3, f4))
    hyper(c, f3, f4, CX, 182, hi=[(h, ha * g) for h, ha in hi], glyphs=(1 - ss(0.0, 0.1, f3)) * g)
    a3, a4 = ss(0.0, 0.3, f3), ss(0.0, 0.3, f4)                      # the count in words changes by a dissolve
    for m, wt in ((2, 1 - ss(0.0, 0.4, a3)), (3, ss(0.6, 1.0, a3) * (1 - ss(0.0, 0.4, a4))), (4, ss(0.6, 1.0, a4))): text(c, '%d marks  ·  %d states' % (m, 2 ** m), CX, 272, 12.5, SILVER, 0.95 * g * wt, 'c')

def q3(c, kind, u, tb, tq):
    if kind == 'title':
        f = ss(0.1, 0.9, u); hi = _marks2(c, _count2('open', sum(_BD(2))), 1.0, 1.0, 1 - f)      # the count stops where Q2 left it, and its marks leave
        hyper(c, 1, 1, CX + (540 - CX) * f, 182 + (108 - 182) * f, 1 - 0.6 * f, hi=[(h, ha * (1 - ss(0.0, 0.25, u))) for h, ha in hi]); return
    hyper(c, 1, 1, 540, 108, 0.4); text(c, '16', 540, 150, 11, SILVER, 0.9, 'c'); LA.q3(c, kind, u, tb, tq)

def q4(c, kind, u, tb, tq):
    if kind == 'title':
        f = ss(0.2, 0.9, u)
        layer(c, 1 - ss(0.0, 0.5, u), lambda: LA.q3(c, 'found', 1, 0, 0))
        hyper(c, 1 - f, 1 - f, 540 + (SQX - 540) * f, 108 + (SQY - 108) * f, 0.4 + 0.6 * f, glyphs=ss(0.8, 1.0, u)); return
    if kind == 'case': square_obj(c)
    elif kind == 'hold':                                            # the two states with one mark on, lit in turn
        square_obj(c); P_ = (sq_pts(0)[1], sq_pts(0)[2])[int(tb / 1.0) % 2]
        circ(c, P_[0], P_[1], 9, GOLD, win(tb % 1.0, 0.0, 1.0, 0.25), 1.4)
    elif kind == 'show': square_obj(c, ss(0.3, 0.56, u), ss(0.04, 0.2, u), ss(0.64, 0.84, u))
    else: square_obj(c, 1, 1, 1)

def q5(c, kind, u, tb, tq):
    p00, p10, p01, p11 = sq_pts(0)[0], sq_pts(0)[1], sq_pts(0)[2], sq_pts(0)[3]
    if kind == 'title': square_obj(c, 1 - ss(0.15, 0.85, u), 1, 1); return
    def first(a, e):                                                # the first step: exchange the two marks; each level goes to one level
        darrow(c, p01, p10, VIOLET, a); circ(c, p00[0], p00[1], 8, VIOLET, 0.8 * a, 1.1); circ(c, p11[0], p11[1], 8, VIOLET, 0.8 * a, 1.1)
        for L in range(3): circ(c, GX - 20, GY(L), 5.5, GOLD, e, 1.3)
        text(c, 'each level goes to one level', 540, 262, 10.5, GOLD, e, 'c')
    if kind == 'case':
        square_obj(c, 0, 1, 1); first(ss(0.05, 0.3, u), ss(0.45, 0.65, u)); return
    if kind in ('hold', 'show'):
        square_obj(c, 0, 1, 1); a = ss(0.2, 0.7, u) if kind == 'hold' else 1.0
        if kind == 'hold': first(1 - ss(0.0, 0.2, u), 1 - ss(0.0, 0.2, u))         # it withdraws as the second step arrives
        darrow(c, p00, p10, CYAN, a); darrow(c, p01, p11, CYAN, a)
        if kind == 'hold':
            for P_ in (p10, p01): circ(c, P_[0], P_[1], 5, WARM, ss(0.45, 0.85, u), fill=True)   # the two states of level one
        if kind == 'show':
            f = ss(0.15, 0.45, u); e = ss(0.4, 0.6, u)
            for src, dst in ((p10, p00), (p01, p11)): circ(c, src[0] + (dst[0] - src[0]) * f, src[1] + (dst[1] - src[1]) * f, 5, WARM, 1.0, fill=True)
            arrow(c, GX - 24, GY(1) + 5, GX - 24, GY(0) - 6, WARM, e, 1.5); arrow(c, GX - 24, GY(1) - 5, GX - 24, GY(2) + 6, WARM, e, 1.5)
            text(c, 'the level is torn: no rule', 540, 262, 10.5, WARM, e, 'c')
        return
    if kind == 'show2': LV.C1(c, tb)
    elif kind == 'show3': LA.q2(c, 'show', u, tb, tb)
    elif kind == 'show4': LA.q5(c, 'show2', u, tb, tb)
    elif kind == 'found': LA.q5(c, 'found', u, tb, tb)
    else:
        layer(c, 1 - ss(0.0, 0.35, u), lambda: LA.q5(c, 'found', 1, 0, 0)); layer(c, ss(0.15, 0.5, u), lambda: LA.dial(c, 170, 175, 62, 12, 0, frac=step(tb / 0.9)))

# ------------------------------------------------------------ the dial becomes a turn of water
CHX, CHY, CHK = 470.0, 172.0, 148.0
def chart_draw(c, a, i, cx=CHX, cy=CHY, centre=0.0, others=1.0, r_main=None):
    uu, ww, vv, P = TURNS[0.35]
    circ(c, cx, cy, 0.5 * CHK, SILVER, 0.7 * a * others, 1.0, dash=(3, 4))
    for a_ in (0.2, 0.45): circ(c, cx, cy, a_ * CHK, CYAN, 0.45 * a * others, 0.9)
    r = 0.35 * CHK if r_main is None else r_main
    circ(c, cx, cy, r, CYAN, 0.85 * a, 1.1)
    sc = r / (0.35 * CHK)
    px, py = cx + (along(uu, i) - 0.5) * CHK * sc, cy - along(vv, i) * CHK * sc
    circ(c, px, py, 3, WH, a, fill=True)
    if centre > 0: circ(c, cx, cy, 2.8, GOLD, centre * a, fill=True)
    return px, py

def vessel_draw(c, a, i, tq, cx=170.0, ring=0.0, mirror=0.35, dots=False):
    uu, ww, vv, P = TURNS[0.35]
    vessel(c, a, cx, LA.VY, LA.VRX, LA.VRY, ring=False); streamlines(c, a, tq * 0.7, cx, LA.VY, LA.VRX, LA.VRY, dots=dots)
    x, y = sect(uu, ww, cx, LA.VY, LA.VRX, LA.VRY, 1)
    xi, yi = along(x, i), along(y, i)
    for j in range(1, 26): circ(c, along(x, i - j), along(y, i - j), 1.2, WH, 0.5 * a * (1 - j / 26), fill=True)
    circ(c, xi, yi, 3, WH, a, fill=True)
    seg(c, cx - LA.VRX, LA.VY, cx + LA.VRX, LA.VY, VIOLET, mirror * a, 0.9, dash=(3, 4))
    for sd in (1, -1): circ(c, cx + sd * LA.VRX / math.sqrt(2), LA.VY, 3.2, GOLD, ring * a, fill=True)
    return xi, yi

def q6(c, kind, u, tb, tq):
    i = (tq * 0.16 % 1.0) * 240
    def above(s_, e):                                               # the midplane seen from above: one ring divides it into equal areas
        tx, ty, R_ = 470.0, 172.0, 74.0
        circ(c, tx, ty, R_, SILVER, 0.7 * s_, 1.0); circ(c, tx, ty, R_ / math.sqrt(2), CYAN, 0.16 * s_, fill=True); circ(c, tx, ty, R_ / math.sqrt(2), GOLD, s_, 1.3)
        text(c, 'from above', tx, ty - R_ - 10, 10.5, SILVER, 0.8 * s_, 'c'); text(c, 'rising', tx, ty + 4, 10.5, CYAN, s_, 'c'); text(c, 'falling', tx + 62, ty + 4, 9.5, SILVER, s_, 'c')
        text(c, 'equal areas', tx, ty + R_ + 18, 11, GOLD, e, 'c')
    if kind == 'title':
        f = ss(0.1, 0.85, u); cx, cy, r = 170 + (CHX - 170) * f, 175 + (CHY - 175) * f, 62 + (0.35 * CHK - 62) * f
        for j in range(12):
            g = -math.pi / 2 + 2 * math.pi * j / 12
            seg(c, cx + (r - 5) * math.cos(g), cy + (r - 5) * math.sin(g), cx + r * math.cos(g), cy + r * math.sin(g), SILVER, 0.85 * (1 - ss(0.0, 0.5, u)), 1.2)
        px, py = chart_draw(c, 1, i, cx, cy, others=ss(0.6, 1.0, u), r_main=r)
        g0 = -math.pi / 2 + 2 * math.pi * step(_BD(5)[-1] / 0.9) / 12; gp = math.atan2(py - cy, px - cx); m = ss(0.0, 0.3, u)      # the hand turns from where the dial left it to the parcel, and becomes it
        g = g0 + ((gp - g0 + math.pi) % (2 * math.pi) - math.pi) * m; hl = (r - 8) + (math.hypot(px - cx, py - cy) - (r - 8)) * m
        seg(c, cx, cy, cx + hl * math.cos(g), cy + hl * math.sin(g), CYAN, 1 - ss(0.3, 0.7, u), 1.6); return
    if kind == 'case': LV.C2(c, tb); return
    if kind == 'hold':
        a = 1.0; hold = True                                           # parcels on every surface circle one ring, which appears
        p = chart_draw(c, 1, i); q = vessel_draw(c, a, i, tq, ring=ss(0.45, 0.9, u) if hold else 0.0, dots=hold)
        seg(c, q[0], q[1], p[0], p[1], SILVER, 0.16 * a, 0.8, dash=(2, 5)); return
    if kind == 'show':
        vessel_draw(c, 1, i, tq, ring=1.0); layer(c, 1 - ss(0.0, 0.15, u), lambda: chart_draw(c, 1, i))
        above(ss(0.18, 0.42, u), ss(0.5, 0.7, u)); return
    a = ss(0.0, 0.2, u) if kind == 'show2' else 1.0
    if kind == 'show2': above(1 - ss(0.0, 0.08, u), 1 - ss(0.0, 0.08, u))          # the view from above leaves as the chart returns
    vessel_draw(c, 1, i, tq, ring=1, mirror=0.35 + 0.5 * a); layer(c, a, lambda: chart_draw(c, 1, i, centre=1))
    text(c, 'mirror plane', 170 - LA.VRX + 4, LA.VY - 5, 9.5, VIOLET, 0.9 * a)
    text(c, 'the vessel in section', 170, LA.VY + LA.VRY + 14, 10.5, SILVER, 0.8, 'c'); text(c, 'the chart: every turn a circle', CHX, CHY + 0.5 * CHK + 20, 10.5, SILVER, 0.8 * a, 'c')

def q7(c, kind, u, tb, tq):
    tw = tq + sum(_BD(6)); i = (tw * 0.16 % 1.0) * 240               # the water of Q6 goes on turning: its clock is not reset
    if kind == 'title':
        f = ss(0.1, 0.9, u); g = 1 - ss(0.0, 0.4, u)
        layer(c, g, lambda: chart_draw(c, 1, i, centre=1))
        vessel_draw(c, 1, i, tw, cx=170 + (CX - 170) * f, ring=1 - ss(0.3, 0.9, u), mirror=0.35 + 0.5 * g)
        text(c, 'mirror plane', 170 - LA.VRX + 4, LA.VY - 5, 9.5, VIOLET, 0.9 * g); text(c, 'the vessel in section', 170, LA.VY + LA.VRY + 14, 10.5, SILVER, 0.8 * g, 'c')
        text(c, 'the chart: every turn a circle', CHX, CHY + 0.5 * CHK + 20, 10.5, SILVER, 0.8 * g, 'c'); return
    if kind == 'case':                                              # the turning water gives way to a liquid at rest
        xfade(c, ss(0.0, 0.12, u), lambda: vessel_draw(c, 1, i, tw, cx=CX, ring=0.0), lambda: LA.q7(c, kind, u, tb, tq)); return
    if kind == 'show2':                                             # the even liquid gives way to the warmed one
        xfade(c, ss(0.0, 0.1, u), lambda: LA.q7(c, 'show', 1.0, tb, tq), lambda: LA.q7(c, kind, u, tb, tq)); return
    LA.q7(c, kind, u, tb, tq)

def q8(c, kind, u, tb, tq):
    if kind == 'show3': LV.C3(c, tb)
    elif kind in ('found', 'open'): LV.C3(c, LV.C3.dur, False)          # the study at rest under the finding
    else: LA.q8(c, kind, u, tb, tq)

def q9(c, kind, u, tb, tq):
    if kind == 'show': LV.C4(c, tb); return
    if kind in ('found', 'open'): LV.P4.content(c, 43.0, 1.0, True); return   # the junction at rest, read as NAND
    if kind == 'fold':
        LA.q9(c, 'show', u, tb, tq); a = ss(0.08, 0.3, u)
        for k, lab in enumerate(('none on', 'one on', 'both on')):
            seg(c, 470 - 7, 250 - 50 * k, 470 + 7, 250 - 50 * k, GOLD, a, 2.0); text(c, lab, 506, 254 - 50 * k, 11, GOLD, a)
        x0, y0, h = 52.0, 298.0, 44.0
        line(c, [(x0, y0), (x0 + h, y0), (x0 + h, y0 - h)], CYAN, 0.8 * a, 1.1, close=True); seg(c, x0, y0, x0 + h, y0 - h, VIOLET, 0.7 * a, 1.0, dash=(3, 3))
        for P_ in ((x0, y0), (x0 + h, y0), (x0 + h, y0 - h)): seg(c, P_[0] - 5, P_[1] - 5, P_[0] + 5, P_[1] + 5, GOLD, a, 1.6)
        text(c, 'the folded square', x0 + h + 10, y0 - 16, 9.5, SILVER, 0.85 * a); return
    if kind == 'tree':
        layer(c, 1 - ss(0.0, 0.2, u), lambda: LV.C4(c, LV.C4.dur, False)); NP.D3(c, 0.03 + 0.74 * u, tb, NP.TESS); return
    LA.q9(c, kind, u, tb, tq)

# ------------------------------------------------------------ A12: averaging as convergence, cancellation as cancellation
_r2 = np.random.default_rng(9)
PH2 = _r2.random((160, 2)) * 2 * math.pi
def _g(psi_, scale=0.05):
    F = np.cos(PH2[:, 0]) + np.cos(PH2[:, 1]) + np.cos(PH2[:, 0] + PH2[:, 1] + psi_); return -scale * F ** 3
MEANS = np.array([_g(2 * math.pi * 2 * k / 120).mean() for k in range(121)])

def q12(c, kind, u, tb, tq):
    if kind == 'b7':                                                 # study 5: returns gathered one by one, at three offsets
        LV.C5(c, tb); P5 = LV.P5
        a = ss(0.0, 0.3, tb) * (1 - ss(1.3, 2.0, tb))                 # the arc of the beat before is the axis the returns land on: it straightens into place
        if a > 0:
            lam = ss(0.2, 1.3, tb); mix = lambda p, q: (p[0] + (q[0] - p[0]) * lam, p[1] + (q[1] - p[1]) * lam)
            line(c, [mix((CX + 230 * math.sin(q), 318 - 230 * math.cos(q)), (P5.AXZ + (P5.AX1 - P5.AXZ) * q / 0.6, P5.AY)) for q in np.linspace(-0.6, 0.6, 50)], CYAN, 0.45 * a, 1.0)
            p0, p1 = mix((CX, 318 - 230 - 14), (P5.AXZ, P5.AY - 62)), mix((CX, 318 - 230 + 14), (P5.AXZ, P5.AY + 8)); seg(c, p0[0], p0[1], p1[0], p1[1], SILVER, 0.85 * a, 1.0, dash=(3, 3))
        text(c, 'to leading order, averaged over returns that share ψ', P5.AXZ, 304, 9.5, SILVER, 0.8 * ss(1.5, 2.5, tb), 'c', TFI); return
    if kind == 'b10':
        f1, f2, f3 = ss(0.08, 0.26, u), ss(0.36, 0.54, u), ss(0.62, 0.84, u)
        for x, lab in ((200, 'shifted coordinates'), (440, 'unshifted coordinates')):
            rect(c, x - 100, 84, x + 100, 250, SILVER, 0.5, 1.0, r=6); seg(c, x - 70, 180, x + 70, 180, SILVER, 0.6, 1.0); text(c, lab, x, 104, 11, WH, 0.95, 'c')
        LA.bar(c, 200, 180, 56 * f1, GOLD, 0.95, 30); text(c, 'the relation is present', 200, 236, 10.5, GOLD, f1, 'c')
        LA.bar(c, 425, 180, 56 * f1 * (1 - f3), GOLD, 0.95, 26); LA.bar(c, 455, 180, -56 * f2 * (1 - f3), VIOLET, 0.95, 26)
        text(c, 'a second term, equal and opposite', 440, 236, 10.5, VIOLET, f2 * (1 - ss(0.56, 0.62, u)), 'c'); text(c, 'they cancel: absent at this order', 440, 236, 10.5, SILVER, ss(0.7, 0.86, u), 'c')
        seg(c, 425 - 13, 180, 455 + 13, 180, GOLD, f3, 2.2); return
    LB.q12(c, kind, u, tb, tq)

def q13(c, kind, u, tb, tq):
    if kind == 'recap':
        a = ss(0.0, 0.1, u)                                             # it no longer ends LOGOS: the synthesis dissolves in over it, and the culmination follows
        layer(c, a, lambda: acts_swap(c, u, tq, 170, 150, 86, 86 * NP.ETA, 268))
        draw_map(c, ALLG, x=350, y=112, s=3.0, labels=1, a=a); return
    LB.q13(c, kind, u, tb, tq)

def q11(c, kind, u, tb, tq):
    """One exchange in one place, carried in turn by two vessels, two pendulums, two sites of a lattice. The state held (gold) is the same."""
    x = (tq / 3.0) % 2.0; q_1, q_2 = LA.aq.exchange_motion(x); en1 = 0.5 * (1 + math.cos(math.pi * x))
    def label(s): text(c, s, CX, 196, 10.5, SILVER, 0.85, 'c')
    def vessels():
        for px, q_ in ((250, q_1), (390, q_2)): oval(c, px, 126, 36, 22, CYAN, 0.9, 1.1); circ(c, px + 22 * q_, 126, 3.5, CYAN, 1, fill=True)
        label('vessels of water')
    def pendulums():
        for px, q_ in ((250, q_1), (390, q_2)):
            bx, by = px + 84 * math.sin(0.55 * q_), 78 + 84 * math.cos(0.55 * q_)
            seg(c, px, 78, bx, by, SILVER, 0.8, 1.1); circ(c, bx, by, 8, CYAN, 1, fill=True)
        seg(c, 250, 78, 390, 78, SILVER, 0.7, 1.1); seg(c, 250, 100, 390, 100, SILVER, 0.5, 1.0, dash=(3, 3)); label('pendulums')
    def lattice():
        for i_ in range(7):
            for j_ in range(3):
                held = en1 if (i_, j_) == (2, 1) else ((1 - en1) if (i_, j_) == (4, 1) else None)
                if held is None: circ(c, CX + 35 * (i_ - 3), 126 + 30 * (j_ - 1), 2.6, CYAN, 0.28, fill=True)
                else: circ(c, CX + 35 * (i_ - 3), 126 + 30 * (j_ - 1), 3 + 6 * held, CYAN, 0.35 + 0.65 * held, fill=True)
        label('a lattice of states')
    def kept():
        rect(c, 110, 222, 110 + 120 * en1, 232, GOLD, 0.9, fill=True); rect(c, 410, 222, 410 + 120 * (1 - en1), 232, GOLD, 0.9, fill=True)
        text(c, 'state held', CX, 231, 10, SILVER, 0.8, 'c')
        for i_ in range(min(8, int(tq / 3.0))):
            xx = 244 + 20 * i_
            rect(c, xx, 258, xx + 14, 266, GOLD, 0.9, 1.0, fill=bool(i_ % 2 == 0))
        text(c, 'after each period the state has changed sides', CX, 286, 10, SILVER, 0.8 * ss(3.0, 4.0, tq), 'c')
    carrier_swap(c, (tq - 2.0) / 21.0, [vessels, pendulums, lattice], kept)

import logos_v as LV, logos_t as LT
VIS2 = {17: LT.transit, 0: pro, 1: q1, 2: q2, 3: q3, 4: q4, 5: q5, 6: q6, 7: q7, 8: q8, 9: q9, 10: LA.q10, 11: q11, 12: q12, 13: q13}
import seeds as SEEDS
VIS2.update(LV.VIS)
CUSTOM_TITLE = {1, 2, 3, 4, 5, 6, 7}
FIRST = {1: 0, 6: 1, 9: 2, 12: 3, 14: 4, 21: 5}
QSTART = {}
for e in tl.LOGOS: QSTART.setdefault(e[3]['n'], e[0])
NOTATION = {(2, 'found'): [('2 × 2 × 2 × 2 = 16', 0)], (3, 'found'): [('2ⁿ', 0)], (4, 'found'): [('classes  ≤  entries', 0)],
            (5, 'show4'): [('f  =  D ∘ Φ ∘ E  =  ', 0), ('D', 1), (' ∘ ', 0), ('Φ', 1), (' ∘ ', 0), ('E', 1)], (5, 'found'): [('π ∘ F  =  ', 0), ('F', 1), (' ∘ π', 0)],
            (6, 'show2'): [('Ψ = u(1 − u − w²)          (u − ½)² + v² = a²', 0)], 
            (10, 'show'): [('(program, y)  ↦  (program, y ⊕ f(x))', 0)]}
NOTE2 = dict(LB.NOTE, p1='orientation: the phenomenon', p2='orientation: three acts', p3='orientation: what is kept', p4='orientation: the map of the film', p5='the map goes to its corner',
             t1='the turn, its seam, one constant of its shape', t2='the carrier recedes; what is kept stays', t3='correspondence, by a cut', fold='the fold returns, performed by water', tree='corners become the addresses of a program', recap='the opening image, now read', show4='shown, fourth view')

def notation(c, toks, a, y=300.0, size=13.5):
    f = skia.Font(TF, size); wd = sum(f.measureText(s) for s, _ in toks); x = CX - wd / 2
    rect(c, x - 10, y - size - 4, x + wd + 10, y + 6, INK, 0.7 * a, fill=True, r=4)
    for s, barred in toks:
        w_ = f.measureText(s); text(c, s, x, y, size, WH, a)
        if barred: seg(c, x + 1, y - size + 1.5, x + w_ - 1, y - size + 1.5, WH, a, 1.0)
        x += w_

XFADE = {(5, 'show2'): (0.8, 0.8), (6, 'case'): (0.9, 0.9), (8, 'show3'): (0.8, 0.0), (12, 'b7'): (0.5, 0.8), (17, 't1'): (1.0, 0.0)}      # seconds of dissolve from the beat before, and into the beat after
for _k, _c in LV.CLIPS.items(): assert abs(next(e[1] for e in tl.LOGOS if (e[3]['n'], e[2]) == _k) - _c.dur) < 1e-6, (_k, _c.dur)
# a beat whose whole picture replaces the one before does so by a dissolve, never by a bare cut (the one designed cut is t3, with its dashed ghost)
XFADE.update({(0, 'p4'): (0.8, 0.0), (0, 'p5'): (0.6, 0.0), (5, 'show4'): (0.8, 0.0), (8, 'show2'): (0.8, 0.0), (10, 'cards'): (0.8, 0.0), (13, 'recap'): (1.0, 0.0)})
XFADE.update({(12, 'b%d' % _k): (0.8, 0.0) for _k in (2, 3, 4, 5, 6, 9, 10, 11, 12)})
import logos_x as LX                                                # the architecture strand: its beats stand in front of each scene's own
VIS2 = {_n: LX.route(_n, _f) for _n, _f in VIS2.items()}; XFADE.update(LX.XFADE); NOTE2.update(LX.NOTES)
import logos_y as LY                                                # architecture as expression: further beats, two scenes of Part V, the synthesis
VIS2.update(LY.SCENES); VIS2 = {_n: LY.route(_n, _f) for _n, _f in VIS2.items()}; XFADE.update(LY.XFADE); NOTE2.update(LY.NOTES); NOTATION.update(LY.NOTATION)
import logos_z as LZ                                                # the final culmination: the general machine, two arrangements of one automaton, Rule 30
VIS2.update(LZ.SCENES); XFADE.update(LZ.XFADE); NOTE2.update(LZ.NOTES); NOTATION.update(LZ.NOTATION)
HEAD = LZ.HEAD                                                      # (scene, beat) -> how much of the header, title and corner map is shown, as a function of u

def draw_beat(c, e, u, tb):
    n_ = e[3]['n']
    if e[2].startswith('seed'): SEEDS.draw(c, e[2], u, tb)
    else: VIS2[n_](c, e[2], u, min(tb, e[1]) if n_ in LV.VIS else tb, e[0] + tb - QSTART[n_])      # tb may run past the beat's end: under a dissolve the picture that leaves keeps moving (a study stops at its end)

_idx = [0]
def frame_logos(t, T):
    L = tl.LOGOS; i = _idx[0]
    if not (L[i][0] <= t < L[i][0] + L[i][1]):
        i = next((k for k, e in enumerate(L) if e[0] <= t < e[0] + e[1]), len(L) - 1); _idx[0] = i
    t0, dur, kind, q, bi, words = L[i]
    n = q['n']; u = min(1.0, max(0.0, (t - t0) / dur)); tb = t - t0; tq = t - QSTART[n]
    c = SURF.getCanvas(); ground(c)
    if kind == 'title' and n not in CUSTOM_TITLE:
        pe, ne = L[i - 1], L[i + 1]
        xfade(c, ss(0.1, 0.9, u), lambda: draw_beat(c, pe, 1.0, pe[1] + tb), lambda: VIS2[n](c, ne[2], 0.0, 0.0, tq))
    elif (n, kind) in XFADE:
        tin, tout = XFADE[(n, kind)]; pe, ne = L[i - 1], L[min(i + 1, len(L) - 1)]; g0, g1 = 1 - ss(0.0, tin, tb), ss(dur - tout, dur, tb)
        cur = lambda: VIS2[n](c, kind, u, tb, tq)
        if g0 > 0: xfade(c, 1 - g0, lambda: draw_beat(c, pe, 1.0, pe[1] + tb), cur)
        elif g1 > 0: xfade(c, g1, cur, lambda: draw_beat(c, ne, 0.0, 0.0))
        else: cur()
    elif kind.startswith('seed'):                                    # a seed fades itself in and out over 6% of its beat: the pictures either side dissolve with it
        pe, ne = L[i - 1], L[i + 1]
        g0 = 0.0 if XFADE.get((pe[3]['n'], pe[2]), (0, 0))[1] > 0 else 1 - ss(0.0, 0.06, u)
        g1 = 0.0 if XFADE.get((ne[3]['n'], ne[2]), (0, 0))[0] > 0 else ss(0.94, 1.0, u)
        if g0 > 0: layer(c, g0, lambda: draw_beat(c, pe, 1.0, pe[1] + tb))
        if g1 > 0: layer(c, g1, lambda: draw_beat(c, ne, 0.0, 0.0))
        SEEDS.draw(c, kind, u, tb)
    else:
        VIS2[n](c, kind, u, tb, tq)
    if n >= 1:
        pq = L[i - 1][3] if bi == 0 else q                               # the scene before, while this scene's first beat is on
        ho, hi = (1 - ss(0.0, 0.6, tb), ss(0.3, 0.9, tb)) if bi == 0 else (0.0, 1.0)      # its header leaves in 0.6 s; this scene's arrives
        hend = HEAD[(n, kind)](u) if (n, kind) in HEAD else 1.0                          # in the last beats the header, the title and the map withdraw
        if bi == 0 and (pq['n'], L[i - 1][2]) in HEAD: ho *= HEAD[(pq['n'], L[i - 1][2])](1.0)
        for s0, s1, hx, hal, han in ((tl.PARTS[pq['part']] if pq['n'] >= 1 else '', tl.PARTS[q['part']], 14, 0.55, 'l'), (pq['prov'], q['prov'], W - 14, 0.6, 'r')):
            if s0 == s1: text(c, s1, hx, 18, 9.5, SILVER, hal * hend, han)
            else: text(c, s0, hx, 18, 9.5, SILVER, hal * ho, han); text(c, s1, hx, 18, 9.5, SILVER, hal * hi * hend, han)
        st0, pulse0 = map_state(pq['n']) if pq['n'] >= 1 else (ALL0, ())
        if kind == 'recap': draw_map(c, st0, pulse0, T, a=ho)          # the corner map leaves; the recap draws its own
        elif bi == 0 and pq['n'] == 13: draw_map(c, *map_state(n), T, a=hi)          # and comes back to its corner after it
        elif hend < 1: draw_map(c, *map_state(n), T, a=hend)
        elif bi == 0:                                                  # the map fills: only the boxes that change cross-fade, over one second
            st, pulse = map_state(n); ch = [k for k in DONE if st0[k] != st[k] or (k in pulse0) != (k in pulse)]; m = ss(0.2, 1.2, tb)
            draw_map(c, st, pulse, T, only=[k for k in DONE if k not in ch])
            draw_map(c, st0, pulse0, T, a=1 - m, only=ch); draw_map(c, st, pulse, T, a=m, only=ch)
        else: draw_map(c, *map_state(n), T)
        tsz = lambda s_: min(14.5, 14.5 * 408.0 / max(1.0, skia.Font(TF, 14.5).measureText(s_)))          # a long title stays clear of the map
        if bi == 0 and pq['n'] >= 1 and pq['n'] != 13: text(c, pq['title'], CX, 46, tsz(pq['title']), WH, 0.92 * ho, 'c')          # the recap shows no title, so none leaves after it
        text(c, q['title'], CX, 46, tsz(q['title']), WH, 0.0 if kind == 'recap' else (0.92 * ss(0.25, 0.85, u) if kind == 'title' else 0.92 * hi * hend), 'c')
        if kind == 'title' and n in FIRST: text(c, 'Part ' + tl.PARTS[FIRST[n]], CX, 68, 11, GOLD, win(u, 0.0, 1.0, 0.2), 'c')
    if (n, kind) in NOTATION: notation(c, NOTATION[(n, kind)], (ss(0.5, 0.68, u) if kind != 'found' else ss(0.05, 0.3, u)) * (1 - ss(1 - min(0.12, 0.8 / dur), 1.0, u)))
    a = win(u, 0.0, 1.0, min(0.12, 0.8 / dur))
    if kind == 'found': col, s = GOLD, words
    elif kind == 'open': col, s = SILVER, '→  ' + words
    else: col, s = WH, words
    if s: wrap(c, s, CX, 324, 596, 12.5, col, 0.95 * a, 'c', 1.3, TFI if kind == 'open' else None)
    note = LV.NOTES.get(kind) or NOTE2.get(kind, 'A12, beat %s of 12' % kind[1:] if kind.startswith('b') else kind)
    slug(c, T, 'LOGOS · understanding', 'Prologue · what you are watching' if n == 0 else ('Passage · from the return to what can be done with it' if n == 17 else ('Synthesis · the four beginnings in one organization' if n == 20 else ('Culmination · %s' % q['title'] if n >= 21 else 'Q%d · %s' % (n, q['title'])))), note)

def grab():
    return SURF.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
