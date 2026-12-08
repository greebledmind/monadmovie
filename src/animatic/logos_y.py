"""The architecture vocabulary of LOGOS, and its return in Part V and the second NOUS.

logos_x.py lets a carrier leave and a machine arrive after each demonstration. This module develops what those machines
are made of, each time out of an object the film has already drawn:

    xa0f    Q5   a reading without a rule: the small register must consult the large one          dependency; A0(a) failing
    xkinds  Q5   one system held whole, re-expressed and brought back, read, kept with a rule      the four stances
    xves    Q6   the vessel as an interior: state, rule, wall, one place of reading; then water    interior and boundary
    xsim    Q8   a machine that follows the motion, and one that carries out its map               simulating and expressing
    xctl    Q10  one operation, and the order and selection of several                             control and composition
    xmem    Q10  cells that work and a cell that keeps                                             memory and persistence
    xrev    Q10  a map in which every state has one source; a map that merges two                  reversibility, apart from energy
    xfde    Q11  three carriers, three roads, one function                                         f = D ∘ Φ ∘ E
    cons    18   shares in whole units, every remainder carried: a total kept exactly              conservation (A24(b))
    cyc     19   eight points, a tree of seven, twenty-one cycles as independent digits            graph geometry and cycle space (A26(a))
    arch    20   the first distinction, product, reading and exchange inside one organization      the synthesis

Part V's three scenes open from the instruments in logos_x (xo14, xo15, xo16), and the second NOUS recognizes the architecture
through logos_x.n2_expr; this module adds neither (see the note at the end).

Behaviours, one for each kind of relation (see AGENTS.md, "Visual grammar"):
an exact identity stays where it is; an invertible re-expression travels and comes back; a reading merges what it
cannot tell apart and does not come back; what is kept steps by gold arrows over a ghost of the whole.

Every beat checks its mathematics before it draws. Sources: A0, A1-A4, A14, A20(d), A24(b), A26(a) of the paper.
"""
import math, itertools
import numpy as np
import skia
from core import *
import aq, ext, tl
import logos_a as LA
import logos_v as LV
import logos_x as LX
import nous_panels as NP
P1, P3, P7, P8, P9 = LV.P1, LV.P3, LV.P7, LV.P8, LV.P9
WH = (255, 255, 255)
steps, lerp, cell, roll, stage, swap, pulse = LX.steps, LX.lerp, LX.cell, LX.roll, LX.stage, LX.swap, LX.pulse      # the three words (LX.strata) are not used here: after xreg they are kept for xmodes alone
DUR = {(e[3]['n'], e[2]): e[1] for e in tl.LOGOS}
START = {(e[3]['n'], e[2]): e[0] - next(x[0] for x in tl.LOGOS if x[3] is e[3]) for e in tl.LOGOS}


def _lc():
    import logos_c; return logos_c

def dashed(c, pts, col, a, w=1.0, dash=(3, 3)):
    if a <= 0 or len(pts) < 2: return
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    pt = paint(col, a, w); pt.setPathEffect(skia.DashPathEffect.Make(list(dash), 0)); c.drawPath(p, pt)

def label(c, s, x, y, a=1.0, col=SILVER, size=9.0, align='c'):
    text(c, s, x, y, size, col, 0.8 * a, align, TFI)

def digit(c, s, x, y, a=1.0, size=10.5, col=WH):
    text(c, s, x, y + 0.36 * size, size, col, a, 'c', TFM)


# ------------------------------------------------------------ xa0f (Q5): a reading with no rule of its own
F_X = [6, 11, 4, 9, 2]; F_H = [P1.half(x) for x in F_X]             # the followed state, and the half it lies in (1: lower)
assert not aq.has_reduced_rule(range(12), P1.F, P1.half) and all(P1.F(a) == b for a, b in zip(F_X, F_X[1:])) and F_H == [1, 1, 0, 1, 0]
A0F_T = (2.6, 5.2, 9.6, 11.6)
A0F_WIRE = (7.2, 8.6)
HY = (P1.SY - 22.0, P1.SY + 22.0)                                    # the small register: upper, lower

def _arc(c, k0, k1, r, col, a, w, dash=None):
    pts = [P1.pos(k, r) for k in np.linspace(k0, k1, 40)]
    if dash: dashed(c, pts, col, a, w, dash)
    else: line(c, pts, col, a, w)

def _a0f_reading(c, a=1.0):
    """The reading: which half. Gold, as every reading's classes are."""
    _arc(c, -0.35, 5.35, P1.R - 18, GOLD, 0.9 * a, 1.6); _arc(c, 5.65, 11.35, P1.R - 18, GOLD, 0.9 * a, 1.6, (6, 4))
    label(c, 'upper', P1.DX, P1.DY - 48, a, GOLD, 9.5); label(c, 'lower', P1.DX, P1.DY + 56, a, GOLD, 9.5)
    for h, y in enumerate(HY):
        if h == 0: seg(c, P1.SX - 62, y, P1.SX - 46, y, GOLD, 0.9 * a, 1.6)
        else: seg(c, P1.SX - 62, y, P1.SX - 46, y, GOLD, 0.9 * a, 1.6, (6, 4))
        label(c, ('upper', 'lower')[h], P1.SX - 16, y + 3.5, a, SILVER, 9.5, 'r')

def xa0f(c, kind, u, tb, tq):
    p = steps(tb, A0F_T); wire = ss(*A0F_WIRE, tb); torn = ss(5.9, 6.7, tb)
    for k in range(12):
        x, y = P1.pos(k); rect(c, x - 8, y - 8, x + 8, y + 8, INK, 0.85, fill=True, r=2.5); cell(c, x, y, 1.0, 8.0); text(c, str(k), x, y + 2.9, 8, SILVER, 0.9, 'c', TFM)
    label(c, 'a register of twelve states', P1.DX, P1.DY + P1.R + 34, 1.0, SILVER, 9.5)
    x, y = P1.pos(6 + 5 * p); circ(c, x, y, 10, CYAN, 0.18, fill=True); rect(c, x - 10.5, y - 10.5, x + 10.5, y + 10.5, CYAN, 1.0, 1.8, r=3.5)
    _a0f_reading(c)
    label(c, 'what the reading keeps', P1.SX, P1.SY - P1.SR - 30, 0.95, SILVER, 9.5)
    for yy in HY: cell(c, P1.SX, yy, 1.0, 9.0)
    # the futures of 'lower': once to lower, once to upper
    loop = ss(3.2, 4.0, tb); col = lambda: GOLD if torn < 0.5 else WARM
    if loop > 0:
        pth = skia.Path(); pth.moveTo(P1.SX + 10, HY[1] - 4); pth.cubicTo(P1.SX + 34, HY[1] - 16, P1.SX + 34, HY[1] + 16, P1.SX + 11, HY[1] + 5); c.drawPath(pth, paint(col(), 0.9 * loop, 1.2))
        seg(c, P1.SX + 11, HY[1] + 5, P1.SX + 17, HY[1] + 3, col(), 0.9 * loop, 1.2); seg(c, P1.SX + 11, HY[1] + 5, P1.SX + 15, HY[1] + 10, col(), 0.9 * loop, 1.2)
    arrow(c, P1.SX + 14, HY[1] - 9, P1.SX + 14, HY[0] + 9, WARM, 0.95 * torn, 1.2, 4)
    label(c, 'alike before, apart after', P1.SX + 6, HY[1] + 34, torn * (1 - ss(8.4, 9.2, tb)), WARM, 9.5)
    # the small register: stepped alone it stays on 'lower'; with the wire it is only a reading of the large one
    ya = HY[1]; yt = lerp([HY[h] for h in F_H], p); y2 = ya + (yt - ya) * ss(8.0, 8.8, tb)
    circ(c, P1.SX, y2, 9, GOLD, 0.22 * (1 - wire), fill=True); circ(c, P1.SX, y2, 4.6, GOLD, 1 - wire, fill=True); circ(c, P1.SX, y2, 4.6, CYAN, wire, fill=True)
    circ(c, P1.SX, y2, 8.5, WARM, torn * (1 - ss(7.6, 8.4, tb)), 1.3)
    wx0, wy0, wx1, wy1 = P1.DX + P1.R + 18, P1.DY + 6, P1.SX - 74, P1.SY + 4
    if wire > 0:
        arrow(c, wx0, wy0, wx0 + (wx1 - wx0) * wire, wy0 + (wy1 - wy0) * wire, CYAN, 0.85, 1.2, 5); label(c, 'consults', (wx0 + wx1) / 2, wy0 - 7, wire, SILVER, 9.5)
        for t0 in A0F_T[2:]: pulse(c, wx0, wy0, wx1, wy1, ss(t0 + 0.2, t0 + 0.9, tb))
    for i, (s, al, cl) in enumerate((('x ← x + 5      mod 12', ss(0.4, 1.2, tb), WH), ('h = half of x', ss(0.8, 1.6, tb), WH))):
        text(c, s, 432, 252 + 16 * i, 10, cl, 0.92 * al, 'l', TFM)
    text(c, 'h ← ?', 432, 284, 10, WARM, 0.95 * torn * (1 - ss(7.6, 8.2, tb)), 'l', TFM)
    text(c, 'h: read again at each step', 432, 284, 10, WH, 0.92 * ss(8.4, 9.2, tb), 'l', TFM)

# ------------------------------------------------------------ xkinds (Q5): four stances toward one system
assert all(aq.join12(*aq.split12(n)) == n for n in range(12)) and len({aq.split12(n) for n in range(12)}) == 12        # re-expressed, and back: nothing lost
assert all(sum(1 for n in range(12) if n % 3 == j) == 4 for j in range(3)) and aq.has_reduced_rule(range(12), P1.F, P1.pi3)
K_SEQ = [0, 5, 10, 3, 8]; assert all(P1.F(a) == b for a, b in zip(K_SEQ, K_SEQ[1:])) and [n % 3 for n in K_SEQ[2:]] == [1, 0, 2]
KC = (206.0, 182.0); KR = 74.0
K_WORDS = ('every state, each distinct', 'other coordinates, and back', 'a reading: classes only', 'what is kept, with its own rule')
K_AT = (0.0, 3.2, 8.8, 12.0)

def _k_ring(n, r=KR): g = math.radians(-90 + 30 * n); return KC[0] + r * math.cos(g), KC[1] + r * math.sin(g)
def _k_tab(n): return KC[0] - 60 + 40 * (n % 4), KC[1] - 40 + 40 * (n % 3)
def _k_class(j, r=32.0): g = math.radians(-90 + 120 * j); return KC[0] + r * math.cos(g), KC[1] + r * math.sin(g)

def xkinds(c, kind, u, tb, tq):
    m = ss(3.5, 5.1, tb) * (1 - ss(6.7, 8.3, tb)); f = ss(9.0, 11.0, tb); rule = ss(12.0, 12.8, tb)
    p = steps(tb, (0.7, 1.9), 0.8); pg = steps(tb, (13.2, 14.6), 0.8)
    circ(c, KC[0], KC[1], KR, SILVER, 0.3 * (1 - m) * (1 - 0.6 * f), 0.9)
    for col in range(4):                                             # the table of pairs: three by four
        for row in range(3):
            x, y = KC[0] - 60 + 40 * col, KC[1] - 40 + 40 * row; rect(c, x - 16, y - 16, x + 16, y + 16, SILVER, 0.35 * m, 0.9, r=3)
    if rule > 0:                                                     # the whole, still there beneath what is kept
        for n in range(12): x, y = _k_ring(n); circ(c, x, y, 2.4, CYAN, 0.26 * rule, fill=True)
        x, y = _k_ring(10 + 5 * pg); circ(c, x, y, 6.5, WH, 0.45 * rule, 1.1)
        xc, yc = _k_class(1 + 2 * pg); seg(c, x, y, xc, yc, GOLD, 0.4 * rule * (1 - win(tb, 13.2, 15.4, 0.3)), 0.9)
        for j in range(3):
            (x0, y0), (x1, y1) = _k_class(j), _k_class((j + 2) % 3); ux, uy = x1 - x0, y1 - y0; L = math.hypot(ux, uy); ux /= L; uy /= L
            arrow(c, x0 + ux * 9 - uy * 4, y0 + uy * 9 + ux * 4, x1 - ux * 9 - uy * 4, y1 - uy * 9 + ux * 4, GOLD, 0.7 * rule, 1.0, 4)
    for n in range(12):
        (x0, y0), (x1, y1), (x2, y2) = _k_ring(n), _k_tab(n), _k_class(n % 3)
        x, y = x0 + (x1 - x0) * m, y0 + (y1 - y0) * m; x, y = x + (x2 - x) * f, y + (y2 - y) * f
        circ(c, x, y, 3.4, CYAN, 1 - f, fill=True); circ(c, x, y, 3.4 + 1.4 * f, GOLD, f, fill=True)
        g = math.radians(-90 + 30 * n); ox, oy = (11 * math.cos(g)) * (1 - m) + 8 * m, (11 * math.sin(g) + 3) * (1 - m) - 5 * m
        text(c, str(n), x + ox, y + oy, 8, SILVER, 0.75 * (1 - ss(9.0, 9.8, tb)), 'c', TFM)
    for j in range(3): x, y = _k_class(j); circ(c, x, y, 8.5, GOLD, 0.8 * f, 1.2)
    # the state that is followed through all four
    (x0, y0) = _k_ring(5 * p); (x1, y1), (x2, y2) = _k_tab(10), _k_class(1 + 2 * pg)
    x, y = x0 + (x1 - x0) * m, y0 + (y1 - y0) * m; x, y = x + (x2 - x) * f, y + (y2 - y) * f
    circ(c, x, y, 6.5, WH, 0.95 * (1 - f), 1.2); circ(c, x, y, 9, GOLD, 0.22 * f, fill=True)
    ly = KC[1] + KR + 26; label(c, 'twelve', KC[0], ly, (1 - ss(0.0, 0.4, m)) * (1 - ss(0.0, 0.3, f))); label(c, 'three by four', KC[0], ly, ss(0.6, 1.0, m))
    label(c, 'three', KC[0], ly, ss(0.6, 1.0, f) * (1 - ss(0.0, 0.4, rule))); label(c, 'three, and the twelve beneath', KC[0], ly, ss(0.6, 1.0, rule))
    for i, w_ in enumerate(K_WORDS):
        t0 = K_AT[i]; t1 = K_AT[i + 1] if i < 3 else 99.0; on = ss(t0, t0 + 0.6, tb) * (1 - ss(t1, t1 + 0.6, tb)); seen = ss(t0, t0 + 0.6, tb)
        y = 134 + 31 * i; circ(c, 398, y - 4, 2.2, GOLD if i >= 2 else CYAN, 0.3 + 0.7 * on, fill=True)
        text(c, w_, 410, y, 11.5, WH, 0.26 + 0.42 * seen * (1 - on) + 0.69 * on, 'l')


# ------------------------------------------------------------ xves (Q6): the vessel as an interior
_uu, _ww, _vv, _P = NP.TURNS[0.35]
_TH = np.unwrap(np.arctan2(-np.asarray(_vv), np.asarray(_uu) - 0.5)); _SG = 1.0 if _TH[-1] > _TH[0] else -1.0
assert abs(abs(_TH[-1] - _TH[0]) - 2 * math.pi) < 0.2                # the chart point goes once round its circle in one turn (A3)
VX0, VR0, RING_R, VCX = 170.0, LA.VRX, 54.0, 240.0
V_OUT, V_BACK = (1.6, 5.2), (12.2, 14.6)

def _ves_i(tq): return (tq * 0.16 % 1.0) * 240
def _ves_theta(tq): L = _lc(); i = _ves_i(tq); return math.atan2(-NP.along(_vv, i), NP.along(_uu, i) - 0.5)
def _ves_turns(tq):
    """How many times the chart point has passed the place of reading (the top of its circle), as a rising number."""
    i = _ves_i(tq); k = int(i) % 240; fr = i - int(i); th = _TH[k] + (_TH[(k + 1) % 240] + (2 * math.pi * _SG if k == 239 else 0) - _TH[k]) * fr
    return _SG * (th + math.pi / 2 + _SG * 2 * math.pi * math.floor(tq * 0.16)) / (2 * math.pi)

def _ves_kept(c, tb, tq):
    """What the chart keeps of a turn: one circle, an angle on it, and the place where it is read."""
    L = _lc(); a = ss(0.2, 1.4, tb) * (1 - ss(14.7, 15.8, tb)); r = 0.35 * L.CHK; th = _ves_theta(tq)
    circ(c, L.CHX, L.CHY, r, GOLD, a, 1.5); px, py = L.CHX + r * math.cos(th), L.CHY + r * math.sin(th)
    seg(c, L.CHX, L.CHY, px, py, GOLD, a, 1.6); circ(c, px, py, 3.2, GOLD, a, fill=True); seg(c, L.CHX, L.CHY - r - 8, L.CHX, L.CHY - r + 8, GOLD, a, 2.0)
    _ves_still(c)

def _ves_still(c):
    """The gold the water's picture already had: the ring where the water is still, and the centre every turn circles."""
    for sd in (1, -1): circ(c, VX0 + sd * VR0 / math.sqrt(2), LA.VY, 3.2, GOLD, 1.0, fill=True)
    circ(c, L_CH()[0], L_CH()[1], 2.8, GOLD, 1.0, fill=True)

def L_CH(): L = _lc(); return L.CHX, L.CHY

def _ves_machine(c, tb, tq):
    th = _ves_theta(tq); t_in = tq - tb + V_OUT[1]
    for n in range(12): g = n * math.pi / 6; circ(c, VX0 + RING_R * math.cos(g), LA.VY + RING_R * math.sin(g), 1.6, SILVER, 0.6, fill=True)
    line(c, [(VX0 + RING_R * math.cos(th - _SG * q), LA.VY + RING_R * math.sin(th - _SG * q)) for q in np.linspace(0, 0.9, 16)], CYAN, 0.35, 1.2)
    x, y = VX0 + RING_R * math.cos(th), LA.VY + RING_R * math.sin(th); circ(c, x, y, 9, CYAN, 0.18, fill=True); circ(c, x, y, 4.2, CYAN, 1.0, fill=True)
    yw = LA.VY - VR0; rect(c, VX0 - 7, yw - 4, VX0 + 7, yw + 4, INK, 1.0, fill=True); rect(c, VX0 - 7, yw - 4, VX0 + 7, yw + 4, SILVER, 0.85, 1.0, r=1.5)
    seg(c, VX0 + 8, yw, VCX - 12, yw, GOLD, 0.8, 1.1); cell(c, VCX, yw, 1.0, 11.0)
    V, V0 = _ves_turns(tq), _ves_turns(t_in); n = int(math.floor(V) - math.floor(V0)); fr = V - math.floor(V)
    roll(c, VCX, yw, [str(k) for k in range(8)], max(0.0, n - 1 + ss(0.0, 0.07, fr)) if n >= 1 else 0.0, 1.0, 11.5)
    label(c, 'interior', VX0, LA.VY + 76, ss(5.4, 6.4, tb)); label(c, 'its state', VX0, LA.VY - 2, ss(6.2, 7.2, tb)); label(c, 'and its rule', VX0, LA.VY + 11, ss(6.2, 7.2, tb))
    label(c, 'wall', VX0 - 76, LA.VY + 82, ss(7.0, 8.0, tb)); label(c, 'a reading: one for each return', VCX + 16, yw + 3, ss(7.8, 8.8, tb), align='l')

def xves(c, kind, u, tb, tq):
    L = _lc(); g1, g2 = stage(tb, *V_OUT), stage(tb, *V_BACK); water = (1 - g1[0]) + g2[1]; mach = g1[1] * (1 - g2[0])
    layer(c, water, lambda: L.q6(c, 'found', 1.0, tb, tq))
    circ(c, VX0, LA.VY, VR0, SILVER, 0.5 * (1 - water), 1.1)         # the wall stays: the vessel's own outline, now a boundary
    layer(c, mach, lambda: _ves_machine(c, tb, tq)); _ves_kept(c, tb, tq)

# ------------------------------------------------------------ xsim (Q8): following the motion, or carrying out its map
SIM_N = 16
SIM_Q = [aq.exchange_motion(k / (SIM_N - 1.0)) for k in range(SIM_N)]
assert np.allclose(SIM_Q[0], (1, 0), atol=1e-9) and np.allclose(SIM_Q[-1], (0, 1), atol=1e-9)        # after one period the two have exchanged: the ends of the trajectory are the two sides of the map
SIM_X = lambda k: 44.0 + 16.6 * k
SIM_Y = (216.0, 256.0)
SIM_SWEEP = (4.4, 11.6)

def _sim_map(c, tb):
    ya, yb, hw = 124.0, 150.0, 10.0; X0, X1 = LX.EX_X0, LX.EX_X1; run = ss(12.2, 13.8, tb); after = ss(13.5, 14.1, tb)
    for (y0, y1, nm, v0, v1) in ((ya, yb, 'A', '1', '0'), (yb, ya, 'B', '0', '1')):
        seg(c, X0 + hw, y0, X1 - hw, y1, SILVER, 0.55, 1.0); rect(c, X0 - hw, y0 - 10, X0 + hw, y0 + 10, SILVER, 0.8, 1.0, r=2.5); text(c, nm, X0 - hw - 8, y0 + 4, 10.5, SILVER, 0.85, 'r')
        digit(c, v0, X0, y0); pulse(c, X0 + hw, y0, X1 - hw, y1, run)
        rect(c, X1 - hw, y0 - 10, X1 + hw, y0 + 10, SILVER, 0.8, 1.0, r=2.5); digit(c, v1, X1, y0, after)
    label(c, 'before', X0, 106, 0.75); label(c, 'after', X1, 106, 0.75); label(c, 'the map, carried out', (X0 + X1) / 2, 174)
    seg(c, X1 + 20, 142, P3.KX0 - 6, 142, SILVER, 0.35, 0.9, (2, 4))

def _sim_motion(c, tb):
    a = ss(1.6, 3.2, tb); nf = SIM_N * min(1.0, max(0.0, (tb - SIM_SWEEP[0]) / (SIM_SWEEP[1] - SIM_SWEEP[0])))
    for r_, (y, nm) in enumerate(zip(SIM_Y, 'AB')):
        text(c, nm, 26, y + 4, 10.5, SILVER, 0.85 * a, 'c')
        for k in range(SIM_N):
            x = SIM_X(k); rect(c, x - 6.5, y - 13, x + 6.5, y + 13, SILVER, 0.5 * a, 0.9, r=2); seg(c, x - 4, y, x + 4, y, SILVER, 0.3 * a, 0.8)
            on = min(1.0, max(0.0, nf - k)); q = SIM_Q[k][r_]
            if on > 0: rect(c, x - 3.5, min(y, y - 10.5 * q), x + 3.5, max(y, y - 10.5 * q) + 0.8, CYAN, 0.9 * on * a, fill=True)
    if 0 < nf < SIM_N: xk = SIM_X(nf - 0.5); seg(c, xk, SIM_Y[0] - 18, xk, SIM_Y[1] + 18, CYAN, 0.6, 1.0)
    label(c, 'the motion, followed instant by instant', (SIM_X(0) + SIM_X(SIM_N - 1)) / 2, 194, a)
    arrow(c, SIM_X(0) - 6, 280, SIM_X(SIM_N - 1) + 6, 280, SILVER, 0.5 * a, 0.9, 4); label(c, 'one period', (SIM_X(0) + SIM_X(SIM_N - 1)) / 2, 292, a)

def _sim_kept(c, tb=99.0):
    LX._ex_kept(c, 99.0); LX._ex_first(c, 1.0)

def xsim(c, kind, u, tb, tq):
    _sim_map(c, tb); _sim_motion(c, tb); _sim_kept(c, tb)
    e = ss(14.4, 15.6, tb)                                           # the two machines agree where they can be compared: at the ends
    if e > 0:
        for k, X in ((0, LX.EX_X0), (SIM_N - 1, LX.EX_X1)):
            x = SIM_X(k); rect(c, x - 9.5, SIM_Y[0] - 16, x + 9.5, SIM_Y[1] + 16, GOLD, e, 1.3, r=3); rect(c, X - 13, 111, X + 13, 163, GOLD, e, 1.3, r=3)
            seg(c, x, SIM_Y[0] - 16, X, 163, GOLD, 0.55 * e, 0.9)

# ------------------------------------------------------------ xctl (Q10): one operation, and the organization of several
_X12 = lambda s: (s[1], s[0], s[2]); _X23 = lambda s: (s[0], s[2], s[1])
ORD1, ORD2 = _X23(_X12('abc')), _X12(_X23('abc'))
assert ORD1 == ('b', 'c', 'a') and ORD2 == ('c', 'a', 'b') and ORD1 != ORD2          # the same two exchanges in the other order: another result
assert aq.cswap(0, 'a', 'b')[1:] == ('a', 'b') and aq.cswap(1, 'a', 'b')[1:] == ('b', 'a') and aq.cswap(*aq.cswap(1, 'a', 'b')) == (1, 'a', 'b')   # A14(a)
CT_X0, CT_X1 = 112.0, 304.0

def _wires(c, ys, x0, x1, ops, s, vals, outs, a=1.0):
    """Wires carrying letters from left to right through exchanges. ops: (x, row, row, colour, dash); s in [0, 1]: how far the letters have gone."""
    for y in ys: seg(c, x0, y, x1, y, SILVER, 0.4 * a, 1.0)
    for (xe, i, j, col, dash) in ops:
        seg(c, xe, ys[i], xe, ys[j], col, 0.9 * a, 1.3, dash)
        for r_ in (i, j): circ(c, xe, ys[r_], 2.6, col, 0.9 * a, fill=dash is None); circ(c, xe, ys[r_], 2.6, col, 0.9 * a, 1.0)
    xt = x0 + (x1 - x0) * s; row = list(range(len(ys))); yy = [float(y) for y in ys]      # row[k]: the wire on which the letter that began on wire k now lies
    for (xe, i, j, col, dash) in ops:
        if dash is not None: continue                                # a closed exchange: the letters pass
        f = ss(xe - 20, xe + 20, xt)
        for k in range(len(ys)):
            if row[k] == i: yy[k] = ys[i] + (ys[j] - ys[i]) * f; row[k] = j if f >= 1 else i
            elif row[k] == j: yy[k] = ys[j] + (ys[i] - ys[j]) * f; row[k] = i if f >= 1 else j
        if f < 1: break
    for k, v in enumerate(vals):
        cell(c, x0 - 14, ys[k], a, 8.5); digit(c, v, x0 - 14, ys[k], a, 10)
        mv = a * ss(0.0, 0.05, s) * (1 - ss(0.95, 1.0, s))
        if mv > 0: circ(c, xt, yy[k], 7, INK, mv, fill=True); digit(c, v, xt, yy[k], mv, 10, CYAN)
    for k, v in enumerate(outs):
        cell(c, x1 + 14, ys[k], a, 8.5); digit(c, v, x1 + 14, ys[k], a * ss(0.95, 1.0, s), 10)

def xctl(c, kind, u, tb, tq):
    s1, s2 = ss(1.0, 5.0, tb), ss(5.8, 9.8, tb); P_, Q_ = CT_X0 + 56, CT_X0 + 136; a2 = ss(4.8, 5.6, tb)
    _wires(c, (106.0, 130.0, 154.0), CT_X0, CT_X1, ((P_, 0, 1, CYAN, None), (Q_, 1, 2, CYAN, None)), s1, 'abc', ORD1)
    _wires(c, (212.0, 236.0, 260.0), CT_X0, CT_X1, ((P_, 1, 2, CYAN, None), (Q_, 0, 1, CYAN, None)), s2, 'abc', ORD2, a2)
    for (x, y, s, al) in ((P_, 92, 'P', 1.0), (Q_, 92, 'Q', 1.0), (P_, 198, 'Q', a2), (Q_, 198, 'P', a2)): text(c, s, x, y, 10.5, WH, 0.9 * al, 'c', TFI)
    label(c, 'P, then Q', 22, 133, 1.0, SILVER, 9.5, 'l'); label(c, 'Q, then P', 22, 239, a2, SILVER, 9.5, 'l')
    text(c, '≠', CT_X1 + 14, 189, 15, WH, 0.95 * ss(9.8, 10.6, tb), 'c')
    a = ss(9.6, 10.6, tb); sw = ss(12.5, 13.1, tb); r1, r2 = ss(10.6, 12.4, tb), ss(13.2, 15.0, tb)   # one digit decides whether the exchange happens
    if a > 0:
        ys = (130.0, 154.0); x0, x1, xe = 424.0, 572.0, 498.0
        def panel():
            layer(c, 1 - sw, lambda: _wires(c, ys, x0, x1, ((xe, 0, 1, SILVER, (3, 3)),), r1, 'ab', 'ab'))
            layer(c, sw, lambda: _wires(c, ys, x0, x1, ((xe, 0, 1, CYAN, None),), r2, 'ab', 'ba'))
            seg(c, xe, 107, xe, ys[0] - 5, VIOLET, 0.8, 1.0, (2, 3)); rect(c, xe - 9, 88, xe + 9, 106, VIOLET, 0.9, 1.1, r=2.5); roll(c, xe, 97, ['0', '1'], sw, 1.0, 10.5)
            label(c, 'one digit decides', xe, 186)
        layer(c, a, panel)

# ------------------------------------------------------------ xmem (Q10): cells that work, and a cell that keeps
MEM_PROG = [0, 1, 1, 0]
MEM_SEQ = [MEM_PROG, [MEM_PROG[i] for i in (1, 0, 3, 2)], MEM_PROG, [MEM_PROG[i] for i in (3, 0, 1, 2)], MEM_PROG]      # run, run back; run another way, run back
assert MEM_SEQ[0] == MEM_SEQ[2] == MEM_SEQ[4] and MEM_SEQ[1] != MEM_PROG != MEM_SEQ[3]                                  # the work is undone each time
MEM_T = (5.4, 6.8, 9.0, 10.4); MEM_READ = (7.6, 11.2)
MX1, MYB, MYS = 530.0, 245.0, (100.0, 135.0, 170.0, 205.0)

def _mem_kept(c, tb=0.0):
    """The copy, as Q10 left it: the one fresh bit that holds the answer."""
    seg(c, MX1 - 20, MYS[0] + 8, MX1 - 20, MYB - 10, GOLD, 0.8, 1.0, (2, 3)); circ(c, MX1 - 20, MYB, 7, GOLD, 1.0, fill=True); circ(c, MX1 - 20, MYB, 7, GOLD, 1.0, 1.3)
    text(c, 'the copy: a fresh bit', MX1 - 34, MYB + 4, 10.5, GOLD, 1.0, 'r')

def _mem_wires(c):
    LA.q10(c, 'case', 0.0, 0.0, 0.0); text(c, 'as it was, plus the answer', CX, 282, 12, WH, 0.95, 'c')

def _mem_machine(c, tb):
    p = steps(tb, MEM_T, 0.9)
    for k, y in enumerate(MYS):
        cell(c, 150, y, 1.0, 10.5); roll(c, 150, y, [str(s[k]) for s in MEM_SEQ], p)
        if k < 3: seg(c, 150, y + 11, 150, MYS[k + 1] - 11, SILVER, 0.35, 0.9, (2, 3))
    label(c, 'cells that work', 150, 232)
    for t0, s in zip(MEM_T, ('run', 'run back', 'run, another way', 'run back')): label(c, s, 176, 156, win(tb, t0 - 0.1, t0 + 1.3, 0.3), WH, 9.5, 'l')
    x = MX1 - 20; rect(c, x - 12, MYB - 12, x + 12, MYB + 12, SILVER, 0.85, 1.0, r=3); label(c, 'a cell that keeps', x, MYB + 28)
    arrow(c, x + 14, MYB, x + 44, MYB, SILVER, 0.6, 1.0, 4); cell(c, x + 58, MYB, 1.0, 9.5); label(c, 'read', x + 29, MYB - 7)
    for t0 in MEM_READ:
        pulse(c, x + 14, MYB, x + 46, MYB, ss(t0, t0 + 0.8, tb)); digit(c, '1', x + 58, MYB, win(tb, t0 + 0.6, t0 + 2.4, 0.4), 10.5)

def xmem(c, kind, u, tb, tq):
    g = stage(tb, 1.4, 4.6)
    swap(c, g, lambda: _mem_wires(c), lambda: _mem_machine(c, tb), lambda: _mem_kept(c, tb))

# ------------------------------------------------------------ xrev (Q10): a map in which every state has one source
REV = lambda s: (s[1], s[2], s[0])                                    # the two exchanges P then Q of xctl, on three digits
ST3 = list(itertools.product((0, 1), repeat=3))
assert sorted(REV(s) for s in ST3) == ST3 and all(sum(REV(s)) == sum(s) for s in ST3)        # a bijection, and it keeps the number of digits on (A14(a), (b))
ERASE = lambda s: (s[0], s[1], 0); assert len({ERASE(s) for s in ST3}) == 4                   # set one digit to 0: two states go to one
REV_ROW = {3: [(1, 1, 1)], 2: [(1, 1, 0), (1, 0, 1), (0, 1, 1)], 1: [(1, 0, 0), (0, 0, 1), (0, 1, 0)], 0: [(0, 0, 0)]}
assert all(REV(r[i]) == r[(i + 1) % len(r)] for r in REV_ROW.values() for i in range(len(r)))
REV_Y = {3: 108.0, 2: 150.0, 1: 200.0, 0: 244.0}
REV_HEAD = ('Energy is conserved', 'Nothing is erased', 'Zero switching work, in the ideal')          # the three statements of the cards, still apart
REV_F, REV_B = (2.6, 3.8), (5.4, 6.6)

def _state(c, s, x, y, a=1.0, col=SILVER):
    rect(c, x - 14, y - 8, x + 14, y + 8, INK, 0.9 * a, fill=True, r=2.5); rect(c, x - 14, y - 8, x + 14, y + 8, col, 0.7 * a, 1.0, r=2.5); digit(c, '%d%d%d' % s, x, y, a, 9.5)

def _rev_states(c, tb):
    pf, pb = steps(tb, REV_F, 0.8), steps(tb, REV_B, 0.8); lev = ss(7.4, 8.6, tb)
    for k, r in REV_ROW.items():
        y = REV_Y[k]
        seg(c, 22, y, 30, y, GOLD, lev, 1.8); text(c, str(k), 13, y + 3.5, 9.5, GOLD, lev, 'c')
        if len(r) == 1:
            line(c, [(133 + 7 * (1 - math.cos(q)), y - 7 * math.sin(q)) for q in np.linspace(0.5, 5.6, 20)], SILVER, 0.55, 0.9); _state(c, r[0], 118.0, y)
        else:
            for i in range(2): arrow(c, 58 + 60 * i + 17, y, 58 + 60 * (i + 1) - 17, y, SILVER, 0.6, 1.0, 4)
            p = skia.Path(); p.moveTo(178, y + 9); p.cubicTo(160, y + 26, 76, y + 26, 60, y + 11); c.drawPath(p, paint(SILVER, 0.6, 1.0)); seg(c, 60, y + 11, 67, y + 12, SILVER, 0.6, 1.0); seg(c, 60, y + 11, 62, y + 18, SILVER, 0.6, 1.0)
            for i, s in enumerate(r): _state(c, s, 58.0 + 60 * i, y)
    label(c, 'every state comes from one state', 118, 272)
    label(c, 'each step keeps the number of digits on', 118, 288, lev, GOLD, 9.0)
    q = pf - pb; x, y = lerp([58.0, 118.0, 178.0], q), REV_Y[1]      # one state followed two steps on, and the same two steps back
    for i in range(2):
        back = ss(REV_B[1 - i], REV_B[1 - i] + 0.8, tb)
        if back > 0: arrow(c, 58 + 60 * (i + 1) - 17, y - 13, 58 + 60 * i + 17, y - 13, GOLD, 0.9 * back * (1 - ss(9.0, 9.8, tb)), 1.2, 4)
    rect(c, x - 17, y - 11, x + 17, y + 11, CYAN, ss(1.6, 2.2, tb), 1.6, r=3.5)
    label(c, 'retraced', 204, y + 3, win(tb, 5.4, 9.4, 0.4), GOLD, 9.0, 'l')

def _rev_merge(c, tb):
    a = ss(9.4, 10.6, tb)
    if a <= 0: return
    for i, (p, q) in enumerate(((0, 0), (0, 1), (1, 0), (1, 1))):
        y = 112.0 + 42 * i
        for d, z in ((-9, 0), (9, 1)): _state(c, (p, q, z), 456, y + d, a); arrow(c, 472, y + d, 540, y + d * 0.2, SILVER, 0.6 * a, 1.0, 4)
        _state(c, (p, q, 0), 558, y, a)
    label(c, 'two states go to one', 507, 272, a); label(c, 'nothing says which it was', 507, 288, a * ss(10.8, 11.8, tb))

def xrev(c, kind, u, tb, tq):
    for i, h in enumerate(REV_HEAD): text(c, h, 123 + 197 * i, 82, 10.5, WH, 0.95 if i == 1 else 0.38, 'c')
    wd = skia.Font(TF, 10.5).measureText(REV_HEAD[1]); rect(c, 320 - wd / 2 - 9, 69, 320 + wd / 2 + 9, 88, GOLD, 0.9, 1.2, r=4)
    _rev_states(c, tb); _rev_merge(c, tb)

# ------------------------------------------------------------ xfde (Q11): three carriers, three roads, one function
FD_Y = (100.0, 146.0, 192.0); FD_XL = (196.0, 230.0, 264.0); FD_XR = tuple(640 - x for x in FD_XL)
FD_NAME = ('a lattice of states', 'pendulums', 'water'); FD_IN, FD_OUT, FD_KY = (58.0, 146.0), (582.0, 146.0), 240.0
assert np.allclose(aq.P_OPEN[:2, :2], [[0, 1], [1, 0]], atol=1e-9)                              # the turn every carrier here makes is the one exchange (A14(d))
FD_P1, FD_P2 = 1.4, (7.0, 8.6, 10.2)                                                           # all three together; then each alone
FD_RUNS = [(k, FD_P1) for k in range(3)] + [(k, FD_P2[k]) for k in range(3)]

def _fd_glyph(c, k, x, y, side, a=1.0):
    """What the carrier is, drawn small, with its state held on one side (0 left, 1 right)."""
    if k == 0:
        for i in range(3):
            for j in range(2): circ(c, x - 10 + 10 * i, y - 5 + 10 * j, 1.5, CYAN, 0.35 * a, fill=True)
        circ(c, x - 10 + 20 * side, y - 5, 3.6, CYAN, a, fill=True)
    elif k == 1:
        seg(c, x - 12, y - 9, x + 12, y - 9, SILVER, 0.7 * a, 1.0)
        for s_, px in ((0, x - 8), (1, x + 8)):
            sw = 5.0 if s_ == side else 0.0; seg(c, px, y - 9, px + sw, y + 7, SILVER, 0.8 * a, 1.0); circ(c, px + sw, y + 7, 3.2, CYAN, a, fill=(s_ == side)); circ(c, px + sw, y + 7, 3.2, CYAN, a, 1.0)
    else:
        for s_, px in ((0, x - 9), (1, x + 9)):
            oval(c, px, y, 7.5, 5, CYAN, 0.9 * a, 1.0)
            if s_ == side: circ(c, px + 3, y, 2.2, CYAN, a, fill=True)

def _gpulse(c, x0, y0, x1, y1, f, col=GOLD, r=3.2):
    al = ss(0.0, 0.1, f) * (1 - ss(0.9, 1.0, f))
    if al > 0: circ(c, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 2 * r, col, 0.2 * al, fill=True); circ(c, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, r, col, al, fill=True)

def _fd_kept(c, a=1.0):
    for x in (FD_XL[1], FD_XR[1]):
        rect(c, x - 48, FD_KY - 9, x + 48, FD_KY + 9, GOLD, 0.12 * a, fill=True, r=4); rect(c, x - 48, FD_KY - 9, x + 48, FD_KY + 9, GOLD, 0.95 * a, 1.2, r=4)
    arrow(c, FD_XL[1] + 52, FD_KY, FD_XR[1] - 52, FD_KY, GOLD, 0.9 * a, 1.2, 5); text(c, 'what is kept', CX, FD_KY + 22, 11, GOLD, 0.95 * a, 'c', TFI)
    text(c, '(A, B)', FD_XL[1], FD_KY + 4, 11.5, GOLD, a, 'c'); text(c, '(B, A)', FD_XR[1], FD_KY + 4, 11.5, GOLD, a, 'c')
    for k in range(3):
        for x in (FD_XL[k], FD_XR[k]): arrow(c, x, FD_Y[k] + 14, x, FD_KY - 11, GOLD, 0.6 * a, 0.9, 3.5)

def xfde(c, kind, u, tb, tq):
    for lab, x in (('write', 122.0), ('turn', CX), ('read', 518.0)): text(c, lab, x, 82, 11, WH, 0.9, 'c', TFI)
    for (x, y), nm in ((FD_IN, 'in'), (FD_OUT, 'out')): cell(c, x, y, 1.0, 11.0); label(c, nm, x, y + 26)
    _fd_kept(c)
    for k in range(3):
        y, xl, xr = FD_Y[k], FD_XL[k], FD_XR[k]
        seg(c, FD_IN[0] + 12, FD_IN[1], xl - 18, y, SILVER, 0.5, 1.0); arrow(c, xl + 18, y, xr - 18, y, SILVER, 0.6, 1.0, 4); seg(c, xr + 18, y, FD_OUT[0] - 12, FD_OUT[1], SILVER, 0.5, 1.0)
        label(c, FD_NAME[k], CX, y - 7)
        done = max(ss(FD_P1 + 2.4, FD_P1 + 2.8, tb) * (1 - ss(FD_P1 + 4.4, FD_P1 + 5.0, tb)), ss(FD_P2[k] + 2.4, FD_P2[k] + 2.8, tb))
        _fd_glyph(c, k, xl, y, 0); _fd_glyph(c, k, xr, y, 1, 0.3 + 0.7 * done)
    for k, t0 in FD_RUNS:
        y, xl, xr = FD_Y[k], FD_XL[k], FD_XR[k]
        pulse(c, FD_IN[0] + 12, FD_IN[1], xl - 18, y, ss(t0, t0 + 1.0, tb)); pulse(c, xl + 18, y, xr - 18, y, ss(t0 + 1.0, t0 + 2.6, tb)); pulse(c, xr + 18, y, FD_OUT[0] - 12, FD_OUT[1], ss(t0 + 2.6, t0 + 3.6, tb))
        _gpulse(c, FD_XL[1] + 52, FD_KY, FD_XR[1] - 52, FD_KY, ss(t0 + 1.0, t0 + 2.6, tb))
        circ(c, FD_OUT[0], FD_OUT[1], 8.0 + 6.0 * ss(t0 + 3.4, t0 + 4.4, tb), GOLD, win(tb, t0 + 3.4, t0 + 4.4, 0.3), 1.2)
    wr = max(win(tb, t0 - 0.3, t0 + 0.9, 0.25) for _, t0 in FD_RUNS); circ(c, FD_IN[0], FD_IN[1], 3.6, WH, wr, fill=True)
    rd = max(ss(FD_P1 + 3.4, FD_P1 + 3.9, tb) * (1 - ss(FD_P1 + 4.4, FD_P1 + 5.0, tb)), ss(FD_P2[0] + 3.4, FD_P2[0] + 3.9, tb))
    circ(c, FD_OUT[0], FD_OUT[1], 3.6, GOLD, rd, fill=True)


# ------------------------------------------------------------ two small forms, used by arch (20)
def _g_interior(c, x, y, a, tq, R=17.0, cellx=None):
    circ(c, x, y, R, SILVER, 0.7 * a, 1.0)
    for n in range(8): g = n * math.pi / 4; circ(c, x + (R - 6) * math.cos(g), y + (R - 6) * math.sin(g), 1.0, SILVER, 0.6 * a, fill=True)
    g = tq * 1.1; circ(c, x + (R - 6) * math.cos(g), y + (R - 6) * math.sin(g), 2.6, CYAN, a, fill=True)
    cx_ = x + R + 18 if cellx is None else cellx
    rect(c, x + R - 2.5, y - 4, x + R + 2.5, y + 4, INK, a, fill=True); rect(c, x + R - 2.5, y - 4, x + R + 2.5, y + 4, SILVER, 0.85 * a, 0.9, r=1)
    seg(c, x + R + 3, y, cx_ - 8, y, GOLD, 0.8 * a, 1.0); cell(c, cx_, y, a, 7.0)

def _g_order(c, x, y, a, tq, ctl=False):
    for d in (-9, 0, 9): seg(c, x - 26, y + d, x + 26, y + d, SILVER, 0.45 * a, 0.9)
    for xe, (i, j) in ((x - 10, (-9, 0)), (x + 10, (0, 9))):
        seg(c, xe, y + i, xe, y + j, CYAN, 0.9 * a, 1.2); circ(c, xe, y + i, 2.0, CYAN, a, fill=True); circ(c, xe, y + j, 2.0, CYAN, a, fill=True)
    if ctl: seg(c, x + 10, y - 17, x + 10, y - 3, VIOLET, 0.8 * a, 0.9, (2, 2)); rect(c, x + 6, y - 25, x + 14, y - 17, VIOLET, 0.9 * a, 1.0, r=1.5)


# ------------------------------------------------------------ cons (18): a total kept exactly
CU, CW, CB = 4, (1, 2, 3), (10, 7, 9)                                 # sub-units in a unit; weights; the budget of each round
def _rounds():
    P, c_, V = [0, 0, 0], [0, 0, 0], 0; out = [(tuple(P), tuple(c_), V)]
    for b in CB: P, c_, V = ext.epoch(P, c_, V, b, list(CW), CU); out.append((tuple(P), tuple(c_), V))
    return out
CST = _rounds(); CIN = [sum(CB[:k]) for k in range(len(CB) + 1)]
held = lambda st: CU * sum(st[0]) + sum(st[1]) + st[2]
assert all(held(st) == n for st, n in zip(CST, CIN)) and all(ci < CU for st in CST for ci in st[1])        # A24(b): what is held is what came in, at every round
CDROP = [0]
for _b in CB: CDROP.append(CDROP[-1] + CU * sum((_b * w // sum(CW)) // CU for w in CW))                    # whole units only, remainders dropped
assert CDROP[-1] < CIN[-1]
C_T0, C_DT = 1.4, 4.4
C_AX = (150.0, 270.0, 390.0); C_VX = 510.0

def _squares(c, x, y, n0, n1, w, col, size=8.0, pitch=11.0, fill=True, per=99, up=14.0):
    """n0 squares becoming n1 (w in [0, 1]): those that stay are untouched; the others arrive or leave."""
    for i in range(max(n0, n1)):
        a = 1.0 if i < min(n0, n1) else (w if i < n1 else 1 - w)
        xx, yy = x + pitch * (i % per), y - up * (i // per)
        rect(c, xx, yy, xx + size, yy + size, col, 0.9 * a, 1.0, fill=fill, r=1.5)

def cons(c, kind, u, tb, tq):
    if kind != 'cons': tb = DUR[(18, 'cons')]
    K = len(CB); ws = [ss(C_T0 + C_DT * k + 2.0, C_T0 + C_DT * k + 2.8, tb) for k in range(K)]; k0 = min(K - 1, sum(1 for w in ws if w >= 1)); w = ws[k0]
    s0, s1 = CST[k0], CST[k0 + 1]
    label(c, 'whole units', 104, 153, 1.0, SILVER, 9.5, 'r'); label(c, 'quarters carried', 104, 198, 1.0, SILVER, 9.5, 'r')
    for i, x in enumerate(C_AX):
        label(c, ('one part', 'two parts', 'three parts')[i], x, 110)
        _squares(c, x - 23, 156, s0[0][i], s1[0][i], w, GOLD, 10.0, 12.0, True, 4)
        for j in range(CU): rect(c, x - 23 + 12 * j, 190, x - 23 + 12 * j + 9, 199, SILVER, 0.4, 0.8, r=1.5)
        _squares(c, x - 23, 190, s0[1][i], s1[1][i], w, CYAN, 9.0, 12.0)
    label(c, 'not yet shared', C_VX, 110); _squares(c, C_VX - 23, 190, s0[2], s1[2], w, CYAN, 9.0, 12.0, False)
    for k in range(K):                                               # a round: the budget arrives and is dealt out
        t0 = C_T0 + C_DT * k; a = win(tb, t0, t0 + 2.4, 0.5); b = CB[k]
        if a <= 0: continue
        for i in range(b): rect(c, CX - 5.5 * b + 11 * i, 80, CX - 5.5 * b + 11 * i + 8, 88, WH, 0.9 * a, fill=True, r=1.5)
        for x in C_AX + (C_VX,): pulse(c, CX, 92, x, 184, ss(t0 + 1.0, t0 + 2.2, tb), 1.0, 2.4)
    n = round(lerp(CIN, min(float(K), sum(ws))))
    for (x, lab, col) in ((218.0, 'came in', WH), (422.0, 'held', GOLD)):
        label(c, lab, x, 244, 1.0, SILVER, 9.5); text(c, '%d' % n, x, 266, 14, col, 0.95, 'c', TFM)
    text(c, '=', CX, 265, 14, GOLD, 0.9, 'c')
    d = ss(C_T0 + C_DT * K + 0.4, C_T0 + C_DT * K + 1.6, tb)
    label(c, 'with remainders dropped', 546, 244, d, WARM, 9.0); text(c, '%d' % CDROP[-1], 546, 266, 14, WARM, 0.95 * d, 'c', TFM)


# ------------------------------------------------------------ cyc (19): cycles as independent digits
GV = 8; GE = [(i, j) for i in range(GV) for j in range(i + 1, GV)]; GT = [(0, j) for j in range(1, GV)]; GC = [e for e in GE if e not in GT]
def _tri(e): return {(0, e[0]), (0, e[1]), e}
def _rank2(rows):
    M = [sum(1 << GE.index(e) for e in r) for r in rows]; rank = 0
    for bit in range(len(GE)):
        piv = next((i for i in range(rank, len(M)) if M[i] >> bit & 1), None)
        if piv is None: continue
        M[rank], M[piv] = M[piv], M[rank]
        for i in range(len(M)):
            if i != rank and M[i] >> bit & 1: M[i] ^= M[rank]
        rank += 1
    return rank
assert len(GE) == 28 and len(GT) == 7 and len(GC) == 21 and _rank2([_tri(e) for e in GC]) == 21        # A26(a): 28 edges, cycle rank 21
PICK = [(2, 3), (3, 5), (5, 6), (2, 6)]
_x = set()
for _e in PICK: _x ^= _tri(_e)
assert _x == set(PICK)                                               # the four cycles add to one closed path: every shared tree edge cancels
GX0, GY0, GR = 176.0, 184.0, 92.0
G_PICK_T = (12.4, 13.6, 14.8, 16.0); G_GOLD = 18.4

def _gv(j): g = math.radians(-90 + 45 * j); return GX0 + GR * math.cos(g), GY0 + GR * math.sin(g)
def _ge(c, e, col, a, w=1.0, dash=None):
    (x0, y0), (x1, y1) = _gv(e[0]), _gv(e[1]); seg(c, x0, y0, x1, y1, col, a, w, dash)

def cyc(c, kind, u, tb, tq):
    if kind != 'cyc': tb = DUR[(19, 'cyc')]
    ne = 28 * min(1.0, max(0.0, (tb - 0.6) / 2.8)); nt = 7 * min(1.0, max(0.0, (tb - 4.0) / 2.6)); nc = 21 * min(1.0, max(0.0, (tb - 7.2) / 4.2)); gold = ss(G_GOLD, G_GOLD + 1.2, tb)
    for i, e in enumerate(GE): _ge(c, e, SILVER, 0.3 * min(1.0, max(0.0, ne - i)), 0.9)
    use = {}                                                         # when each tree edge is used by a chosen cycle
    for e, t0 in zip(PICK, G_PICK_T):
        on = ss(t0, t0 + 0.6, tb)
        if tb < t0: continue
        for s in ((0, e[0]), (0, e[1])): use.setdefault(s, []).append(t0)
        line(c, [_gv(0), _gv(e[0]), _gv(e[1])], CYAN, 0.10 * on * (1 - gold), 1, close=True, fill=True); _ge(c, e, CYAN, on * (1 - gold), 1.8)
    for i, e in enumerate(GT):
        lit = min(1.0, max(0.0, nt - i)); ts = use.get(e, [])
        gone = ss(ts[1] + 0.5, ts[1] + 1.3, tb) if len(ts) == 2 else 0.0
        _ge(c, e, SILVER, lit * (0.9 - 0.6 * gone), 1.4)
        if ts: _ge(c, e, CYAN, ss(ts[0], ts[0] + 0.6, tb) * (1 - (ss(ts[1], ts[1] + 0.6, tb) if len(ts) == 2 else 0.0)), 1.8)
        if len(ts) == 2: _ge(c, e, VIOLET, win(tb, ts[1] + 0.1, ts[1] + 1.4, 0.3), 1.6, (3, 3))        # used twice: it cancels
    nv = 21 * (tb - 7.2) / 4.2                                       # each of the other edges closes one cycle with the tree; the light passes over them
    for i, e in enumerate(GC):
        w = max(0.0, 1 - abs(nv - i - 0.5) / 1.2) if tb > 7.2 else 0.0
        if w > 0: _ge(c, e, CYAN, 0.9 * w, 1.6); line(c, [_gv(0), _gv(e[0]), _gv(e[1])], CYAN, 0.14 * w, 1, close=True, fill=True)
    for e in PICK: _ge(c, e, GOLD, gold, 2.2)
    for j in range(GV): x, y = _gv(j); circ(c, x, y, 3.4, WH, 0.95, fill=True)
    label(c, 'one closed path', GX0, GY0 + GR + 24, gold, GOLD, 9.5)
    for i, e in enumerate(GC):                                       # the register: one digit for each cycle
        a = min(1.0, max(0.0, nc - i)); x, y = 392.0 + 30 * (i % 7), 124.0 + 27 * (i // 7)
        if a <= 0: continue
        cell(c, x, y, a, 9.0)
        if e not in PICK: digit(c, '0', x, y, 0.55 * a, 9.5); continue
        on = ss(G_PICK_T[PICK.index(e)], G_PICK_T[PICK.index(e)] + 0.6, tb)
        roll(c, x, y, ['0', '1'], on, a, 9.5); rect(c, x - 11, y - 11, x + 11, y + 11, CYAN, on * (1 - gold), 1.4, r=3); rect(c, x - 11, y - 11, x + 11, y + 11, GOLD, gold, 1.4, r=3)
    label(c, 'one digit for each cycle', 482, 102, ss(7.2, 8.2, tb))
    for i, (lab, v, t0) in enumerate((('edges', ne, 0.6), ('a tree that reaches every point', nt, 4.0), ('cycles the other edges close', nc, 7.2))):
        a = ss(t0, t0 + 0.6, tb); label(c, lab, 566, 224 + 20 * i, a, SILVER, 9.5, 'r'); text(c, '%d' % int(v + 1e-6), 576, 224 + 20 * i, 11.5, WH, 0.95 * a, 'l', TFM)


# ------------------------------------------------------------ arch (20): the first distinction, product, reading and exchange, in one organization
AX = (95.0, 245.0, 395.0, 545.0); AY0, AY1 = 114.0, 204.0
A_TOP = ('a mark', 'two marks', 'a reading', 'an exchange'); A_BOT = ('a represented state', 'a register', 'a boundary and its reading', 'an organized process')
A_T = lambda k: 0.8 + 3.2 * k
A_ASM = (14.4, 18.2)
A_TO = ((284.0, 190.0), (317.0, 190.0), (310.0, 204.0), (304.0, 222.0))      # where each form goes in the assembled figure
AW = (310.0, 204.0, 64.0)                                                    # the wall of the whole

def arch(c, kind, u, tb, tq):
    am = ss(*A_ASM, tb); ph = (tq / 2.8) % 1.0; on = ss(0.0, 0.08, ph) * (1 - ss(0.5, 0.58, ph)); k2 = int(tq / 1.4) % 4; b = [int(on > 0.5), k2 & 1, (k2 >> 1) & 1]
    P = lambda k: (AX[k] + (A_TO[k][0] - AX[k]) * am, AY1 + (A_TO[k][1] - AY1) * am); top = 1 - 0.6 * am
    for k in range(4):
        t0 = A_T(k); a0, lk, a1 = ss(t0, t0 + 0.8, tb), ss(t0 + 0.8, t0 + 1.8, tb), ss(t0 + 1.6, t0 + 2.6, tb); x = AX[k]
        label(c, A_TOP[k], x, 84, a0 * top, SILVER, 9.5); label(c, A_BOT[k], x, 246, a1 * (1 - ss(A_ASM[0] - 0.8, A_ASM[0], tb)), WH, 9.5)
        seg(c, x, AY0 + 24, x, AY0 + 24 + (AY1 - AY0 - 48) * lk, GOLD, 0.8 * lk * (1 - am), 1.1)
        a0 *= top
        if k == 0: circ(c, x, AY0, 9, WH, 0.95 * a0 * on, fill=True); circ(c, x, AY0, 9, SILVER, 0.8 * a0, 1.1)
        elif k == 1:
            Q = [(x - 15 + 30 * (n & 1), AY0 + 15 - 30 * (n >> 1)) for n in range(4)]
            for i, j in ((0, 1), (0, 2), (1, 3), (2, 3)): seg(c, Q[i][0], Q[i][1], Q[j][0], Q[j][1], CYAN, 0.6 * a0, 1.1)
            for n in range(4): circ(c, Q[n][0], Q[n][1], 2.8, CYAN, a0, fill=True)
            circ(c, Q[k2][0], Q[k2][1], 6.5, WH, a0, 1.2)
        elif k == 2:
            T = [(x - 15, AY0 + 15), (x + 15, AY0 + 15), (x + 15, AY0 - 15)]
            line(c, T, CYAN, 0.75 * a0, 1.1, close=True); seg(c, T[0][0], T[0][1], T[2][0], T[2][1], VIOLET, 0.7 * a0, 1.0, (3, 3))
            for q in T: seg(c, q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4, GOLD, a0, 1.6)
        else:
            f = ss(0.1, 0.45, (tq / 3.2) % 1.0) - ss(0.6, 0.95, (tq / 3.2) % 1.0)
            for s_, fill in ((1, True), (-1, False)): circ(c, x - 14 * s_ * (1 - 2 * f), AY0 - 8 * s_ * math.sin(math.pi * f), 5, WH, a0, 1.2, fill=fill)
    # the four forms: a cell, a register, a boundary with its reading, a process; then the four as one
    a = [ss(A_T(k) + 1.6, A_T(k) + 2.6, tb) for k in range(4)]; wall = am * a[2]; wx, wy, wr = AW
    circ(c, wx, wy, wr, SILVER, 0.6 * wall, 1.2); rect(c, wx + wr - 3.5, wy - 6, wx + wr + 3.5, wy + 6, INK, wall, fill=True); rect(c, wx + wr - 3.5, wy - 6, wx + wr + 3.5, wy + 6, SILVER, 0.85 * wall, 1.0, r=1.5)
    x, y = P(0); cell(c, x, y, a[0], 9.5); digit(c, '1', x, y, a[0] * on, 10.5); digit(c, '0', x, y, a[0] * (1 - on), 10.5)
    x, y = P(1)
    for i in (0, 1): cell(c, x - 11 + 22 * i, y, a[1], 9.5); digit(c, str(b[1 + i]), x - 11 + 22 * i, y, a[1], 10.5)
    x, y = P(3); layer(c, a[3], lambda: _g_order(c, x, y, 1.0, tq, True))
    x, y = P(2); layer(c, a[2] * (1 - am), lambda: _g_interior(c, x - 10, y, 1.0, tq, cellx=x + 25))      # its small wall opens into the wall of the whole; its reading stays a reading
    if am > 0:
        rd = ss(A_ASM[1], A_ASM[1] + 0.8, tb)
        seg(c, wx + wr + 4, wy, 402, wy, GOLD, 0.8 * wall, 1.1); cell(c, 413, wy, wall, 10.0); digit(c, str(sum(b)), 413, wy, wall * rd, 11, GOLD)
        label(c, 'how many are on', 413, wy + 26, wall * rd, GOLD, 9.0)


# ------------------------------------------------------------ the second NOUS
# Nothing here. By the production decision of 7 December the second NOUS recognizes the architecture through the eleven parts it
# already has, each shown for a moment as the machine it was in LOGOS and then left as it was: logos_x.n2_expr. This module's
# vocabulary returns there in the same manner (Plate V's table as two registers stepped side by side is its seventh moment).
# The six counterparts and the twelfth part of the gold figure built for animatic v6 were removed in v6.2 (see docs/production_report.md).


# ------------------------------------------------------------ what logos_c needs
SCENES = {18: cons, 19: cyc, 20: arch}
BEATS = {(5, 'xa0f'): xa0f, (5, 'xkinds'): xkinds, (6, 'xves'): xves, (8, 'xsim'): xsim, (10, 'xctl'): xctl, (10, 'xmem'): xmem, (10, 'xrev'): xrev,
         (11, 'xfde'): xfde}
# seconds of dissolve from the beat before, and into the beat after. logos_c already dissolves into (10, 'cards') and (13, 'recap'), the beats
# after xmem and arch: a second dissolve on the same join would make the picture go and come back.
XFADE = {(5, 'xa0f'): (0.0, 0.8), (5, 'xkinds'): (0.8, 0.8), (8, 'xsim'): (0.8, 0.0), (10, 'xctl'): (0.8, 0.8), (10, 'xmem'): (0.0, 0.0), (10, 'xrev'): (0.8, 0.8), (11, 'xfde'): (0.8, 0.8), (20, 'arch'): (1.0, 0.0)}
NOTATION = {(11, 'xfde'): [('D₁ ∘ Φ₁ ∘ E₁  =  D₂ ∘ Φ₂ ∘ E₂  =  D₃ ∘ Φ₃ ∘ E₃  =  f', 0)]}
NOTES = dict(xa0f='expression: a reading with no rule needs a wire', xkinds='four stances toward one system', xves='expression: the vessel as an interior, and back', xsim='following the motion, or carrying out its map',
             xctl='expression: order and selection', xmem='expression: cells that work, a cell that keeps', xrev='expression: every state has one source', xfde='three roads, one function',
             cons='a total kept exactly', cyc='cycles as independent digits', arch='the four beginnings, in one organization')

def route(n, f):
    """The scene function for scene n, with this module's beats put in front of it."""
    return lambda c, kind, u, tb, tq: (BEATS[(n, kind)] if (n, kind) in BEATS else f)(c, kind, u, tb, tq)
