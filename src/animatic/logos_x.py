"""The architecture strand of LOGOS: expression beats.

In each beat a carrier that has just shown something (marks, a dial, pendulums, a ring of vessels, a junction, a turn of water)
recedes; the mathematical relation it made visible stays where it is, in gold; and the same relation is written again as a
machine: registers, cells, wires, junctions read as digits. Three words stand in one place through every such beat
(physical embodiment, mathematical structure, computational expression) and show which of the three is on stage.

Every beat checks its mathematics before it draws. Sources: A0(a), A0(d), A9(a), A10, A14(d), A17(a) of the paper.

    xreg    Q2   marks in a row are a register; its state is a corner of the cube                  state representation
    xa0     Q5   a register of twelve, a reading that keeps three, a small register run alone      observation, what is kept, reduced rule
    xcrt    Q5   one register of twelve, or two small ones stepped side by side                    independent coordinates
    xex     Q8   one map, two operations: an exchange between cells, or a sign in one cell         representation-dependent computation
    xmodes  Q8   twelve cells waiting on neighbours, or twelve channels waiting on no one          alternative organizations of one system
    xgate   Q9   the level becomes a digit; five junctions write a count in two digits             continuous quantity to logical function
    ti      17   the instruments made on the way stand beside what the turn kept                   the culmination grows from all of them
"""
import math
import numpy as np
import skia
from core import *
import aq, tl
import logos_a as LA
import logos_v as LV
import logos_t as LT
import nous_panels as NP
P1, P3, P4 = LV.P1, LV.P3, LV.P4
WH = (255, 255, 255)
DUR = {(e[3]['n'], e[2]): e[1] for e in tl.LOGOS}
START = {(e[3]['n'], e[2]): e[0] - next(x[0] for x in tl.LOGOS if x[3] is e[3]) for e in tl.LOGOS}     # scene time at which a beat begins


def _lc():
    import logos_c; return logos_c


# ------------------------------------------------------------ the shared vocabulary
STRATA = ('physical embodiment', 'mathematical structure', 'computational expression')

def strata(c, e, s, x, a=1.0, y=307.0, here=(1.0, 1.0, 1.0)):
    """Which of the three is on stage. The words never move; only their strength changes. `here` is how far each word has arrived:
    where they are introduced (xreg) they come one at a time, each with the thing it names.
    They are an instrument for a while, not a fixture: after xreg they are shown only where the two carriers look alike (xmodes)."""
    if a <= 0: return
    f = skia.Font(TFI, 10.5); gap = 26.0; ws = [f.measureText(w_) for w_ in STRATA]; X = CX - (sum(ws) + 2 * gap) / 2
    for i, (w_, wd, lit, col) in enumerate(zip(STRATA, ws, (e, s, x), (WH, GOLD, WH))):
        text(c, w_, X, y, 10.5, col, a * here[i] * (0.3 + 0.65 * lit), 'l', TFI)
        if i < 2: circ(c, X + wd + gap / 2, y - 3, 1.0, SILVER, 0.5 * a * min(here[i], here[i + 1]), fill=True)
        X += wd + gap

def steps(t, times, d=0.9):
    """How many steps have been taken by time t: each is eased over d seconds, as the dial of motion study 1 is."""
    return sum(ss(t0, t0 + d, t) for t0 in times)

def lerp(seq, p):
    i = min(len(seq) - 2, max(0, int(math.floor(p + 1e-9)))); f = min(1.0, max(0.0, p - i))
    return seq[i] + (seq[i + 1] - seq[i]) * f

def cell(c, x, y, a=1.0, s=9.0, col=SILVER, w=1.0):
    """One cell of a register."""
    rect(c, x - s, y - s, x + s, y + s, col, 0.8 * a, w, r=2.5)

def roll(c, x, y, seq, p, a=1.0, size=10.5, col=WH):
    """What a cell holds: the value at place p of seq. Between two places the old value leaves upward as the new one arrives."""
    i = min(len(seq) - 1, max(0, int(math.floor(p + 1e-9)))); f = min(1.0, max(0.0, p - i)); s0, s1 = seq[i], seq[min(len(seq) - 1, i + 1)]
    by = y + 0.36 * size
    if f < 1e-3 or s0 == s1: text(c, s0, x, by, size, col, a, 'c', TFM); return
    text(c, s0, x, by - 5 * f, size, col, a * (1 - f), 'c', TFM); text(c, s1, x, by + 5 * (1 - f), size, col, a * f, 'c', TFM)

def stage(tb, t0, t1):
    """A change of carrier between t0 and t1: how far the first has left, how far the second has arrived. The first is gone
    before the second begins, so for a moment what is kept stands alone."""
    tm = 0.5 * (t0 + t1); return ss(t0, tm, tb), ss(tm, t1, tb)

def swap(c, g, first, second, kept):
    """A change of carrier, as core.carrier_swap makes it, with g = (left, arrived) from stage(): the first carrier leaves, the
    second arrives; kept() is drawn at full strength throughout."""
    layer(c, 1.0 - g[0], first); layer(c, g[1], second); kept()

def pulse(c, x0, y0, x1, y1, f, a=1.0, r=3.0):
    """Something handed along a wire: f in [0, 1]."""
    al = ss(0.0, 0.1, f) * (1 - ss(0.9, 1.0, f))
    if al > 0: circ(c, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, r * 2.0, CYAN, 0.18 * a * al, fill=True); circ(c, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, r, CYAN, a * al, fill=True)


# ------------------------------------------------------------ xreg (Q2): marks in a row are a register
GRAY = [i ^ (i >> 1) for i in range(16)]
assert all(bin(GRAY[i] ^ GRAY[i + 1]).count('1') == 1 for i in range(15))            # each step changes one digit: one edge of the cube
REG_T = [1.2 + 1.9 * i for i in range(10)]                                           # steps of the walk, in seconds from the start of xreg
REG_Y, CUBE_Y = 84.0, 182.0

def _corner(n, cx=CX, cy=CUBE_Y, sc=1.0):
    L = _lc(); hs = L.HS * sc; b = [(n >> k) & 1 for k in range(4)]
    return cx + (2 * b[0] - 1) * hs + sc * (b[2] - 0.5) * L.E3[0] + sc * (b[3] - 0.5) * L.E4[0], cy - (2 * b[1] - 1) * hs + sc * (b[2] - 0.5) * L.E3[1]

def _reg_state(w):
    """The walk at time w: the state before, the state after, and how far between them."""
    p = steps(w, REG_T, 0.8); i = min(len(GRAY) - 2, int(math.floor(p + 1e-9))); return GRAY[i], GRAY[i + 1], p - i

def _reg_cells(c, w, a=1.0, cx=CX):
    s0, s1, f = _reg_state(w)
    for k in range(4):
        x = cx - 39 + 26 * k; cell(c, x, REG_Y, a, 9.5)
        roll(c, x, REG_Y, [str((s0 >> k) & 1), str((s1 >> k) & 1)], f, a)
    text(c, 'a register', cx + 62, REG_Y + 4, 9.5, SILVER, 0.8 * a, 'l', TFI)

def _reg_marks(c, w, a=1.0):
    s0, s1, f = _reg_state(w)
    for k in range(4):
        x = CX - 39 + 26 * k; on = ((s0 >> k) & 1) * (1 - f) + ((s1 >> k) & 1) * f
        circ(c, x, REG_Y, 7, WH, 0.95 * a * on, fill=True); circ(c, x, REG_Y, 7, SILVER, 0.8 * a, 1.1)

def _reg_kept(c, w, a=1.0, cx=CX, cy=CUBE_Y, sc=1.0):
    """The state itself: one corner of the cube, and the edge it has just crossed."""
    s0, s1, f = _reg_state(w); p, q = _corner(s0, cx, cy, sc), _corner(s1, cx, cy, sc)
    x, y = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f
    if 0 < f < 1: seg(c, p[0], p[1], x, y, GOLD, a, 2.0)
    circ(c, x, y, 7.5, GOLD, a, 1.6); circ(c, x, y, 2.6, GOLD, a, fill=True)

def xreg(c, kind, u, tb, tq):
    L = _lc(); w = tq - START[(2, 'xreg')]; g = stage(w, 3.0, 5.6)
    L.hyper(c, 1, 1, CX, CUBE_Y)
    swap(c, g, lambda: _reg_marks(c, w), lambda: _reg_cells(c, w), lambda: _reg_kept(c, w))
    text(c, '4 marks  ·  16 states', CX, 272, 12.5, SILVER, 0.95, 'c')
    if kind == 'xreg': strata(c, 1 - g[0], ss(1.5, 2.3, w), g[1], 1 - ss(0.92, 1.0, u), here=(ss(0.3, 1.1, w), ss(1.5, 2.3, w), ss(4.3, 5.1, w)))      # each word arrives with what it names: the marks, the corner, the cells

W_Q2 = sum(b[0] for b in next(q for q in tl.Q if q['n'] == 2)['beats']) - START[(2, 'xreg')]      # the walk's clock when scene 2 ends
assert abs(_reg_state(W_Q2)[2]) < 1e-9 or _reg_state(W_Q2)[2] > 1 - 1e-9, 'a step of the register straddles the end of scene 2'

def q3_title(c, kind, u, tb, tq):
    """The cube goes to its corner as before; the register, not the row of marks, leaves with it."""
    L = _lc(); f = ss(0.1, 0.9, u); cx, cy, sc = CX + (540 - CX) * f, CUBE_Y + (108 - CUBE_Y) * f, 1 - 0.6 * f
    layer(c, 1 - f, lambda: _reg_cells(c, W_Q2)); L.hyper(c, 1, 1, cx, cy, sc)
    layer(c, 1 - ss(0.0, 0.45, u), lambda: (_reg_kept(c, W_Q2, 1.0, cx, cy, sc), text(c, '4 marks  ·  16 states', CX, 272, 12.5, SILVER, 0.95, 'c')))


# ------------------------------------------------------------ xa0 (Q5): a machine, and the smaller machine inside it
A0_T = (1.0, 3.6, 6.8, 8.8, 10.8, 12.2)
assert aq.has_reduced_rule(range(12), P1.F, P1.pi3) and all(P1.pi3((P1.STEP * k) % 12) == (2 * k) % 3 for k in range(len(A0_T) + 1))

def _a0_kept(c, tb):
    """The reading's three classes on the twelve, and the rule the three have of their own."""
    P1.squares(c, 0.0, 0.85, GOLD, 1.7)
    for j in range(3):
        x, y = P1.spos(j); circ(c, x, y, 3.2, GOLD, 0.9, 1.2)
        gx, gy = P1.SX + (P1.SR + 19) * math.cos(math.radians(-90 + 120 * j)), P1.SY + (P1.SR + 19) * math.sin(math.radians(-90 + 120 * j))
        P1.poly(c, [(gx - 5, gy), (gx, gy - 5), (gx + 5, gy), (gx, gy + 5)], GOLD, 0.95, 1.4, P1.DASH[j])
        x1, y1 = P1.spos(P1.Fbar[j]); ux, uy = x1 - x, y1 - y; Ln = math.hypot(ux, uy); ux /= Ln; uy /= Ln; nx, ny = -uy * 5, ux * 5
        arrow(c, x + ux * 8 + nx, y + uy * 8 + ny, x + ux * (Ln - 8) + nx, y + uy * (Ln - 8) + ny, GOLD, 0.6, 1.0, 4)
    x, y = P1.spos(2 * steps(tb, A0_T)); circ(c, x, y, 9, GOLD, 0.22, fill=True); circ(c, x, y, 4.6, GOLD, 1.0, fill=True)
    text(c, 'what the reading keeps', P1.SX, P1.SY - P1.SR - 30, 9.5, SILVER, 0.75, 'c', TFI)

def _a0_dial(c, tb):
    circ(c, P1.DX, P1.DY, P1.R, SILVER, 0.30, 0.9)
    for k in range(12): x, y = P1.pos(k); circ(c, x, y, 1.4, SILVER, 0.45, fill=True)
    text(c, 'the dial', P1.DX, P1.DY + P1.R + 34, 9.5, SILVER, 0.6 * (1 - ss(2.2, 3.4, tb)), 'c', TFI)      # a label leaves before the one that takes its place arrives
    circ(c, P1.SX, P1.SY, P1.SR, SILVER, 0.22, 0.9)

def _a0_machine(c, tb):
    quiet = win(tb, 9.8, 13.6, 0.6)                                 # the large register is not consulted
    def large():
        for k in range(12):
            x, y = P1.pos(k); rect(c, x - 8, y - 8, x + 8, y + 8, INK, 0.85, fill=True, r=2.5); cell(c, x, y, 1.0, 8.0); text(c, str(k), x, y + 2.9, 8, SILVER, 0.9, 'c', TFM)
        text(c, 'a register of twelve states', P1.DX, P1.DY + P1.R + 34, 9.5, SILVER, 0.8 * ss(4.0, 5.4, tb), 'c', TFI)
    layer(c, 1 - 0.8 * quiet, large)
    for j in range(3): x, y = P1.spos(j); cell(c, x, y, 1.0, 8.5)
    text(c, 'a register of three', P1.SX, P1.SY + P1.SR + 40, 9.5, SILVER, 0.8, 'c', TFI)
    for i, (s, lit) in enumerate((('x ← x + 5      mod 12', 1 - 0.75 * quiet), ('r = x mod 3', 1 - 0.75 * quiet), ('r ← r + 2      mod 3', 1.0))):
        text(c, s, 432, 244 + 16 * i, 10, WH, 0.92 * lit * ss(6.0 + 0.5 * i, 7.0 + 0.5 * i, tb), 'l', TFM)

def xa0(c, kind, u, tb, tq):
    g = stage(tb, 2.2, 5.4); quiet = win(tb, 9.8, 13.6, 0.6); p = steps(tb, A0_T)
    layer(c, 1.0 - g[0], lambda: _a0_dial(c, tb)); layer(c, g[1], lambda: _a0_machine(c, tb))
    x, y = P1.pos(P1.STEP * p); al = 1 - 0.8 * quiet                 # the state: a token on the dial, a lit cell of the register (beneath what is kept: gold is never covered)
    circ(c, x, y, 10, CYAN, 0.18 * al, fill=True); circ(c, x, y, 4.6, CYAN, al * (1 - g[1]), fill=True); rect(c, x - 10.5, y - 10.5, x + 10.5, y + 10.5, CYAN, al * g[1], 1.8, r=3.5)
    _a0_kept(c, tb)
    th = win(tb, 13.8, 15.6, 0.5)                                    # the two agree
    if th > 0:
        assert P1.pi3(round(P1.STEP * p) % 12) == round(2 * p) % 3
        x1, y1 = P1.spos(2 * p); seg(c, x, y, x1, y1, GOLD, 0.8 * th, 1.2)


# ------------------------------------------------------------ xcrt (Q5): one register of twelve, or two small ones side by side
X_SEQ, R3_SEQ, R4_SEQ = [0, 5, 10, 3], [0, 2, 1, 0], [0, 1, 2, 3]
assert all(aq.split12(x) == (r3, r4) and aq.join12(r3, r4) == x for x, r3, r4 in zip(X_SEQ, R3_SEQ, R4_SEQ))
assert all(((a + 5) % 12, (b + 2) % 3, (d + 1) % 4) == e for (a, b, d), e in zip(zip(X_SEQ, R3_SEQ, R4_SEQ), list(zip(X_SEQ, R3_SEQ, R4_SEQ))[1:]))
CRT_X, CRT_3, CRT_4 = (5.0, 7.0, 7.9), (5.0, 8.9, 10.1), (5.0, 9.4, 11.0)                # when each register takes its steps
_tab = lambda col, row: (280 + 44 * col, 130 + 44 * row)

def _crt_kept(c, tb):
    """The table: every count is one pair. And the dial of twelve, whose hand is the count."""
    for n in range(12):
        x, y = _tab(n % 4, n % 3); rect(c, x - 16, y - 16, x + 16, y + 16, SILVER, 0.35, 0.9, r=3)
        circ(c, x, y, 5, GOLD, 1, fill=True); text(c, str(n), x + 7, y - 6, 9, SILVER, 0.8)
    LA.dial(c, 530, 180, 48, 12, 0, col=GOLD, frac=5 * steps(tb, CRT_X))
    text(c, 'three', 70, 154, 10.5, SILVER, 0.8, 'r'); text(c, 'four', 70, 244, 10.5, SILVER, 0.8, 'r')

def _crt_dials(c, tb):
    LA.dial(c, 130, 150, 40, 3, 0); LA.dial(c, 130, 240, 30, 4, 0)
    text(c, 'count: 12', 530, 250, 11, SILVER, 0.9 * (1 - ss(1.2, 2.4, tb)), 'c')

def _crt_machine(c, tb):
    px, p3, p4 = steps(tb, CRT_X), steps(tb, CRT_3), steps(tb, CRT_4)
    late = ss(3.0, 4.2, tb)
    for (x, y, seq, p, rule) in ((130, 150, R3_SEQ, p3, '+ 2   mod 3'), (130, 240, R4_SEQ, p4, '+ 1   mod 4'), (530, 260, X_SEQ, px, '+ 5   mod 12')):
        cell(c, x, y, 1.0, 12.0); roll(c, x, y, [str(v) for v in seq], p, 1.0, 12); text(c, rule, x, y + 28, 9, WH, 0.85 * late, 'c', TFM)
    text(c, 'twelve', 510, 264, 10.5, SILVER, 0.8 * late, 'r')
    text(c, 'no wire between them', 130, 202, 9, SILVER, 0.75 * ss(8.4, 9.4, tb), 'c', TFI)

def xcrt(c, kind, u, tb, tq):
    g = stage(tb, 1.2, 4.2); px, p3, p4 = steps(tb, CRT_X), steps(tb, CRT_3), steps(tb, CRT_4)
    swap(c, g, lambda: _crt_dials(c, tb), lambda: _crt_machine(c, tb), lambda: _crt_kept(c, tb))
    m = ss(4.2, 5.0, tb)                                             # where the state stands on the table, by each account
    x, y = _tab(lerp([n % 4 for n in X_SEQ], px), lerp([n % 3 for n in X_SEQ], px)); circ(c, x, y, 8.0, WH, m, 1.3)
    x2, y2 = _tab(lerp(R4_SEQ, p4), lerp(R3_SEQ, p3)); circ(c, x2, y2, 11.5, CYAN, m, 1.5)
    e = win(tb, 12.0, 13.7, 0.4)
    if e > 0:
        assert abs(x - x2) < 1e-6 and abs(y - y2) < 1e-6; circ(c, x, y, 15.5, GOLD, e, 1.4)


# ------------------------------------------------------------ xex (Q8): one map, two operations
_X = aq.P_OPEN[:2, :2]; _T = np.array([[0.5, 0.5], [0.5, -0.5]])
assert np.allclose(_X, [[0, 1], [1, 0]], atol=1e-9) and np.allclose(_T @ _X @ np.linalg.inv(_T), [[1, 0], [0, -1]], atol=1e-9)   # A14(d): an exchange; in sum and difference, a sign
assert np.allclose(_X @ _X, np.eye(2), atol=1e-9)                                                                                # done twice, everything is as it was
EX_X0, EX_X1 = 78.0, 258.0
EX_ROWS = ((124.0, 150.0, 'A', 'B', (('1', '0'), ('0', '1')), (('0', '1'), ('1', '0')), True, 'two cells exchange what they hold', 142.0),
           (194.0, 220.0, 's', 'd', (('.5', '.5'), ('.5', '−.5')), (('.5', '.5'), ('−.5', '.5')), False, 'each cell alone; one changes sign', 204.0))
EX_HW = (10.0, 14.0)                                                 # half-width of a cell in each row

def _ex_kept(c, tb=99.0):
    """The two readings the study ended on, as they stood there: frames, and the map in sum and difference.
    (The first frame was unlit when the study stopped; it lights before the pendulums begin to leave.)"""
    for i in (0, 1):
        y0 = 104 + 62 * i; rect(c, P3.KX0, y0, P3.KX1, y0 + 52, GOLD, 0.9 * (ss(0.0, 1.6, tb) if i == 0 else 1.0), 1.3, r=5)
    y = 204.0
    text(c, '(s, d)', P3.KX0 + 52, y + 5, 13, GOLD, 1.0, 'c'); arrow(c, P3.KX0 + 100, y, P3.KX0 + 132, y, GOLD, 0.9, 1.1, 5); text(c, '(s, −d)', P3.KX0 + 170, y + 5, 13, GOLD, 1.0, 'c')

def _ex_first(c, a):
    """The first reading, in notation: it takes the place of the study's two circles as they leave."""
    y = 142.0
    text(c, '(A, B)', P3.KX0 + 52, y + 5, 13, GOLD, a, 'c'); arrow(c, P3.KX0 + 100, y, P3.KX0 + 132, y, GOLD, 0.9 * a, 1.1, 5); text(c, '(B, A)', P3.KX0 + 170, y + 5, 13, GOLD, a, 'c')

def _ex_machine(c, tb):
    run1, back, run2 = ss(7.0, 8.8, tb), ss(10.2, 11.2, tb), ss(12.0, 13.8, tb)
    for i, (ya, yb, na, nb, left, right, cross, lab, ym) in enumerate(EX_ROWS):
        text(c, ('in the vessels’ own coordinates', 'in sum and difference')[i], P3.KX0 + 10, 104 + 62 * i + 15, 9.5, SILVER, 0.7, 'l', TFI)
        for (y0, y1, nm, lv, rv) in ((ya, yb if cross else ya, na, left[0], right[1 if cross else 0]), (yb, ya if cross else yb, nb, left[1], right[0 if cross else 1])):
            hw = EX_HW[i]; seg(c, EX_X0 + hw, y0, EX_X1 - hw, y1, SILVER, 0.55, 1.0)
            rect(c, EX_X0 - hw, y0 - 10, EX_X0 + hw, y0 + 10, SILVER, 0.8, 1.0, r=2.5); text(c, nm, EX_X0 - hw - 8, y0 + 4, 10.5, SILVER, 0.85, 'r')
            roll(c, EX_X0, y0, list(lv), back)
            for f in (run1, run2): pulse(c, EX_X0 + hw, y0, EX_X1 - hw, y1, f)
        for k, yy in enumerate((ya, yb)):
            rect(c, EX_X1 - EX_HW[i], yy - 10, EX_X1 + EX_HW[i], yy + 10, SILVER, 0.8, 1.0, r=2.5); rv = right[k]
            text(c, rv[0], EX_X1, yy + 3.8, 10.5, WH, ss(8.5, 9.1, tb) * (1 - ss(10.2, 10.8, tb)), 'c', TFM); text(c, rv[1], EX_X1, yy + 3.8, 10.5, WH, ss(13.5, 14.1, tb), 'c', TFM)
        if not cross:
            xm = (EX_X0 + EX_X1) / 2; circ(c, xm, yb, 7.5, INK, 1.0, fill=True); circ(c, xm, yb, 7.5, SILVER, 0.85, 1.0); text(c, '−', xm, yb + 3.6, 10.5, WH, 0.95, 'c', TFM)
        text(c, lab, (EX_X0 + EX_X1) / 2, yb + 24, 9, SILVER, 0.8, 'c', TFI)
        seg(c, EX_X1 + 20, ym, P3.KX0 - 6, ym, SILVER, 0.35, 0.9, (2, 4))
    text(c, 'before', EX_X0, 106, 9, SILVER, 0.6, 'c', TFI); text(c, 'after', EX_X1, 106, 9, SILVER, 0.6, 'c', TFI)
    text(c, 'done twice, everything is as it was', (EX_X0 + EX_X1) / 2, 272, 9.5, WH, 0.9 * win(tb, 14.0, 17.4, 0.5), 'c', TFI)

def xex(c, kind, u, tb, tq):
    g = stage(tb, 2.0, 5.6)
    swap(c, g, lambda: LV.C3(c, LV.C3.dur, False), lambda: _ex_machine(c, tb), lambda: _ex_kept(c, tb))
    _ex_first(c, ss(0.55, 1.0, g[0]))                               # once the two circles have all but gone


# ------------------------------------------------------------ xmodes (Q8): twelve cells that wait on their neighbours, or twelve channels that wait on no one
_ev = np.linalg.eigvalsh(aq.ring_matrix()); _F = np.exp(2j * np.pi * np.outer(np.arange(12), np.arange(12)) / 12) / math.sqrt(12)
assert np.allclose(sorted(_ev), sorted(aq.ring_levels()), atol=1e-9)                                           # A17(a): the seven levels 1, 3, …, 13
assert np.allclose(_F.conj().T @ aq.ring_matrix() @ _F, np.diag(aq.ring_levels()), atol=1e-9)                  # A9(a): in the Fourier modes the ring is twelve separate channels
assert np.allclose(_F @ _F.conj().T, np.eye(12), atol=1e-12)                                                   # the change of coordinates is exact and can be undone
CHAN = [(k, j) for k in range(7) for j in range(1 if k in (0, 6) else 2)]                                      # the channels of each level
assert len(CHAN) == 12 and all(sum(1 for m in range(12) if min(m, 12 - m) == k) == sum(1 for kk, _ in CHAN if kk == k) for k in range(7))
MX, MY, MR = 180.0, 172.0, 70.0

def _modes_kept(c):
    for k in range(7):
        LA.bar(c, 360 + 30 * k, 250, 9.0 * (2 * k + 1), GOLD, 0.9, 16); text(c, str(2 * k + 1), 360 + 30 * k, 266, 10, SILVER, 0.9, 'c')
    text(c, 'levels of stiffness: 1, 3, 5 … 13', 450, 90, 11, SILVER, 0.9, 'c')

def _modes_ring(c, tq):                                              # the ring of vessels, as Q8 drew it
    for n in range(12):
        g = -math.pi / 2 + n * math.pi / 6; r = 70 + 9 * math.cos(2 * g) * math.sin(tq * 2.2)
        circ(c, MX + r * math.cos(g), MY + r * math.sin(g), 5, CYAN, 0.95, 1.2)
        g2 = g + math.pi / 6; seg(c, MX + 70 * math.cos(g), MY + 70 * math.sin(g), MX + 70 * math.cos(g2), MY + 70 * math.sin(g2), SILVER, 0.3, 0.9)

def _modes_machine(c, tb, tq):
    P = [(MX + MR * math.cos(-math.pi / 2 + n * math.pi / 6), MY + MR * math.sin(-math.pi / 2 + n * math.pi / 6)) for n in range(12)]
    f = ss(0.0, 1.0, (tq * 0.45) % 1.0)                              # every cell takes from both neighbours at once
    for n in range(12):
        (x0, y0), (x1, y1) = P[n], P[(n + 1) % 12]; seg(c, x0, y0, x1, y1, SILVER, 0.5, 0.9)
        pulse(c, x0, y0, x1, y1, f, 0.8, 1.8); pulse(c, x1, y1, x0, y0, f, 0.8, 1.8)
    for (x, y) in P: rect(c, x - 6.5, y - 6.5, x + 6.5, y + 6.5, INK, 1.0, fill=True, r=2); cell(c, x, y, 1.0, 6.5)
    text(c, 'twelve cells, each waiting on its neighbours', MX, 268, 9.5, SILVER, 0.8, 'c', TFI)
    ch = ss(6.0, 8.0, tb)
    for i, (k, j) in enumerate(CHAN):                                # the channels stand on their levels; each is advanced when it likes
        n = 1 if k in (0, 6) else 2; x = 360 + 30 * k + (0 if n == 1 else (-7 + 14 * j)); y = 250 - 9.0 * (2 * k + 1) - 12
        cell(c, x, y, ch, 5.5); ph = (tq * (0.31 + 0.043 * ((i * 5) % 12)) + 0.37 * i) % 1.0
        circ(c, x, y, 2.2, CYAN, ch * (0.3 + 0.7 * win(ph, 0.0, 0.5, 0.2)), fill=True)
    text(c, 'twelve channels, none waiting', 450, 286, 9.5, SILVER, 0.8 * ch, 'c', TFI)
    ar = ss(8.2, 9.6, tb)
    arrow(c, 286, 172, 330, 172, SILVER, 0.6 * ar, 1.0, 5); arrow(c, 330, 172, 286, 172, SILVER, 0.6 * ar, 1.0, 5)
    text(c, 'change of', 308, 158, 9, SILVER, 0.75 * ar, 'c', TFI); text(c, 'coordinates', 308, 190, 9, SILVER, 0.75 * ar, 'c', TFI)

def xmodes(c, kind, u, tb, tq):
    if kind != 'xmodes': tb = DUR[(8, 'xmodes')]                     # at rest under the finding: both organizations, still at work
    g = stage(tb, 1.5, 5.0)
    swap(c, g, lambda: _modes_ring(c, tq), lambda: _modes_machine(c, tb, tq), lambda: _modes_kept(c))
    if kind == 'xmodes': strata(c, 1 - g[0], 1.0, g[1], win(u, 0.0, 1.0, 0.06))


# ------------------------------------------------------------ xgate (Q9): the level becomes a digit
def _half_adder(a, b):
    n = aq.nand; c_ = n(a, b); d = n(a, c_); e = n(b, c_); return n(c_, c_), n(d, e)      # A10(d): four junctions give the parity; a fifth, the carry
assert all(2 * hi + lo == a + b for a in (0, 1) for b in (0, 1) for hi, lo in [_half_adder(a, b)])   # a + b = (a ⊕ b) + 2ab: the count of high inputs, in two digits
B_J = 0.5                                                            # every junction of the network is read at the middle of the NAND window
assert aq.NAND_WINDOW[0] < B_J <= aq.NAND_WINDOW[1]
G_ROWS = [(1, 1), (0, 0), (0, 1), (1, 0), (1, 1)]                    # the settings shown; the study ends on (1, 1)
G_T = (9.6, 12.2, 14.8, 17.4)
GA, GB = (38.0, 120.0), (38.0, 222.0)
GP = dict(c=(96.0, 171.0), d=(154.0, 128.0), e=(154.0, 214.0), y=(212.0, 171.0), k=(212.0, 256.0))
GOUT = dict(hi=(268.0, 120.0), lo=(292.0, 120.0))
GW, GH = 11.0, 14.0
G_OUT, G_MV, G_IN = (2.0, 4.4), (4.4, 6.4), (6.0, 8.0)             # the apparatus leaves; its level goes to the first junction's place; the network arrives

def _g_inputs(tb):
    p = steps(tb, G_T, 0.9); return lerp([r[0] for r in G_ROWS], p), lerp([r[1] for r in G_ROWS], p), p

def _g_values(a, b):
    """The network on values between 0 and 1: each junction's level is the mean of its two inputs and the reference; its digit is 1 below the bias."""
    out = lambda L: 1 - ss(B_J - 0.07, B_J + 0.07, L); v = {}
    for name, (i, j) in (('c', ('a', 'b')), ('d', ('a', 'c')), ('e', ('b', 'c')), ('y', ('d', 'e')), ('k', ('c', 'c'))):
        src = dict(v, a=a, b=b); L = (src[i] + src[j]) / 3; v[name] = out(L); v['L' + name] = L
    return v

def _wire(c, pts, v, a=1.0):
    line(c, pts, CYAN, a * (0.28 + 0.67 * v), 1.0 + 0.8 * v)

def _junction(c, x, y, L, a=1.0, drawn=False):
    """A junction, read as a digit: inside, its level against the bias; outside, 0 or 1. `drawn`: an extension of the model, outlined in dashes."""
    rect(c, x - GW, y - GH, x + GW, y + GH, INK, a, fill=True, r=3)
    if drawn: [seg(c, p[0], p[1], q[0], q[1], SILVER, 0.9 * a, 1.0, (3, 2)) for p, q in (((x - GW, y - GH), (x + GW, y - GH)), ((x + GW, y - GH), (x + GW, y + GH)), ((x + GW, y + GH), (x - GW, y + GH)), ((x - GW, y + GH), (x - GW, y - GH)))]
    else: rect(c, x - GW, y - GH, x + GW, y + GH, SILVER, 0.8 * a, 1.0, r=3)
    h = 2 * GH - 6; top = lambda q: y + GH - 3 - h * q / 0.78
    rect(c, x - 4, top(max(0.03, L)), x + 4, y + GH - 3, GOLD, 0.6 * a, fill=True); seg(c, x - 4, top(max(0.03, L)), x + 4, top(max(0.03, L)), GOLD, a, 1.4)
    seg(c, x - 8, top(B_J), x + 8, top(B_J), VIOLET, 0.95 * a, 1.0, (2, 2))

def _g_kept(c, tb):
    """What the study leaves: the square folded to its three levels, the level column, and what the level counts."""
    a_, b_, p = _g_inputs(tb); mv = ss(G_MV[0], G_MV[1], tb)
    fx, fy, h = 412.0, 256.0, 22.0
    P = {(0, 0): (fx - h, fy + h), (1, 0): (fx + h, fy + h), (0, 1): (fx + h, fy + h), (1, 1): (fx + h, fy - h)}
    for q, r_ in (((0, 0), (1, 0)), ((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 1), (1, 1))): seg(c, P[q][0], P[q][1], P[r_][0], P[r_][1], GOLD, 0.7, 1.1)
    for k_, (x, y) in P.items(): circ(c, x, y, 3.0, GOLD, 1.0, fill=True)
    for lab, (x, y) in (('0', (fx - h - 12, fy + h + 4)), ('1', (fx + h + 12, fy + h + 4)), ('2', (fx + h + 12, fy - h + 4))): text(c, lab, x, y, 10, GOLD, 1.0, 'c')
    TX = P4.TX; row = lerp([P4.ROWS.index(r) for r in G_ROWS], p)      # the table's level column, and the row in force
    text(c, 'level', TX[2], 92, 10, SILVER, 0.85, 'c'); rect(c, TX[0] - 18, 120 + 24 * row - 15, TX[4] + 24, 120 + 24 * row + 7, GOLD, 0.8, 1.0, r=3)
    for i in range(4): text(c, ('0', '⅓', '⅓', '⅔')[i], TX[2], 120 + 24 * i, 12, GOLD, 0.55 + 0.4 * max(0.0, 1 - abs(row - i)), 'c')
    cnt = a_ + b_; q0, q1 = ((fx - h, fy + h), (fx + h, fy + h)) if cnt <= 1 else ((fx + h, fy + h), (fx + h, fy - h)); f = cnt if cnt <= 1 else cnt - 1
    circ(c, q0[0] + (q1[0] - q0[0]) * f, q0[1] + (q1[1] - q0[1]) * f, 7.5, CYAN, 0.9, 1.3)
    # the meeting point's level: it stands through the change, then goes into the first junction of the network
    L = aq.level(a_, b_); x = P4.GX + (GP['c'][0] - P4.GX) * mv; sc = 1 - mv
    if sc > 0.02:
        yb = P4.BASE + (GP['c'][1] + GH - 3 - P4.BASE) * mv; w = 34.0 + (8.0 - 34.0) * mv; un = P4.UNIT + ((2 * GH - 6) / 0.78 - P4.UNIT) * mv
        if mv < 1e-6: P4.column(c, P4.GX, L, GOLD, 1.0, 34.0, 0.78)
        else:
            rect(c, x - w / 2 + 2 * sc, yb - max(2.0, un * L), x + w / 2 - 2 * sc, yb - 1 * sc, GOLD, 0.55 + 0.05 * mv, fill=True)
            seg(c, x - w / 2 + 2 * sc, yb - max(2.0, un * L), x + w / 2 - 2 * sc, yb - max(2.0, un * L), GOLD, 1.0, 1.6 - 0.2 * mv)
    fa = ss(15.0, 16.4, tb)                                          # the paper's relation, A10(d): the parity from four junctions, the carry by arithmetic
    text(c, 't = a + b      y = a ⊕ b', 548, 250, 11, GOLD, fa, 'c'); text(c, '(t − y) / 2  =  ab', 548, 268, 11, GOLD, fa, 'c')

def _g_machine(c, tb):
    a_, b_, p = _g_inputs(tb); v = _g_values(a_, b_); on = ss(G_IN[1] - 0.8, G_IN[1] + 0.2, tb)
    X = lambda n: GP[n][0]; Y = lambda n: GP[n][1]
    _wire(c, [(GA[0] + 10, GA[1]), (64, GA[1]), (64, Y('c') - 5), (X('c') - GW, Y('c') - 5)], a_)
    _wire(c, [(GB[0] + 10, GB[1]), (64, GB[1]), (64, Y('c') + 5), (X('c') - GW, Y('c') + 5)], b_)
    _wire(c, [(GA[0] + 10, GA[1]), (X('d') - GW, GA[1])], a_); _wire(c, [(GB[0] + 10, GB[1]), (X('e') - GW, GB[1])], b_)
    _wire(c, [(X('c') + GW, Y('c')), (122, Y('c')), (122, Y('d') + 8), (X('d') - GW, Y('d') + 8)], v['c']); _wire(c, [(122, Y('c')), (122, Y('e') - 8), (X('e') - GW, Y('e') - 8)], v['c'])
    _wire(c, [(122, Y('e') - 8), (122, Y('k') - 5), (X('k') - GW, Y('k') - 5)], v['c']); _wire(c, [(122, Y('k') - 5), (122, Y('k') + 5), (X('k') - GW, Y('k') + 5)], v['c'])
    _wire(c, [(X('d') + GW, Y('d')), (182, Y('d')), (182, Y('y') - 5), (X('y') - GW, Y('y') - 5)], v['d']); _wire(c, [(X('e') + GW, Y('e')), (182, Y('e')), (182, Y('y') + 5), (X('y') - GW, Y('y') + 5)], v['e'])
    _wire(c, [(X('y') + GW, Y('y')), (GOUT['lo'][0], Y('y')), (GOUT['lo'][0], GOUT['lo'][1] + 11)], v['y']); _wire(c, [(X('k') + GW, Y('k')), (GOUT['hi'][0], Y('k')), (GOUT['hi'][0], GOUT['hi'][1] + 11)], v['k'])
    for nm in ('c', 'd', 'e', 'y', 'k'): _junction(c, X(nm), Y(nm), v['L' + nm], 1.0 if nm != 'c' else on, drawn=nm == 'k')
    text(c, 'the twos, drawn as a fifth junction', 548, 286, 9, SILVER, 0.8 * ss(15.6, 17.0, tb), 'c', TFI)
    rect(c, X('c') - GW, Y('c') - GH, X('c') + GW, Y('c') + GH, SILVER, 0.8 * (1 - on), 1.0, r=3)
    for (x, y), seq, nm in ((GA, [r[0] for r in G_ROWS], 'a'), (GB, [r[1] for r in G_ROWS], 'b')):
        cell(c, x, y, 1.0, 10.0); roll(c, x, y, [str(s) for s in seq], p); text(c, nm, x, y - 16, 10.5, SILVER, 0.85, 'c')
    for key, idx in (('hi', 0), ('lo', 1)):
        x, y = GOUT[key]; cell(c, x, y, 1.0, 11.0); roll(c, x, y, [str(_half_adder(*r)[idx]) for r in G_ROWS], p, 1.0, 12)
    text(c, 'the count', (GOUT['hi'][0] + GOUT['lo'][0]) / 2, GOUT['hi'][1] - 20, 9.5, SILVER, 0.8, 'c', TFI)
    text(c, 'each box is one junction: its level, read against its bias', 150, 290, 9, SILVER, 0.75 * ss(8.4, 9.6, tb), 'c', TFI)
    # the table of the same instrument, now in digits
    TX = P4.TX
    for x, hd in zip(TX, ('a', 'b', '', 'twos', 'units')): text(c, hd, x, 92, 10, SILVER, 0.85, 'c')
    seg(c, TX[0] - 16, 99, TX[4] + 22, 99, SILVER, 0.4, 0.9)
    row = lerp([P4.ROWS.index(r) for r in G_ROWS], p)
    for i, (a, b) in enumerate(P4.ROWS):
        y = 120 + 24 * i; al = 0.55 + 0.4 * max(0.0, 1 - abs(row - i)); hi, lo = _half_adder(a, b)
        text(c, str(a), TX[0], y, 12, WH, al, 'c'); text(c, str(b), TX[1], y, 12, WH, al, 'c')
        text(c, str(hi), TX[3], y, 12, WH, al, 'c', TFM); text(c, str(lo), TX[4], y, 12, WH, al, 'c', TFM)

def xgate(c, kind, u, tb, tq):
    if kind != 'xgate': tb = DUR[(9, 'xgate')]
    g = ss(G_OUT[0], G_OUT[1], tb), ss(G_IN[0], G_IN[1], tb)
    swap(c, g, lambda: LV.C4(c, LV.C4.dur, False), lambda: _g_machine(c, tb), lambda: _g_kept(c, tb))

def q9_tree(c, kind, u, tb, tq):
    layer(c, 1 - ss(0.0, 0.2, u), lambda: xgate(c, 'rest', 1.0, 0.0, tq)); NP.D3(c, 0.03 + 0.74 * u, tb, NP.TESS)


# ------------------------------------------------------------ ti (17): the instruments made on the way
TI_AT = [(350.0, 124.0), (455.0, 124.0), (560.0, 124.0), (350.0, 214.0), (455.0, 214.0), (560.0, 214.0)]
TI_LAB = ['a register of states', 'steps composed', 'a reading, and what it keeps', 'coordinates that move alone', 'an exchange that loses nothing', 'a level read as a digit']
TI_W = 92.0

def _ti_glyph(c, k, x, y, a, tq):
    if k == 0:
        for i, d in enumerate('1011'): cell(c, x - 24 + 16 * i, y, a, 6.5); text(c, d, x - 24 + 16 * i, y + 3.2, 8.5, WH, a, 'c', TFM)
    elif k == 1:
        P = lambda q: (x + 20 * math.cos(-math.pi / 2 + 2 * math.pi * q / 12), y + 20 * math.sin(-math.pi / 2 + 2 * math.pi * q / 12))
        circ(c, x, y, 20, SILVER, 0.3 * a, 0.9)
        for p, q in ((0, 5), (5, 10)): arrow(c, P(p)[0], P(p)[1], P(q)[0], P(q)[1], CYAN, 0.9 * a, 1.1, 4)
        arrow(c, P(0)[0], P(0)[1], P(10)[0], P(10)[1], GOLD, a, 1.6, 5)
    elif k == 2:
        L = _lc(); L.draw_map(c, L.ALLG, x=x - 44, y=y - 13, s=1.0, a=a)
    elif k == 3:
        for i in range(12): circ(c, x - 34 + 9 * (i % 4), y - 9 + 9 * (i % 3), 1.8, GOLD, a, fill=True)
        for i, xx in enumerate((x + 14, x + 34)): cell(c, xx, y, a, 7.0); text(c, ('2', '1')[i], xx, y + 3.2, 8.5, WH, a, 'c', TFM)
    elif k == 4:
        for (y0, y1) in ((y - 9, y + 9), (y + 9, y - 9)):
            cell(c, x - 30, y0, a, 6.5); cell(c, x + 30, y0, a, 6.5); seg(c, x - 23, y0, x + 23, y1, SILVER, 0.6 * a, 1.0)
        pulse(c, x - 23, y - 9, x + 23, y + 9, ss(0.0, 1.0, (tq * 0.4) % 1.0), a, 2.0); pulse(c, x - 23, y + 9, x + 23, y - 9, ss(0.0, 1.0, (tq * 0.4) % 1.0), a, 2.0)
    else:
        _wire(c, [(x - 36, y - 5), (x - 20, y - 5)], 1.0, a); _wire(c, [(x - 36, y + 5), (x - 20, y + 5)], 0.0, a); _wire(c, [(x - 9 + GW, y), (x + 22, y)], 1.0, a)
        _junction(c, x - 9, y, 1 / 3, a); cell(c, x + 30, y, a, 7.0); text(c, '1', x + 30, y + 3.2, 8.5, WH, a, 'c', TFM)

def ti(c, kind, u, tb, tq):
    LT.transit(c, 't2', 1.0, DUR[(17, 't2')], tq)                    # what the turn kept stands as the passage left it
    for k in range(6):
        a = ss(1.0 + 1.6 * k, 2.2 + 1.6 * k, tb) * (1 - ss(DUR[(17, 'ti')] - 1.6, DUR[(17, 'ti')] - 0.4, tb))
        if a <= 0: continue
        x, y = TI_AT[k]; layer(c, a, lambda: _ti_glyph(c, k, x, y, 1.0, tq)); wrap(c, TI_LAB[k], x, y + 36, TI_W, 9, SILVER, 0.85 * a, 'c', 1.25, TFI)


# ------------------------------------------------------------ what logos_c needs
# ------------------------------------------------------------ Part V opens from the instruments
# Each scene of Part V begins with an instrument made earlier, in the form it had there; it is set to the scene's numbers and
# becomes the scene's first picture. The last frame of each opening is the study's own first frame.
P7, P8, P9, lib = LV.P7, LV.P8, LV.P9, LV.lib
X14_REG, X14_T = (3, 8, 1), (3.0, 4.6)                              # the register of twelve takes two of its steps of five
assert all((a + 5) % 12 == b for a, b in zip(X14_REG, X14_REG[1:]))
assert all(P7.pi(P7.F(g)) == P7.FB[P7.pi(g)] for g in range(P7.NG)) and P7.NG == 35 and P7.NQ == 7      # A0(a) on the scene's numbers: the reading of seven has a rule of its own
_c12 = lambda k: (P7.CXW + (P7.RR - 6) * math.cos(-math.pi / 2 + math.pi * k / 6), P7.CYW + (P7.RR - 6) * math.sin(-math.pi / 2 + math.pi * k / 6))      # a little inside the carrier's ring, clear of the wall
assert math.hypot(_c12(X14_REG[-1])[0] - P7.ring(P7.G0)[0], _c12(X14_REG[-1])[1] - P7.ring(P7.G0)[1]) < 7.0      # the register's lit cell ends where the carrier's state begins

def _x14(c, tb):
    """An interior, a wall and the place of a reading (what the turn left); then the register and its step go inside, and the reading lights at the wall."""
    CXW, CYW, RW, BX = P7.CXW, P7.CYW, P7.RW, P7.BX
    reg = ss(0.8, 2.4, tb) * (1 - ss(6.2, 7.4, tb)); rule = ss(2.2, 3.0, tb) * (1 - ss(6.2, 7.4, tb)); big = ss(7.6, 9.0, tb); rd = ss(9.6, 11.0, tb)
    words = 1 - ss(11.6, 12.6, tb); out = 1 - ss(12.0, 13.0, tb)
    circ(c, CXW, CYW, RW, SILVER, 0.6, 1.2); circ(c, CXW, CYW, RW - 3, SILVER, 0.22, 0.8); text(c, 'inside', CXW, CYW - RW - 8, 9.5, SILVER, 0.75, 'c', TFI)
    if reg > 0:                                                      # a register of twelve states, as in Q5: cells in a ring, one lit
        p = steps(tb, X14_T, 0.9); x, y = lerp([_c12(k)[0] for k in X14_REG], p), lerp([_c12(k)[1] for k in X14_REG], p)
        for k in range(12): cell(c, _c12(k)[0], _c12(k)[1], reg, 6.0)
        rect(c, x - 8, y - 8, x + 8, y + 8, CYAN, reg, 1.8, r=3.5)
    for k in range(P7.NG):
        if big > 0: x, y = P7.ring(k); circ(c, x, y, 1.5, CYAN, 0.6 * big, fill=True)
    read = P7.pi(P7.G0)
    if rd > 0: lib.poly(c, [P7.ring(read + P7.NQ * m) for m in range(5)], GOLD, 0.75 * rd, 1.3)
    if big > 0: lib.token(c, P7.ring(P7.G0)[0], P7.ring(P7.G0)[1], CYAN, big, 4.0)
    circ(c, BX, CYW, 21, INK, 1.0, fill=True); P7.draw_dial(c, BX, CYW, 15, None, 1.0); text(c, 'the reading at the wall', BX + 24, CYW + 38, 9, SILVER, 0.75, 'l', TFI)
    if rd > 0: px, py = P7.dial7(BX, CYW, 15, read); circ(c, px, py, 7.4, GOLD, 0.2 * rd, fill=True); circ(c, px, py, 4.2, GOLD, rd, fill=True)
    text(c, 'a register of twelve states', CXW, CYW + RW + 18, 9.5, SILVER, 0.8 * reg, 'c', TFI); text(c, 'x ← x + 5      mod 12', CXW, CYW + RW + 34, 10, WH, 0.9 * rule, 'c', TFM)
    text(c, 'thirty-five states', CXW, CYW + RW + 18, 9.5, SILVER, 0.8 * big * words, 'c', TFI); text(c, 'x ← 3x + 1      mod 35', CXW, CYW + RW + 34, 10, WH, 0.9 * big * words, 'c', TFM)
    text(c, 'r = x mod 7', BX + 24, CYW + 54, 10, WH, 0.9 * rd * words, 'l', TFM)
    seg(c, 300, 92, 300, 262, SILVER, 0.3 * out, 0.9, (3, 5)); text(c, 'outside', 400, 176, 11, SILVER, 0.85 * out, 'c', TFI)

def t3(c, kind, u, tb, tq):
    """The cut from what the turn kept, as logos_t makes it: now to the bare interior, wall and place of a reading. The instruments fill it in Q14."""
    _x14(c, 0.0); g = 1 - ss(0.7, 1.3, tb)
    if g > 0: LT.kept(c, tq, dashed=True, a=0.8 * g)

def _opening(c, tb, dur, mine, study):
    xfade(c, ss(dur - 1.6, dur - 0.3, tb), mine, lambda: study.content(c, 0.0, 1.0, True))

def xo14(c, kind, u, tb, tq): _opening(c, tb, DUR[(14, 'xo14')], lambda: _x14(c, tb), P7)

X15_3, X15_4 = (1.0,), (2.2,)                                        # each register takes one step of its own
assert len(P8.DL) == len(P8.DR) == 8 and P8.COST[3][5] == P8.DL[3] + P8.DR[5]            # the scene's table: eight by eight, each entry a sum of one part from each side

def _x15(c, tb):
    """Two registers side by side and their table, as in Q5; each is set to eight, and the table becomes the scene's sixty-four pairs."""
    GX0, GY0, CELL = P8.GX0, P8.GY0, P8.CELL
    p3, p4 = steps(tb, X15_3, 0.9), steps(tb, X15_4, 0.9); small = 1 - ss(3.6, 4.6, tb); eight = ss(4.6, 5.6, tb); gr = ss(5.6, 7.4, tb); go = ss(7.0, 9.8, tb); regs = 1 - ss(10.0, 11.0, tb)      # the registers go to their sides first; then the table comes between them
    for r in range(8):
        for q in range(8):
            x1, y1 = GX0 + CELL * q, GY0 + CELL * r
            if r < 3 and q < 4:
                x0, y0 = _tab(q, r); m = lambda a, b: a + (b - a) * go
                rect(c, m(x0 - 16, x1 + 1), m(y0 - 16, y1 + 1), m(x0 + 16, x1 + CELL - 1), m(y0 + 16, y1 + CELL - 1), SILVER, m(0.35, 0.28), m(0.9, 0.7), r=m(3, 2))
            else:
                e = ss(0.45, 1.0, go)
                if e > 0: rect(c, x1 + 1, y1 + 1, x1 + CELL - 1, y1 + CELL - 1, SILVER, 0.28 * e, 0.7, r=2)
    if small > 0:
        for n in range(12): x, y = _tab(n % 4, n % 3); text(c, str(n), x + 7, y - 6, 9, SILVER, 0.8 * small)
        x, y = 280 + 44 * p4, 130 + 44 * p3; circ(c, x, y, 9.5, CYAN, 0.95 * small, 1.5); circ(c, x, y, 3.0, CYAN, 0.95 * small, fill=True)
        text(c, 'three', 70, 154, 10.5, SILVER, 0.8 * small, 'r'); text(c, 'four', 70, 244, 10.5, SILVER, 0.8 * small, 'r')
    for (x0, y0), (x1, y1), (dx, dy), p_, mod in (((130.0, 150.0), (GX0 - 19, GY0 + CELL * 4), (0.0, 24.0), p3, '3'), ((130.0, 240.0), (GX0 + CELL * 4, GY0 - 17), (34.0, 4.0), p4, '4')):
        x, y = x0 + (x1 - x0) * gr, y0 + (y1 - y0) * gr; ox, oy = dx * gr, 24.0 + (dy - 24.0) * gr      # each register goes to its own side of the table
        cell(c, x, y, regs, 10.0); roll(c, x, y, ['0', '1'], p_, regs)
        text(c, 'mod ' + mod, x + ox, y + oy, 9.5, WH, 0.85 * small * regs, 'c', TFM); text(c, 'mod 8', x + ox, y + oy, 9.5, WH, 0.85 * eight * regs, 'c', TFM)

def xo15(c, kind, u, tb, tq): _opening(c, tb, DUR[(15, 'xo15')], lambda: _x15(c, tb), P8)

X16_T = (1.2, 2.2, 3.2)                                              # the register counts: 0, 1, 2, 3
assert len(P9.SNAP[0][2]) == 32 and len(P9.SNAP[0][0]) == 1          # the scene's first picture: thirty-two states, all in one cell

def _x16(c, tb):
    """A register and the row of its states, as in Q2; a fifth mark halves every place, and the thirty-two states are the scene's one space."""
    X0 = P9.X0; p = steps(tb, X16_T, 0.8); five = ss(4.6, 6.6, tb); reg = 1 - ss(7.6, 8.8, tb)
    for i in range(16):                                              # every state of four marks divides in two
        for sg in (-1, 1): x = X0 + 32 * (i + 0.5) + 8 * sg * five; seg(c, x, 162, x, 156, SILVER, 0.9, 2.0)
    s0 = min(2, int(math.floor(p + 1e-9))); f = p - s0; x = X0 + 32 * (s0 + f + 0.5) - 8 * five; circ(c, x, 159, 6.5, CYAN, 0.95 * reg, 1.4)
    cx = CX - 13 * five
    for k in range(5):
        a = reg * (1.0 if k < 4 else ss(0.4, 1.0, five)); xk = cx - 39 + 26 * k; cell(c, xk, REG_Y, a, 9.5)      # the label makes room before the fifth cell arrives
        roll(c, xk, REG_Y, [str((s0 >> k) & 1), str(((s0 + 1) >> k) & 1)] if k < 4 else ['0', '0'], f, a)
    text(c, 'a register', cx + 62 + 13 * five + 26 * ss(0.0, 0.4, five), REG_Y + 4, 9.5, SILVER, 0.8 * reg, 'l', TFI)
    text(c, '4 marks  ·  16 states', CX, 192, 12.5, SILVER, 0.95 * (1 - ss(4.6, 5.4, tb)), 'c'); text(c, '5 marks  ·  32 states', CX, 192, 12.5, SILVER, 0.95 * ss(5.8, 6.6, tb) * (1 - ss(8.6, 9.6, tb)), 'c')

def xo16(c, kind, u, tb, tq): _opening(c, tb, DUR[(16, 'xo16')], lambda: _x16(c, tb), P9)


# ------------------------------------------------------------ second NOUS: architectural recognition
# In seven of the recognition holds, the object the plate has lit is shown for a moment as the machine it was in LOGOS, then left as it was.
# Nothing is retimed: this happens while the hold is already still (hold-fraction 0.56 to 0.86), and nothing gold is touched.
# (The seventh, Plate V's table, comes from the directive on architecture as expression; it was first built in logos_y for animatic v6.)
N2_WIN = (0.56, 0.86)
N2_MEANS = dict(D1='a state', D3='states and their addresses', D2='a transformation that undoes itself', D5a='independent coordinates', D6='independent components', D9a='a boundary and what crosses it', D9b='a composed structure')
assert len({(n % 3, n % 4) for n in range(12)}) == 12 and all(aq.join12(*aq.split12(n)) == n for n in range(12))      # Plate V's table: every one of the twelve is one pair, and comes back from it

def n2_expr(c, name, u, t):
    if name not in N2_MEANS: return
    w = win(u, N2_WIN[0], N2_WIN[1], 0.05); q = min(1.0, max(0.0, (u - N2_WIN[0]) / (N2_WIN[1] - N2_WIN[0])))
    if w <= 0: return
    X, Y = NP.CX, NP.CY
    if name == 'D1':                                                 # the one mark, held in a cell
        cell(c, X, Y, w, 13.0, WH, 1.2)
    elif name == 'D3':                                               # sixteen leaves: the states of a register of four, found by their addresses
        p = steps(q, (0.18, 0.42, 0.66), 0.14); v0 = min(2, int(math.floor(p + 1e-9))); f = p - v0
        for j in range(4):
            x = X - 30 + 20 * j; cell(c, x, 104, w, 8.0); roll(c, x, 104, [str((v0 >> (3 - j)) & 1), str(((v0 + 1) >> (3 - j)) & 1)], f, w, 9.5)
        circ(c, X - 232.5 + 31 * (v0 + f), 268.0, 7.5, WH, 0.95 * w, 1.3)
    elif name == 'D2':                                               # the two points the mirror exchanges: two cells that trade what they hold, and trade it back
        k = NP.RING / 0.5; uu, ww, vv, P = NP.TURNS[0.3]; i = 0.38 * 240; ui, vi, wi = NP.along(uu, i), NP.along(vv, i), NP.along(ww, i)
        px, py = X + (ui - 0.5) * k, Y - vi * k; u2 = (0.25 - 0.09) / ui; qx, qy = X + (u2 - 0.5) * k, Y + wi * math.sqrt(u2) * k
        cell(c, px, py, w, 8.0, WH, 1.1); cell(c, qx, qy, w, 8.0, WH, 1.1)
        for f0, f1 in ((0.12, 0.42), (0.56, 0.86)):
            g = ss(f0, f1, q)
            if 0 < g < 1: pulse(c, px, py, qx, qy, g, w, 2.6); pulse(c, qx, qy, px, py, g, w, 2.6)
    elif name == 'D5a':                                              # the table of pairs: a register of three beside its rows and one of four beneath its columns, stepped side by side (xcrt)
        x = t / 0.9; k0 = int(math.floor(x)); f = ss(0.65, 1.0, x - k0)
        for n_, al in ((k0 % 12, 1 - f), ((k0 + 1) % 12, f)):
            if al <= 0: continue
            circ(c, 438, 130 + 34 * (n_ % 3), 3.0, CYAN, w * al, fill=True); circ(c, 470 + 34 * (n_ % 4), 232, 3.0, CYAN, w * al, fill=True)
            circ(c, 470 + 34 * (n_ % 4), 130 + 34 * (n_ % 3), 7.5, WH, 0.95 * w * al, 1.3)
        for r in range(3): cell(c, 438, 130 + 34 * r, w, 7.0)
        for q_ in range(4): cell(c, 470 + 34 * q_, 232, w, 7.0)
    elif name == 'D6':                                               # sum and difference: two channels, each keeping its own time, with no wire between them
        for yy, rate in ((118.0, 1.0), (196.0, 1.5)):
            cell(c, 210, yy, w, 8.0); circ(c, 210, yy, 3.0, CYAN, w * (0.25 + 0.75 * (0.5 + 0.5 * math.cos(2 * math.pi * rate * t / 2.0))), fill=True)
    elif name == 'D9a':                                              # outside holds only a small register: the reading of the state inside
        x = t / 0.8; k0 = int(math.floor(x)); f = ss(0.65, 1.0, x - k0); rd = lambda k: ((3 * k + 1) % 35) % 7
        cell(c, NP.OUT_XY[0], NP.OUT_XY[1], w, 9.0, WH, 1.1); roll(c, NP.OUT_XY[0], NP.OUT_XY[1], [str(rd(k0)), str(rd(k0 + 1))], f, w, 10.5)
    elif name == 'D9b':                                              # the square, run: two roads leave the carrier together and arrive as one
        s = 0.92; y0, y1 = 196.0 - 34 * s, 196.0 + 34 * s; xa, xb = X - 50 * s, X + 50 * s; g = ss(0.1, 0.8, q)
        for pts in (((xa, y0), (xb, y0), (xb, y1)), ((xa, y0), (xa, y1), (xb, y1))):
            h = min(1.999, 2 * g); j = int(h); (ax, ay), (bx, by) = pts[j], pts[j + 1]
            if 0 < g < 1: pulse(c, ax, ay, bx, by, h - j, w, 2.8)
        circ(c, xb, y1 - 13 * s - 6, 4.0 + 8.0 * ss(0.8, 1.0, q), WH, 0.9 * w * win(q, 0.78, 1.0, 0.08), 1.2)


BEATS = {(2, 'xreg'): xreg, (2, 'found'): xreg, (2, 'open'): xreg, (3, 'title'): q3_title, (5, 'xa0'): xa0, (5, 'xcrt'): xcrt,
         (8, 'xex'): xex, (8, 'xmodes'): xmodes, (8, 'found'): xmodes, (8, 'open'): xmodes, (9, 'xgate'): xgate, (9, 'tree'): q9_tree, (17, 'ti'): ti,
         (17, 't3'): t3, (14, 'xo14'): xo14, (15, 'xo15'): xo15, (16, 'xo16'): xo16}
XFADE = {(5, 'xa0'): (0.0, 0.8)}      # seconds of dissolve from the beat before, and into the beat after. logos_c already dissolves into (5, 'show4') and (8, 'show2'), the beats after xcrt and xex
NOTES = dict(xreg='expression: marks as a register', xa0='expression: a machine and the smaller machine inside it', xcrt='expression: two registers side by side',
             xex='expression: one map, two operations', xmodes='expression: cells and channels', xgate='expression: the level becomes a digit', ti='the instruments made on the way',
             xo14='opening: the register, its step and the reading', xo15='opening: two registers and their table', xo16='opening: the register and the row of its states')

def route(n, f):
    """The scene function for scene n, with this module's beats put in front of it."""
    return lambda c, kind, u, tb, tq: (BEATS[(n, kind)] if (n, kind) in BEATS else f)(c, kind, u, tb, tq)
