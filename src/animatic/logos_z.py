"""The final culmination of LOGOS (brief 25): the general machine, two arrangements of one computation, and what
a small rule makes.

    21  What is a machine, in general?              tm1 tm2 tm3     a tape, a reading, a kept state, a table; C = (q, h, T), F, F^n
    22  What makes a machine general?               uni1 uni2 uni3  a fixed function and what a machine adds; the turning row; G o E = E o F
    23  Can one computation take two arrangements?  ca1 .. ca5      five cells on a ring, x(t+1) = x(t-1) + x_left(t) + x_right(t) mod 2:
                                                                    carried out by a travelling reading, and by a ring that holds the rule; retraced
    24  What can one small rule make?               r1 .. r6, ret   a reversible rule (158R): a table from the cube's eight corners, with the state before
                                                                    added in; its figure from one cell; taken back from its last two rows to that cell

Every picture is drawn from a computation in aq/machines.py (the brief's pseudocode, run), and each beat checks what it shows
before it draws. None of this mathematics is in the Aquarius paper: it is the brief's own, with the abstractions named in
machines.py. Nothing here says how long anything takes on any device: the two arrangements are compared by what they hold and
in what order they use it, never by speed.

Colour, as everywhere: cyan is the state that is changing, gold is what is kept or corresponds, silver is construction.
"""
import math, itertools
import numpy as np
import skia
from core import *
import tl
import machines as M
import logos_x as LX
WH = (255, 255, 255)
steps, lerp, cell, roll, pulse = LX.steps, LX.lerp, LX.cell, LX.roll, LX.pulse
DUR = {(e[3]['n'], e[2]): e[1] for e in tl.LOGOS}

def _lc():
    import logos_c; return logos_c

def label(c, s, x, y, a=1.0, col=SILVER, size=9.0, align='c'):
    text(c, s, x, y, size, col, 0.8 * a, align, TFI)

def digit(c, s, x, y, a=1.0, size=10.5, col=WH):
    if s and s != M.BLANK: text(c, s, x, y + 0.36 * size, size, col, a, 'c', TFM)

def reading(c, x, y, h, a=1.0, w=1.5, dash=None):
    """The reading that stands at one cell: a gold frame about it."""
    if a <= 0: return
    p = paint(GOLD, 0.95 * a, w)
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    c.drawRoundRect(skia.Rect.MakeLTRB(x - h - 3, y - h - 3, x + h + 3, y + h + 3), 3.5, 3.5, p)

def tag(c, s, x, y, a=1.0, w=26.0, col=WH, size=9.0):
    """The small register that keeps the state."""
    rect(c, x - w, y - 9, x + w, y + 9, INK, 0.85 * a, fill=True, r=3); rect(c, x - w, y - 9, x + w, y + 9, SILVER, 0.8 * a, 1.0, r=3)
    text(c, s, x, y + 0.36 * size, size, col, a, 'c', TFM)

def path(c, pts, col, a, w=1.1, dash=None):
    if a <= 0 or len(pts) < 2: return
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    pt = paint(col, a, w)
    if dash: pt.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    c.drawPath(p, pt)

def along(pts, f):
    """The point a fraction f of the way along a polyline."""
    L = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]; d = f * sum(L)
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d <= l or (a, b) == (pts[-2], pts[-1]): g = min(1.0, d / max(l, 1e-9)); return a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g
        d -= l

def dot(c, pts, f, col=CYAN, a=1.0, r=3.0):
    """Something handed along a path: f in [0, 1]."""
    al = ss(0.0, 0.08, f) * (1 - ss(0.92, 1.0, f))
    if al > 0: x, y = along(pts, f); circ(c, x, y, 2 * r, col, 0.18 * a * al, fill=True); circ(c, x, y, r, col, a * al, fill=True)

def note3(c, parts, y=300.0, size=12.5):
    """Notation that arrives in pieces: [(text, x, alpha)], each on its own ground."""
    f = skia.Font(TF, size)
    for s, x, a in parts:
        if a <= 0: continue
        wd = f.measureText(s); rect(c, x - wd / 2 - 8, y - size - 3, x + wd / 2 + 8, y + 5, INK, 0.7 * a, fill=True, r=4); text(c, s, x, y, size, WH, a, 'c')


# ================================================================ 21: the classical machine
T_Y, T_P, T_H = 112.0, 30.0, 12.0
TX = lambda p: CX + T_P * (p - 2.0)
INC_TAPE = {k: ch for k, ch in enumerate('1011')}
TR = []; M.run_turing_machine(M.INC, 'seek', {'done'}, INC_TAPE, trace=TR)          # [(state, head, tape)] before each transition, and at the end
assert len(TR) == 9 and M.read_number(TR[0][2]) == 11 and M.read_number(TR[-1][2]) == 12 and TR[-1][0] == 'done'
assert all((q, h, M.norm(T)) == M.power(lambda C: M.F(M.INC, C), n, (TR[0][0], TR[0][1], M.norm(TR[0][2]))) for n, (q, h, T) in enumerate(TR))      # C_n = F^n(C_0)
RULES = [('seek', '0'), ('seek', '1'), ('seek', M.BLANK), ('carry', '1'), ('carry', '0'), ('carry', M.BLANK)]; assert set(RULES) == set(M.INC)
USED = [RULES.index((q, T.get(h, M.BLANK))) for q, h, T in TR[:-1]]
TM1 = dict(marks=0.5, tape=3.0, read=6.5, state=9.5, table=12.5)
TM2_T0, TM2_D = 1.6, 2.5
SHOW = lambda s: '␣' if s == M.BLANK else s
MOVE = {'R': '→', 'L': '←'}
TB_X, TB_Y, TB_DY = 424.0, 196.0, 13.0
TB_COL = (0.0, 50.0, 92.0, 128.0, 150.0)                              # state, reads | writes, moves, state

def _tape(c, tape_at, a=1.0, ext=1.0, p0=-4, p1=9, y=T_Y, X=TX, h=T_H, size=11.5):
    """The row of cells. tape_at(p) -> (sequence of symbols, place in it): a cell whose symbol is changing rolls."""
    for p in range(p0, p1 + 1):
        far = max(0, -1 - p, p - 5); al = a * (1.0 if far == 0 else ext * max(0.0, 1 - 0.24 * far))
        if al <= 0: continue
        cell(c, X(p), y, al, h); seq, pl = tape_at(p)
        roll(c, X(p), y, [s if s != M.BLANK else '' for s in seq], pl, al, size)
    for sx in (-1, 1):
        for k in range(3): circ(c, (X(p0) - 20 - 7 * k) if sx < 0 else (X(p1) + 20 + 7 * k), y, 1.1, SILVER, 0.5 * a * ext * (1 - 0.25 * k), fill=True)

def _table(c, a, lit=None, part=(0, 0, 0), rows=1.0, la=1.0, low=0.0):
    """The table: for each state and symbol, what to write, where to move, which state next. lit: the row in use; part: how far its
    three entries have been used; la: how far it is lit; low: how far the rows not in use have stepped back."""
    if a <= 0: return
    for x, s in zip(TB_COL, ('state', 'reads', 'writes', 'moves', 'state')): label(c, s, TB_X + x + (14 if x in (0.0, 150.0) else 0), TB_Y - 14, a, SILVER, 8.0)
    seg(c, TB_X + 73, TB_Y - 8, TB_X + 73, TB_Y + TB_DY * 5 + 6, SILVER, 0.4 * a, 0.8)
    for k, key in enumerate(RULES):
        ar = a * ss(k / 6.0, (k + 1) / 6.0, rows); on = lit == k; rest = 0.8 - 0.38 * low; b = ar * (rest + (1 - rest) * la if on else rest); y = TB_Y + TB_DY * k + 3
        w_, d_, q2 = M.INC[key]
        if on: rect(c, TB_X - 6, y - 10, TB_X + 182, y + 3, WH, 0.07 * ar * la, fill=True, r=2)
        text(c, key[0], TB_X + 14, y, 9, WH, b, 'c', TFM); text(c, SHOW(key[1]), TB_X + 50, y, 9, WH, b, 'c', TFM)
        for x, s, pk in ((92.0, SHOW(w_), part[0]), (128.0, MOVE[d_], part[1]), (164.0, q2, part[2])):
            text(c, s, TB_X + x, y, 9, WH, b, 'c', TFM)
            if on and pk > 0: text(c, s, TB_X + x, y, 9, GOLD, ar * la * pk, 'c', TFM)

def _machine(c, tb2, a_tape=1.0, a_read=1.0, a_state=1.0, ext=1.0):
    """The machine at second tb2 of its run (tm2's clock): tape, reading and kept state."""
    x = (tb2 - TM2_T0) / TM2_D; k = min(8, max(0, int(math.floor(x)))); f = min(1.0, max(0.0, x - k)) if k < 8 else 0.0
    q0, h0, T0 = TR[k]; q1, h1, T1 = TR[min(8, k + 1)]
    wr, mv, st = ss(0.30, 0.50, f), ss(0.52, 0.76, f), ss(0.66, 0.86, f)
    _tape(c, lambda p: ([T0.get(p, M.BLANK), T1.get(p, M.BLANK)], wr), a_tape, ext)
    hx = TX(h0 + (h1 - h0) * mv)
    if k < 8 and a_read > 0:
        rd = win(f, 0.02, 0.3, 0.3); circ(c, TX(h0), T_Y, T_H + 9, GOLD, 0.35 * rd * a_read, 1.0)
    reading(c, hx, T_Y, T_H, a_read); seg(c, hx, T_Y + T_H + 3, hx, T_Y + 35, GOLD, 0.8 * min(a_read, a_state), 1.1)
    if a_state > 0:
        rect(c, hx - 26, T_Y + 35, hx + 26, T_Y + 53, INK, 0.85 * a_state, fill=True, r=3); rect(c, hx - 26, T_Y + 35, hx + 26, T_Y + 53, GOLD if TR[k][0] == 'done' else SILVER, 0.8 * a_state, 1.0, r=3)
        roll(c, hx, T_Y + 44, [q0, q1], st, a_state, 9.0)
    return k, f, (wr, mv, st)

def tm(c, kind, u, tb, tq):
    if kind == 'tm1':
        a = {k_: ss(t0, t0 + 1.4, tb) for k_, t0 in TM1.items()}
        for p in range(4): cell(c, TX(p), T_Y, a['marks'] * (1 - a['tape']), T_H)      # four marks in a row; then the row with no last cell
        if a['tape'] > 0: _machine(c, 0.0, a['tape'], a['read'], a['state'], a['tape'])
        else:
            for p in range(4): digit(c, INC_TAPE[p], TX(p), T_Y, a['marks'], 11.5)
        label(c, 'a tape: no last cell', TX(1.5), T_Y - 24, a['tape']); label(c, 'a reading', TX(0) + 20, T_Y + 29, a['read'] * (1 - 0.5 * a['table']), GOLD, 9.0, 'l')
        label(c, 'a state, kept', TX(0) + 34, T_Y + 48, a['state'] * (1 - 0.5 * a['table']), SILVER, 9.0, 'l')
        _table(c, ss(TM1['table'], TM1['table'] + 0.6, tb), rows=ss(TM1['table'], TM1['table'] + 3.2, tb)); label(c, 'a table', TB_X + 88, TB_Y + TB_DY * 6 + 8, a['table'])
        label(c, 'eleven', TX(1.5), T_Y - 24, 0.0); return
    t2 = tb if kind == 'tm2' else DUR[(21, 'tm2')]
    g = ss(0.0, 1.0, tb) if kind == 'tm2' else 1.0                    # the labels of the parts withdraw as the run begins
    t3 = tb if kind == 'tm3' else (0.0 if kind == 'tm2' else DUR[(21, 'tm3')])
    k, f, (wr, mv, st) = _machine(c, t2)
    done = ss(TM2_T0 + 8 * TM2_D, TM2_T0 + 8 * TM2_D + 0.8, t2); run = ss(TM2_T0 - 0.6, TM2_T0, t2)
    label(c, 'a tape: no last cell', TX(1.5), T_Y - 24, 1 - g); label(c, 'a reading', TX(0) + 20, T_Y + 29, 0.5 * (1 - g), GOLD, 9.0, 'l'); label(c, 'a state, kept', TX(0) + 34, T_Y + 48, 0.5 * (1 - g), SILVER, 9.0, 'l')
    label(c, 'eleven', TX(1.5), T_Y - 24, g * (1 - done)); label(c, 'twelve', TX(1.5), T_Y - 24, done)
    dim3 = 1 - 0.55 * ss(0.3, 1.5, t3)
    _table(c, dim3, USED[k] if k < 8 else None, (wr, mv, st), la=run * ss(0.0, 0.1, f) * (1 - ss(0.9, 1.0, f)), low=run)
    label(c, 'a table', TB_X + 88, TB_Y + TB_DY * 6 + 8, (1 - done) * dim3); label(c, 'no row for this state: it stops', TB_X + 88, TB_Y + TB_DY * 6 + 8, done * dim3, GOLD)
    if t3 <= 0: return
    # one configuration; the run as one map taken again and again
    br = ss(0.4, 1.6, t3) * (1 - 0.6 * ss(2.4, 3.6, t3))
    rect(c, TX(-4) - 34, T_Y - 20, TX(9) + 34, T_Y + 60, GOLD, 0.7 * br, 1.0, r=8)
    X0, Y0, DY, CS = 170.0, 184.0, 11.0, 4.8
    n = sum(ss(2.2 + 0.6 * j, 2.8 + 0.6 * j, t3) for j in range(9))
    for j in range(9):
        aj = ss(2.2 + 0.6 * j, 2.8 + 0.6 * j, t3)
        if aj <= 0: continue
        q, h, T = TR[j]; y = Y0 + DY * j
        text(c, 'C' + '₀₁₂₃₄₅₆₇₈'[j], X0 - 30, y + 3.5, 9, SILVER, 0.85 * aj, 'c')
        for p in range(-1, 6):
            x = X0 + 11.5 * (p + 1); cell(c, x, y, 0.75 * aj, CS, SILVER, 0.8); digit(c, T.get(p, M.BLANK), x, y, aj, 8.0)
        x = X0 + 11.5 * (h + 1); rect(c, x - CS - 1.5, y - CS - 1.5, x + CS + 1.5, y + CS + 1.5, GOLD, 0.95 * aj, 1.2, r=2)
        text(c, q, X0 + 11.5 * 7 + 8, y + 3.0, 8, GOLD if q == 'done' else WH, 0.8 * aj, 'l', TFM)
        if j > 0: arrow(c, X0 - 46, y - DY + 3, X0 - 46, y - 3, GOLD, 0.85 * aj, 1.0, 3.5)
    label(c, 'F', X0 - 56, Y0 + DY * 0.5 + 3, ss(2.8, 3.6, t3), GOLD, 10.0)
    big = ss(9.2, 10.6, t3)
    if big > 0:
        xx = X0 + 11.5 * 7 + 52; y0, y1 = Y0, Y0 + DY * 8
        path(c, [(xx - 8, y0), (xx, y0), (xx, y0 + (y1 - y0) * big)], GOLD, 0.9 * big, 1.2)
        if big >= 1: arrow(c, xx, y1, xx - 9, y1, GOLD, 0.9, 1.2, 4.5)
        label(c, 'F⁸', xx + 12, 0.5 * (y0 + y1) + 3, big, GOLD, 10.5)
    note3(c, [('C = (q, h, T)', CX - 190, ss(1.0, 2.0, t3)), ('Cₜ₊₁ = F(Cₜ)', CX, ss(3.4, 4.4, t3)), ('Cₙ = Fⁿ(C₀)', CX + 190, ss(9.6, 10.6, t3))])


# ================================================================ 22: what makes a machine general
# ---- uni1: the table is a function of fixed size; a machine adds a kept state, a repeated step, an extensible row
U_Y, U_P, U_H = 104.0, 26.0, 11.0
UX = lambda p: CX + U_P * p
U_BOX = (CX - 64, 166.0, CX + 64, 214.0)
U_ST, U_NX = (CX - 150, 190.0), (CX + 150, 190.0)
U_LOOP = [(U_NX[0], 199.0), (U_NX[0], 240.0), (U_ST[0], 240.0), (U_ST[0], 199.0)]
U_RD, U_WR, U_MV = [(CX - 8, U_Y + 14), (CX - 8, 166.0)], [(CX + 8, 166.0), (CX + 8, U_Y + 14)], [(CX + 54, 166.0), (CX + 54, U_Y + 22)]
U1 = dict(state=0.5, box=1.8, out=3.2, once=4.6, loop=7.2, rep=10.2, row=14.2)
U_ROW = '0110101'                                                     # what the row holds here: any symbols

def uni1(c, kind, u, tb, tq):
    a = {k_: ss(t0, t0 + 1.2, tb) for k_, t0 in U1.items()}
    grow = sum(ss(U1['row'] + 0.4 + 1.1 * j, U1['row'] + 1.3 + 1.1 * j, tb) for j in range(3))
    for p in range(-7, 9 + 3):
        far = max(0, -3 - p, p - 3); al = max(0.0, 1 - 0.2 * far) if p <= 8 else 0.0
        if p >= 6: al = max(al, 0.75 * ss(0.0, 1.0, grow - (p - 6) * 0.5)) if p <= 11 else al
        if al <= 0: continue
        cell(c, UX(p), U_Y, al, U_H)
        if -3 <= p <= 3: digit(c, U_ROW[p + 3], UX(p), U_Y, al, 11.0)
    reading(c, CX, U_Y, U_H)
    label(c, 'a row that can always be made longer', 600, U_Y - 20, a['row'], WH, 9.0, 'r')
    # the function: state and symbol in; symbol, move and state out
    x0, y0, x1, y1 = U_BOX
    tag(c, 'q', *U_ST, a['state'], 18.0); label(c, 'state', U_ST[0], U_ST[1] - 16, a['state'])
    seg(c, U_ST[0] + 18, U_ST[1], x0, U_ST[1], SILVER, 0.7 * a['state'] * a['box'], 1.1)
    path(c, U_RD, SILVER, 0.7 * a['box']); label(c, 'reads', CX - 14, 146, a['box'], SILVER, 8.5, 'r')
    rect(c, x0, y0, x1, y1, INK, 0.85 * a['box'], fill=True, r=6); rect(c, x0, y0, x1, y1, SILVER, 0.85 * a['box'], 1.2, r=6)
    label(c, 'a fixed network', CX, y0 + 17, a['box'], WH, 9.5); label(c, 'its program: the table', CX, y0 + 31, a['box'], GOLD, 8.5)
    for k in range(6): seg(c, CX - 30 + 11 * k, y1 - 9, CX - 30 + 11 * k + 6, y1 - 9, GOLD, 0.85 * a['box'], 1.6)
    path(c, U_WR, SILVER, 0.7 * a['out']); label(c, 'writes', CX + 13, 146, a['out'], SILVER, 8.5, 'l')
    path(c, U_MV, SILVER, 0.7 * a['out']); label(c, 'moves', CX + 60, 146, a['out'], SILVER, 8.5, 'l')
    for sx in (-1, 1): arrow(c, CX + 54, U_Y + 22, CX + 54 + 12 * sx, U_Y + 22, SILVER, 0.7 * a['out'], 1.0, 3.5)
    seg(c, x1, U_NX[1], U_NX[0] - 18, U_NX[1], SILVER, 0.7 * a['out'], 1.1); tag(c, 'q′', *U_NX, a['out'], 18.0); label(c, 'next state', U_NX[0], U_NX[1] - 16, a['out'])
    label(c, 'any function of a fixed number of marks', CX, y1 + 14, a['once'] * (1 - a['loop']), SILVER, 8.5)
    path(c, U_LOOP, GOLD, 0.9 * a['loop'], 1.3)
    if a['loop'] >= 1: arrow(c, U_ST[0], 206.0, U_ST[0], 200.0, GOLD, 0.9, 1.3, 4.5)
    label(c, 'a state that persists', CX - 72, 256, a['loop'], GOLD, 9.5); label(c, 'a step that repeats', CX + 72, 256, a['rep'], WH, 9.5)
    # what passes: once as a function; then round and round
    def once(f):
        g_in, g_out = ss(0.0, 0.45, f), ss(0.55, 1.0, f)
        dot(c, [(U_ST[0] + 18, U_ST[1]), (x0, U_ST[1])], g_in); dot(c, U_RD, g_in)
        dot(c, U_WR, g_out); dot(c, [(x1, U_NX[1]), (U_NX[0] - 18, U_NX[1])], g_out); dot(c, U_MV, g_out, SILVER, 0.8, 2.4)
    if U1['once'] <= tb < U1['once'] + 2.2: once((tb - U1['once']) / 2.2)
    if tb >= U1['rep']:
        ph = ((tb - U1['rep']) / 2.6) % 1.0
        dot(c, U_LOOP, ss(0.0, 0.5, ph), GOLD)
        if ph >= 0.5: once((ph - 0.5) / 0.5)

# ---- uni2: the turning row. The same run, with the reading fixed and the row carried past it
RUN_S = [M.E((q, h, M.norm(T))) for q, h, T in TR]                    # the states of the turning row: E of each configuration
_sh = (RUN_S[0], ())
RUN_H = [_sh]
for _ in range(8): _sh = M.G_rev(M.INC, _sh); RUN_H.append(_sh)
assert [x[0] for x in RUN_H] == RUN_S and all(M.G(M.INC, RUN_S[k]) == RUN_S[k + 1] for k in range(8))          # G o E = E o F, along the run
assert all(M.turn(M.act(M.lookup(M.INC, RUN_S[k])))[0] == RUN_S[k + 1] for k in range(8))                      # G is look up, act, turn
assert all(M.D(S) == (q, h, M.norm(T)) for S, (q, h, T) in zip(RUN_S, TR))                                      # D o E = id
_b = RUN_H[-1]; BACK = [_b]
for _ in range(8): _b = M.G_back(M.INC, _b); BACK.append(_b)
assert BACK == RUN_H[::-1]                                                                                       # every step retraced, from the complete state
U2_T0, U2_D, U2_B0, U2_BD = 3.0, 1.5, 16.4, 0.45
U2_YT, U2_YB, U2_YS = 106.0, 214.0, 262.0
U2_XT = lambda p: CX + U_P * (p - 2.0)

def _u2_place(tb):
    """Where the run stands at second tb: (index k, fraction f toward the next index, direction +1 forward or -1 back)."""
    if tb < U2_B0:
        x = (tb - U2_T0) / U2_D; k = min(8, max(0, int(math.floor(x)))); return k, (min(1.0, max(0.0, x - k)) if k < 8 else 0.0), 1
    x = (tb - U2_B0) / U2_BD; j = min(8, max(0, int(math.floor(x)))); return 8 - j, (min(1.0, max(0.0, x - j)) if j < 8 else 0.0), -1

def uni2(c, kind, u, tb, tq):
    a = ss(0.2, 1.4, tb); k, f, sg = _u2_place(tb); k2 = min(8, max(0, k + sg)); back = ss(U2_B0 - 0.6, U2_B0, tb)
    q0, h0, T0 = TR[k]; q1, h1, T1 = TR[k2]
    lk, ex, tn = (ss(0.02, 0.22, f), ss(0.26, 0.52, f), ss(0.56, 0.92, f)) if sg > 0 else (ss(0.6, 0.9, f), ss(0.3, 0.6, f), ss(0.0, 0.4, f))
    h = h0 + (h1 - h0) * tn
    at = a * (1 - 0.4 * back)
    # the same cells, in both: gold ties that lean as the row turns
    for p in range(4): seg(c, U2_XT(p), U2_YT + U_H + 4, CX + U_P * (p - h), U2_YB - U_H - 4, GOLD, 0.5 * a, 0.9)
    label(c, 'E', U2_XT(0) - 30 - 6 * h, 0.5 * (U2_YT + U2_YB) + 3, a, GOLD, 11.0)
    # the classical organization: the reading travels (while the row is retraced it follows, as what the row stands for)
    for p in range(-3, 9):
        far = max(0, -1 - p, p - 5); al = at * max(0.0, 1 - 0.26 * far)
        if al > 0: cell(c, U2_XT(p), U2_YT, al, U_H); roll(c, U2_XT(p), U2_YT, [SHOW(T0.get(p, M.BLANK)).replace('␣', ''), SHOW(T1.get(p, M.BLANK)).replace('␣', '')], ex, al, 11.0)
    reading(c, U2_XT(h), U2_YT, U_H, at, dash=(4, 3) if back > 0.5 else None); tag(c, q0 if ex < 0.5 else q1, U2_XT(h), U2_YT + 27, at, 22.0, WH, 8.5)
    label(c, 'the reading travels', 64, U2_YT - 20, a, SILVER, 9.0, 'l')
    # the turning row: the reading stands, the row is carried past it
    for p in range(-6, 12):
        x = CX + U_P * (p - h); far = max(0.0, abs(x - CX) / U_P - 5.0); al = a * max(0.0, 1 - 0.3 * far)
        if al > 0: cell(c, x, U2_YB, al, U_H); roll(c, x, U2_YB, [SHOW(T0.get(p, M.BLANK)).replace('␣', ''), SHOW(T1.get(p, M.BLANK)).replace('␣', '')], ex, al, 11.0)
    reading(c, CX, U2_YB, U_H, a); seg(c, CX, U2_YB - U_H - 12, CX, U2_YB - U_H - 4, GOLD, 0.9 * a, 1.5); tag(c, q0 if ex < 0.5 else q1, CX, U2_YB + 27, a, 22.0, WH, 8.5)
    label(c, 'the row is carried past', 64, U2_YB - 20, a, SILVER, 9.0, 'l')
    text(c, 'turns', 560, U2_YB - 8, 8.5, SILVER, 0.75 * a, 'c', TFI); roll(c, 560, U2_YB + 6, [str(h0), str(h1)], tn, a, 11.0)
    for j, (s, pk) in enumerate((('look up', lk), ('exchange', ex), ('turn', tn))):
        on = win(pk, 0.02, 0.98, 0.3) if 0 < f < 1 else 0.0
        label(c, s, CX + 62 + 58 * j, U2_YB + 31, a * (0.4 + 0.6 * on), WH if on > 0.3 else SILVER, 8.5)
    # what each exchange brings out is set aside, in order; retraced, it goes back in
    n0, n1 = len(RUN_H[k][1]), len(RUN_H[k2][1]); H = RUN_H[max(k, k2)][1]
    label(c, 'set aside', CX - 118, U2_YS + 3.5, a * ss(U2_T0, U2_T0 + 1.0, tb), GOLD, 9.0, 'r')
    for j, (q_, s_) in enumerate(H):
        aj = 1.0 if j < min(n0, n1) else (ex if n1 > n0 else 1 - ex); x = CX - 96 + 26 * j; y = U2_YS - 14 * (1 - aj) * (1 if n1 > n0 else 1)
        rect(c, x - 11, y - 8, x + 11, y + 8, GOLD, 0.8 * a * aj, 1.0, r=2.5); text(c, q_[0] + SHOW(s_), x, y + 3.2, 8.5, GOLD, a * aj, 'c', TFM)

# ---- uni3: the square, the squares side by side, and any table
FLIP = {('f', '0'): ('1', 'R', 'f'), ('f', '1'): ('0', 'R', 'f')}
BB = {('A', M.BLANK): ('1', 'R', 'B'), ('A', '1'): ('1', 'L', 'B'), ('B', M.BLANK): ('1', 'L', 'A'), ('B', '1'): ('1', 'R', 'H')}
TABLES = [(M.INC, ('seek', 0, M.norm(INC_TAPE)), -1), (FLIP, ('f', 0, M.norm(INC_TAPE)), -1), (BB, ('A', 0, ()), -3)]      # table, C_0, first place shown
LAD = []
for _dl, _C0, _w0 in TABLES:
    Cs = [M.power(lambda C: M.F(_dl, C), n, _C0) for n in range(4)]; Ss = [M.power(lambda S: M.G(_dl, S), n, M.E(_C0)) for n in range(4)]
    assert all(S == M.E(C) for S, C in zip(Ss, Cs)) and all(M.D(S) == C for S, C in zip(Ss, Cs))        # G^n o E = E o F^n and D o G^n o E = F^n, for each table
    assert all(_w0 <= p < _w0 + 7 for C in Cs for p, _ in C[2]) and all(-3 <= p <= 3 for S in Ss for p, _ in S[1])      # everything written is in view
    LAD.append((Cs, Ss, _w0, len(_dl)))
U3_YT, U3_YB = 118.0, 222.0
U3_SQ, U3_LAD, U3_D, U3_ANY = 9.0, 11.0, 15.6, (18.0, 19.8, 21.6)
U3_X = lambda k, m: (220.0 + 200.0 * (k - 1)) * (1 - m) + (95.0 + 150.0 * k) * m          # column k: in the one square (k = 1, 2), and among the squares side by side

def _mini(c, x, y, a, tape, mark, st, w0=None, cs=5.6, n=7):
    """A whole configuration, small: seven cells, the reading, the state's first letter."""
    if a <= 0: return
    T = dict(tape); pit = 2 * cs + 1.2
    for j in range(n):
        p = (w0 + j) if w0 is not None else (j - n // 2); xx = x + pit * (j - (n - 1) / 2)
        cell(c, xx, y, 0.7 * a, cs, SILVER, 0.8); digit(c, T.get(p, M.BLANK), xx, y, a, 8.5)
        if p == mark: rect(c, xx - cs - 1.5, y - cs - 1.5, xx + cs + 1.5, y + cs + 1.5, GOLD, 0.95 * a, 1.2, r=2)
    text(c, str(st)[0], x, y + cs + 12, 8, WH, 0.75 * a, 'c', TFM)

def uni3(c, kind, u, tb, tq):
    if kind != 'uni3': tb = DUR[(22, 'uni3')]
    m = ss(U3_SQ, U3_LAD, tb); a0 = ss(0.3, 1.5, tb); aD = ss(U3_D, U3_D + 1.0, tb)
    ti = sum(1 for t0 in U3_ANY if tb >= t0 + 0.4) % 3; sw = max([win(tb, t0, t0 + 0.8, 0.4) for t0 in U3_ANY] + [0.0]); ac = 1 - sw      # the table is changed: the contents go and come, the arrows stay
    Cs, Ss, w0, nrows = LAD[ti]
    for k in range(4):
        ak = a0 * (1.0 if k in (1, 2) else m); x = U3_X(k, m)
        if ak <= 0: continue
        q, h, T = Cs[k]; _mini(c, x, U3_YT, ak * ac, T, h, q, w0); qs, row, kk = Ss[k]; _mini(c, x, U3_YB, ak * ac, row, 0, qs)
        sub = '₀₁₂₃'[k]; lab_t = ('Cₜ' if k == 1 else 'Cₜ₊₁') if m < 0.5 else 'C' + sub
        label(c, lab_t, x, U3_YT - 16, ak, WH, 9.5); label(c, 'E(' + lab_t + ')', x, U3_YB + 34, ak, WH, 9.5)
        arrow(c, x, U3_YT + 22, x, U3_YB - 14, GOLD, 0.85 * ak, 1.2, 5); label(c, 'E', x - 9, 0.5 * (U3_YT + U3_YB) + 6, ak * (1.0 if k in (0, 3) or m < 0.5 else 1 - m), GOLD, 10.0)
        if k < 3:
            x2 = U3_X(k + 1, m); al = a0 * (1.0 if k == 1 else m); g = 54.0
            arrow(c, x + g, U3_YT, x2 - g, U3_YT, SILVER, 0.85 * al, 1.2, 5); label(c, 'F', 0.5 * (x + x2), U3_YT - 6, al, WH, 10.0)
            arrow(c, x + g, U3_YB, x2 - g, U3_YB, SILVER, 0.85 * al, 1.2, 5); label(c, 'G', 0.5 * (x + x2), U3_YB - 6, al, WH, 10.0)
    # two roads, one arrival: step then translate (cyan), translate then step (gold)
    if tb < U3_SQ:
        p = ((tb - 2.0) % 3.4) / 3.4 if tb >= 2.0 else -1.0; xa, xb = U3_X(1, 0) , U3_X(2, 0)
        if p >= 0:
            dot(c, [(xa, U3_YT + 8), (xb, U3_YT + 8), (xb, U3_YB - 8)], min(1.0, p / 0.8), CYAN); dot(c, [(xa, U3_YT + 8), (xa, U3_YB - 8), (xb, U3_YB - 8)], min(1.0, p / 0.8), GOLD)
        cl = ss(5.4, 6.4, tb); rect(c, xa - 4, U3_YT + 4, xb + 4, U3_YB - 4, GOLD, 0.22 * cl * (1 - m), 1.0, r=6)
    elif tb >= U3_LAD + 0.4 and tb < U3_ANY[0] - 0.2:
        p = ((tb - U3_LAD - 0.4) % 3.6) / 3.6; xa, xb = U3_X(0, 1), U3_X(3, 1)
        dot(c, [(xa, U3_YT + 8), (xb, U3_YT + 8), (xb, U3_YB - 8)], min(1.0, p / 0.8), CYAN); dot(c, [(xa, U3_YT + 8), (xa, U3_YB - 8), (xb, U3_YB - 8)], min(1.0, p / 0.8), GOLD)
    if aD > 0:
        x = U3_X(3, 1) + 14; arrow(c, x, U3_YB - 14, x, U3_YT + 22, GOLD, 0.85 * aD, 1.2, 5); label(c, 'D', x + 9, 0.5 * (U3_YT + U3_YB) + 6, aD, GOLD, 10.0)
    # the table in use: its rows, as a small block. It changes; the squares do not
    at = ss(U3_ANY[0] - 1.4, U3_ANY[0] - 0.4, tb)
    if at > 0:
        label(c, 'the table', CX - 30, 84, at, SILVER, 9.0, 'r')
        for j in range(nrows): seg(c, CX - 20 + 11 * j, 81, CX - 20 + 11 * j + 7, 81, GOLD, 0.9 * at * ac, 2.0)
        label(c, 'any table', CX + 62 + 0 * nrows, 84, at * ss(U3_ANY[0] + 0.4, U3_ANY[0] + 1.2, tb), GOLD, 9.0, 'l')
    note3(c, [('G ∘ E  =  E ∘ F', CX - 190, ss(5.6, 6.6, tb)), ('Gⁿ ∘ E  =  E ∘ Fⁿ', CX, ss(U3_LAD + 1.6, U3_LAD + 2.6, tb)), ('D ∘ Gⁿ ∘ E  =  Fⁿ', CX + 190, ss(U3_D + 0.6, U3_D + 1.6, tb))], 292.0)

def gen(c, kind, u, tb, tq):
    if kind == 'uni1': uni1(c, kind, u, tb, tq)
    elif kind == 'uni2': uni2(c, kind, u, tb, tq)
    else: uni3(c, kind, u, tb, tq)


# ================================================================ 23: one computation, two arrangements
HIST = [M.RCA0[0], M.RCA0[1]]; _X = M.RCA0                             # HIST[k] is the row x(k - 1): x(-1), x(0), ..., x(6)
for _ in range(6): _X = M.rca_step(_X); HIST.append(_X[1])
assert [''.join(map(str, r)) for r in HIST[:4]] == ['00000', '00100', '01010', '10101']          # the brief's example
XS = [(HIST[k], HIST[k + 1]) for k in range(7)]                        # the complete states X_0 .. X_6
_Y = XS[6]; RET = [_Y]
for _ in range(6): _Y = M.rca_back(_Y); RET.append(_Y)
assert RET == XS[::-1] and all(M.exchange(M.rca_step(M.exchange(X))) == M.rca_back(X) for X in XS)      # retraced by the inverse map, which is the same step between two exchanges
RG, RR, RHS = (200.0, 182.0), (30.0, 54.0, 78.0), 8.0
ROLE_COL = (GOLD, CYAN, WH)                                            # before: what is retained; now: the active state; next: being made
ROLE = ('before', 'now', 'next')
mixc = lambda a, b, f: tuple(int(round(x + (y - x) * f)) for x, y in zip(a, b))

def rpos(i, r, g=RG, sc=1.0):
    th = math.radians(-90 + 72 * i); return g[0] + sc * r * math.cos(th), g[1] + sc * r * math.sin(th)

def bcell(c, x, y, hs, bit, col, a=1.0, fill=1.0, dig=0.0, w=1.1):
    """One binary cell: on is filled. As a symbol on a tape it shows its digit instead (dig)."""
    if a <= 0: return
    rect(c, x - hs, y - hs, x + hs, y + hs, INK, 0.8 * a, fill=True, r=2.5); rect(c, x - hs, y - hs, x + hs, y + hs, col, 0.85 * a, w, r=2.5)
    if bit and fill > 0: rect(c, x - hs + 2.6, y - hs + 2.6, x + hs - 2.6, y + hs - 2.6, col, 0.92 * a * fill * (1 - dig), fill=True, r=1.5)
    if dig > 0: digit(c, str(int(bit)), x, y, a * dig * fill, 1.1 * hs, WH)

def dep(i, to=2, g=RG, sc=1.0):
    """The three lines of the rule for cell i. to=2: its own state before (inner) and its two neighbours now (middle) meet at next (outer).
    to=0, the same figure turned inside out: its own state after (outer) and its two neighbours now meet at before (inner)."""
    own = rpos(i, RR[2 - to], g, sc); end = rpos(i, RR[to], g, sc); th = math.radians(-90 + 72 * i); tx, ty = -math.sin(th), math.cos(th)
    bow = [(own[0] + (end[0] - own[0]) * f + 19 * sc * math.sin(math.pi * f) * tx, own[1] + (end[1] - own[1]) * f + 19 * sc * math.sin(math.pi * f) * ty) for f in np.linspace(0, 1, 13)]
    return [bow, [rpos((i - 1) % 5, RR[1], g, sc), end], [rpos((i + 1) % 5, RR[1], g, sc), end]]

def ring(c, bits, r, col, a=1.0, g=RG, sc=1.0, per=None, guide=1.0):
    if a <= 0: return
    circ(c, g[0], g[1], r * sc, col, 0.16 * a * guide, 0.8)
    for i in range(5):
        x, y = rpos(i, r, g, sc); bcell(c, x, y, RHS * (0.55 + 0.45 * sc), bits[i] if bits else 0, col, a, 1.0 if per is None else per[i])

def stage(c, X, nxt=None, la=0.0, fa=0.0, sh=0.0, to=2, g=RG, sc=1.0, a=1.0, flow=None, only=None, lcol=SILVER, fade3=0.0, room=0.0, na=1.0):
    """The ring arrangement. X = (inner, middle). to=2 (forward): the lines (la) meet at the outer ring, where nxt fills (fa); then the layers move
    in by one (sh) and the oldest leaves. to=0 (the inverse): the layers first move out by one (sh), then the lines meet at the inner ring, where
    nxt fills, and the outermost leaves (fade3). flow in [0, 1] sends something along every line at once."""
    cells = range(5) if only is None else only
    if la > 0:
        for i in cells:
            for k, ln in enumerate(dep(i, to, g, sc)): path(c, ln, GOLD if k == 0 and to == 2 else lcol, 0.6 * a * la, 1.0)
            if flow is not None:
                for ln in dep(i, to, g, sc): dot(c, ln, flow, CYAN, a * la, 2.2)
    r = lambda k: RR[k]
    if to == 2:
        ring(c, X[0], r(0) - 12 * sh, ROLE_COL[0], a * (1 - sh), g, sc)
        ring(c, X[1], r(1) + (r(0) - r(1)) * sh, mixc(ROLE_COL[1], ROLE_COL[0], sh), a, g, sc)
        if nxt is not None: ring(c, nxt, r(2) + (r(1) - r(2)) * sh, mixc(ROLE_COL[2], ROLE_COL[1], sh), a * na, g, sc, per=[fa if (only is None or i in only or fa >= 1) else 0.0 for i in range(5)] if sh == 0 else None, guide=max(fa, sh))
        if room > 0 and (sh > 0 or nxt is None): ring(c, None, r(2), ROLE_COL[2], a * room * (sh if nxt is not None else 1.0), g, sc)      # room for the next, at rest
    else:
        ring(c, X[1], r(1) + (r(2) - r(1)) * sh, mixc(ROLE_COL[1], ROLE_COL[2], sh), a * (1 - fade3), g, sc)
        ring(c, X[0], r(0) + (r(1) - r(0)) * sh, mixc(ROLE_COL[0], ROLE_COL[1], sh), a, g, sc)
        if nxt is not None: ring(c, nxt, r(0), ROLE_COL[0], a * ss(0.0, 0.3, fa), g, sc, per=[fa] * 5)

REC_X, REC_Y, REC_DY = 572.0, 96.0, 15.0
def record(c, rows, br, a=1.0, glow=0.0):
    """The rows, kept in order. The first two are the beginning (gold). The bracket holds the two rows that are the complete state."""
    if a <= 0 or rows <= 0: return
    label(c, 'the rows, kept', REC_X, REC_Y - 16, a * min(1.0, rows))
    for k in range(8):
        ak = a * min(1.0, max(0.0, rows - k))
        if ak <= 0: continue
        for i in range(5): bcell(c, REC_X + 10.5 * (i - 2), REC_Y + REC_DY * k, 4.2, HIST[k][i], GOLD if k < 2 else SILVER, ak, w=0.9)
    y = REC_Y + REC_DY * br
    rect(c, REC_X - 31, y - 8, REC_X + 31, y + REC_DY + 8, GOLD, 0.9 * a * min(1.0, rows / 2.0), 1.1 + 0.8 * glow, r=4)
    if glow > 0: rect(c, REC_X - 31, y - 8, REC_X + 31, y + REC_DY + 8, GOLD, 0.14 * a * glow, fill=True, r=4)

def panel(c, rows, a=1.0, x=340.0, y=128.0):
    """The composition, spelled out for one cell: three contributions and what they make."""
    for k, (col, bit, s, ak) in enumerate(rows):
        yy = y + 26 * k + (10 if k == 3 else 0)
        if k == 3: seg(c, x - 12, yy - 16, x + 150, yy - 16, SILVER, 0.5 * a * ak, 0.9)
        elif k > 0: text(c, '⊕', x - 24, yy + 4, 11, WH, 0.8 * a * ak, 'c')
        bcell(c, x, yy, 7.5, bit, col, a * ak); label(c, s, x + 16, yy + 3.5, a * ak, WH if k == 3 else SILVER, 9.5, 'l')

def legend(c, a, names=ROLE, x=58.0, y=92.0):
    for k, s in enumerate(names):
        bcell(c, x, y + 15 * k, 4.4, 0, ROLE_COL[k], a, w=0.9); label(c, s, x + 11, y + 15 * k + 3, a, ROLE_COL[k] if k != 2 else SILVER, 8.5, 'l')

# ---- ca1: five marks, a ring, two layers, the rule at one cell, then at every cell
CA1 = dict(line=0.5, ring=3.0, before=6.5, sel=9.6, all=16.0, sh1=20.0, g2=22.3, sh2=24.3)
CA_SEL = 1                                                             # the cell followed: before 0, neighbours 0 and 1, so it comes on
assert HIST[0][CA_SEL] ^ HIST[1][0] ^ HIST[1][2] == HIST[2][CA_SEL] == 1

def ca1(c, tb):
    T = CA1; m = ss(T['ring'], T['ring'] + 2.4, tb); a0 = ss(T['line'], T['line'] + 1.2, tb); ab = ss(T['before'], T['before'] + 1.2, tb)
    sh1, sh2 = ss(T['sh1'], T['sh1'] + 1.5, tb), ss(T['sh2'], T['sh2'] + 1.4, tb)
    label(c, 'five marks', RG[0], RG[1] - 26, a0 * (1 - m)); legend(c, ab * (1 - 0.0), ROLE[:2] if tb < T['sel'] + 4.4 else ROLE)
    if m < 1:                                                          # the row of marks, closing into a ring
        circ(c, RG[0], RG[1], RR[1], CYAN, 0.16 * m * a0, 0.8)
        for i in range(5):
            x1, y1 = rpos(i, RR[1]); x0, y0 = RG[0] + 34.0 * (i - 2), RG[1]; bcell(c, x0 + (x1 - x0) * m, y0 + (y1 - y0) * m, RHS, HIST[1][i], CYAN, a0)
        record(c, 0.0, 0.0); return
    if sh1 < 1:                                                        # first generation: one cell, slowly; then the other four
        s = [ss(T['sel'] + 0.6 + 1.4 * k, T['sel'] + 1.6 + 1.4 * k, tb) for k in range(3)]; res = ss(T['sel'] + 4.6, T['sel'] + 5.4, tb)
        al = ss(T['all'], T['all'] + 1.2, tb); fl = ss(T['all'] + 1.4, T['all'] + 2.2, tb); off = 1 - ss(T['all'] + 2.6, T['all'] + 3.6, tb)
        for k, ln in enumerate(dep(CA_SEL)): path(c, ln, GOLD if k == 0 else SILVER, 0.75 * s[k] * off, 1.1)
        if al > 0:
            for i in range(5):
                if i != CA_SEL:
                    for k, ln in enumerate(dep(i)): path(c, ln, GOLD if k == 0 else SILVER, 0.6 * al * off, 1.0)
        ring(c, HIST[0], RR[0] - 12 * sh1, GOLD, ab * (1 - sh1)); ring(c, HIST[1], RR[1] + (RR[0] - RR[1]) * sh1, mixc(CYAN, GOLD, sh1))
        ring(c, HIST[2], RR[2] + (RR[1] - RR[2]) * sh1, mixc(WH, CYAN, sh1), max(res, sh1), per=[res if i == CA_SEL else fl for i in range(5)] if sh1 == 0 else None)
        hl = win(tb, T['sel'], T['all'] + 0.4, 0.5)                    # the three contributions, and what they make
        for (x, y), k in ((rpos(CA_SEL, RR[0]), 0), (rpos(0, RR[1]), 1), (rpos(2, RR[1]), 2)): rect(c, x - RHS - 3, y - RHS - 3, x + RHS + 3, y + RHS + 3, WH, 0.8 * hl * s[k], 1.1, r=3.5)
        panel(c, [(GOLD, HIST[0][CA_SEL], 'its own state, before', s[0]), (CYAN, HIST[1][0], 'one neighbour, now', s[1]), (CYAN, HIST[1][2], 'the other, now', s[2]), (WH, HIST[2][CA_SEL], 'an odd number on: on', res)], hl)
        record(c, 2 * ab + fl, sh1); return
    la = win(tb, T['g2'], T['g2'] + 1.9, 0.5); fl = ss(T['g2'] + 0.9, T['g2'] + 1.6, tb)
    stage(c, (HIST[1], HIST[2]), HIST[3], la, fl, sh2, flow=min(1.0, max(0.0, (tb - T['g2']) / 1.2)) if tb < T['g2'] + 1.2 else None, na=ss(T['g2'] - 0.7, T['g2'], tb))
    record(c, 3 + fl, 1 + sh2)

# ---- ca2: the classical arrangement. The brief's pseudocode runs a real table; the picture is its trace
TPX = lambda j: 46.0 + 27.0 * j + 12.0 * (j // 5); TPY, TPH = 118.0, 10.0
def _visits(g, i): return [5 * ((g + role) % 3) + j for role, j in ((0, i), (1, (i - 1) % 5), (1, (i + 1) % 5))] + [5 * ((g + 2) % 3) + i]

def _run(gens, X, t0, slow, fast, pause=2.0):
    """Run the machine for the automaton from the complete state X, and give every transition a time on the film's clock.
    slow: (seconds for a reading or writing, seconds for a walking step) for the first cell; fast: seconds for each later generation's rest."""
    dl, q0, halt = M.rca_machine(gens); tr = []; T = M.run_turing_machine(dl, q0, halt, M.tape_of(X[0], X[1], (0,) * 5), trace=tr)
    L = M.layers_of(T, 5, 3); Xn = M.power(M.rca_step, gens, X); assert L[(gens + 1) % 3] == Xn[1] and L[gens % 3] == Xn[0]
    st = [s for s, _, _ in tr[:-1]]; first = [s[1] == 0 and s[2] == 0 for s in st]; d = []
    for g in range(gens):
        idx = [k for k, s in enumerate(st) if s[1] == g]; rest = [k for k in idx if not (slow and first[k])]
        for k in idx: d.append(((slow[0] if st[k][0] == 'at' else slow[1]) if (slow and first[k]) else fast[g] / len(rest), g))
    ct = [t0]; ends = []
    for k, (dk, g) in enumerate(d):
        if k > 0 and g != d[k - 1][1]: ends.append(ct[-1]); ct[-1] += pause
        ct.append(ct[-1] + dk)
    ends.append(ct[-1])
    return tr, np.array(ct), ends                                      # ends[g]: when generation g is complete

CA2_TR, CA2_CT, CA2_END = _run(2, XS[2], 3.2, (0.9, 0.28), (6.3, 6.3))
CA4_TR, CA4_CT, CA4_END = _run(1, XS[5], 2.6, None, (7.0,))
RULE_W = ('before', 'one neighbour', 'the other', 'next')

RULE_X = (150.0, 236.0, 336.0, 66.0)
def _strip(c, a, lit=None, la=0.0):
    for n_, (w_, x) in enumerate(zip(RULE_W, RULE_X)):
        on = la if lit == n_ else 0.0; label(c, w_, x, 182, a * 0.45, SILVER, 9.5); label(c, w_, x, 182, a * on, WH, 9.5)
    for x, s_ in ((104.0, '←'), (190.0, '⊕'), (290.0, '⊕')): text(c, s_, x, 185.5, 10.5, SILVER, 0.6 * a, 'c')

def _tape15(c, tr, ct, ends, t, a=1.0, strip=True, stale0=0.0):
    """The tape of three segments at film second t, with the travelling reading, what it carries, and the roles of the segments."""
    k = int(min(len(ct) - 2, max(0, np.searchsorted(ct, t, side='right') - 1))); f = min(1.0, max(0.0, (t - ct[k]) / (ct[k + 1] - ct[k]))) if t >= ct[0] else 0.0
    if t >= ct[-1]: k, f = len(ct) - 2, 1.0
    s0, h0, T0 = tr[k]; s1, h1, T1 = tr[k + 1]; slow = ct[k + 1] - ct[k] > 0.2; halted = t >= ct[-1]; h1 = min(14, h1)      # when it stops, the reading stays on the last cell it wrote
    g = s0[1]; i = s0[2]; stn = s0[3]; acc = s0[4]; at = s0[0] == 'at'
    rot = sum(ss(e + 0.3, e + 1.7, t) for e in ends)                   # the roles move on by one segment after each generation
    g0 = int(math.floor(rot + 1e-9)); fr = rot - g0
    done_i = 5 if (halted or t >= ends[min(g, len(ends) - 1)]) else (i + (1 if (at and stn == 3 and f > 0.5) else 0))        # cells of 'next' written so far in this generation
    for L in range(3):
        r0, r1 = (L - g0) % 3, (L - g0 - 1) % 3; col = mixc(ROLE_COL[r0], ROLE_COL[r1], fr)
        for j in range(5):
            p = 5 * L + j; br = 1.0
            if r0 == 2: br = 1.0 if (j < done_i and g == g0) else (0.35 + 0.65 * fr if g0 > g or halted else 0.35)      # room for next: what stands there is not yet part of the state
            if r1 == 2 and fr > 0: br = 1.0 - 0.65 * fr
            if r0 == 2 and g0 == 0 and j >= done_i: br *= stale0 + (1 - stale0) * 1.0
            x = TPX(p); rect(c, x - TPH, TPY - TPH, x + TPH, TPY + TPH, col, 0.85 * a, 1.1, r=2.5)
            wr = ss(0.25, 0.6, f) if (p == h0 and T0[p] != T1[p]) else 0.0
            roll(c, x, TPY, [T0[p], T1[p]], wr, a * br, 11.0)
        for r_, al in ((r0, 1 - fr), (r1, fr)):
            if al > 0: label(c, ROLE[r_], 0.5 * (TPX(5 * L) + TPX(5 * L + 4)), TPY - 19, a * al, ROLE_COL[r_] if r_ != 2 else SILVER, 9.0)
    if strip: _strip(c, a, stn if (at and not halted and t >= ct[0]) else None, win(f, 0.0, 1.0, 0.12) if slow else 1.0)
    if t < ct[0] - 0.4: return
    ah = a * ss(ct[0] - 0.4, ct[0] - 0.05, t) * (1 - ss(ends[-1] + 0.2, ends[-1] + 1.2, t))
    mv = ss(0.68, 1.0, f) if (slow and at) else f; hx = TPX(h0) + (TPX(h1) - TPX(h0)) * mv
    if not slow and ah > 0:                                            # at speed the reading is a shuttle: the stretch it covers within one frame
        ks = range(max(0, int(np.searchsorted(ct, t - 1.0 / FPS, side='right') - 1)), k + 2); xs = [TPX(min(14, tr[q][1])) for q in ks if q < len(tr)]
        rect(c, min(xs) - TPH - 3, TPY - TPH - 3, max(xs) + TPH + 3, TPY + TPH + 3, GOLD, 0.16 * ah, fill=True, r=3.5)
    vis = _visits(g, i) if not halted else []
    for n_, p in enumerate(vis[:3]):                                   # the cells this round has read
        if n_ < stn or (n_ == stn and at and f > 0.15): seg(c, TPX(p) - 6, TPY + TPH + 4, TPX(p) + 6, TPY + TPH + 4, WH, 0.8 * ah, 1.3)
    if at and slow and stn < 3: circ(c, TPX(h0), TPY, TPH + 8, GOLD, 0.4 * ah * win(f, 0.02, 0.45, 0.3), 1.0)
    reading(c, hx, TPY, TPH, ah)
    car = list(acc) + ([int(T0[h0])] if (at and stn < 3 and f > 0.3) else [])
    if at and stn == 3: s_ = '⊕'.join(map(str, acc)) + '=' + T1[h0]
    else: s_ = '⊕'.join(map(str, car))
    seg(c, hx, TPY + TPH + 3, hx, TPY + 22, GOLD, 0.8 * ah, 1.1); tag(c, s_, hx, TPY + 31, ah, 30.0, WH, 8.5)

def ca2(c, tb):
    m = ss(0.3, 2.8, tb)
    if m < 1:                                                          # the three rings are laid out as three segments of one tape: every cell keeps its identity
        lay = (XS[2][0], XS[2][1], (0,) * 5)
        for L in range(3):
            label(c, ROLE[L], 0.5 * (TPX(5 * L) + TPX(5 * L + 4)), TPY - 19, ss(0.6, 1.0, m), ROLE_COL[L] if L != 2 else SILVER, 9.0)
            if L < 2: circ(c, RG[0], RG[1], RR[L], ROLE_COL[L], 0.16 * (1 - ss(0.0, 0.3, m)), 0.8)
            for j in range(5):
                x0, y0 = rpos(j, RR[L]); x1, y1 = TPX(5 * L + j), TPY; e = ss(0.0, 1.0, m)
                bcell(c, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e, RHS + (TPH - RHS) * e, lay[L][j], ROLE_COL[L], 1.0 if L < 2 else ss(0.0, 0.4, m), 1.0 if L < 2 else 0.35 * e, dig=ss(0.5, 1.0, m))
        legend(c, 1 - ss(0.0, 0.5, m)); _strip(c, ss(0.7, 1.0, m)); record(c, 4.0, 2.0); return
    _tape15(c, CA2_TR, CA2_CT, CA2_END, tb)
    n1, n2 = ss(CA2_END[0], CA2_END[0] + 0.8, tb), ss(CA2_END[1], CA2_END[1] + 0.8, tb)
    record(c, 4 + n1 + n2, 2 + ss(CA2_END[0] + 0.3, CA2_END[0] + 1.7, tb) + ss(CA2_END[1] + 0.3, CA2_END[1] + 1.7, tb))

# ---- ca3: the spatial arrangement. The tape's cells go back to the ring, and the rule is drawn in at every cell
CA3 = dict(roll=0.3, wire=3.4, gen=8.0, sh=12.6)
_T2 = CA2_TR[-1][2]; assert M.layers_of(_T2, 5, 3)[2] == XS[4][0] and M.layers_of(_T2, 5, 3)[0] == XS[4][1]      # after two generations the tape holds X_4: before in the third segment, now in the first

def ca3(c, tb):
    T = CA3; m = ss(T['roll'], T['roll'] + 2.5, tb)
    if m < 1:
        e = ss(0.0, 1.0, m)
        for L in range(3):
            role = (L - 2) % 3; lay = M.layers_of(_T2, 5, 3)[L]
            label(c, ROLE[role], 0.5 * (TPX(5 * L) + TPX(5 * L + 4)), TPY - 19, 1 - ss(0.0, 0.4, m), ROLE_COL[role] if role != 2 else SILVER, 9.0)
            circ(c, RG[0], RG[1], RR[role], ROLE_COL[role], 0.16 * ss(0.7, 1.0, m), 0.8)
            for j in range(5):
                x0, y0 = TPX(5 * L + j), TPY; x1, y1 = rpos(j, RR[role]); bcell(c, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e, TPH + (RHS - TPH) * e, lay[j], ROLE_COL[role], 1.0, 1.0 if role < 2 else 0.35 * (1 - e), dig=1 - ss(0.0, 0.5, m))
        legend(c, ss(0.5, 1.0, m)); _strip(c, 1 - ss(0.0, 0.3, m)); record(c, 6.0, 4.0); return
    la = ss(T['wire'], T['wire'] + 2.0, tb); fl = ss(T['gen'] + 1.4, T['gen'] + 2.2, tb); sh = ss(T['sh'], T['sh'] + 1.5, tb)
    fw = (tb - T['gen']) / 1.5
    stage(c, XS[4], HIST[6], la * (1 - 0.5 * sh) if sh < 1 else 0.5, fl, sh, flow=fw if 0 <= fw <= 1 else None, lcol=WH, room=1.0)
    legend(c, 1.0); label(c, 'the rule, at every cell', RG[0] + 170, RG[1] - 6, la, WH, 9.5); label(c, 'one generation: five results together', RG[0] + 170, RG[1] + 12, ss(T['gen'] + 1.6, T['gen'] + 2.6, tb), SILVER, 9.0)
    record(c, 6 + fl, 4 + sh)

# ---- ca4: the two together
RG4, SC4 = (250.0, 222.0), 0.62
CA4 = dict(fill=CA4_END[0], sh=CA4_END[0] + 0.3)
assert M.layers_of(CA4_TR[-1][2], 5, 3)[2] == HIST[7]

def ca4(c, tb, top=1.0, rings=True):
    mv = ss(0.2, 1.8, tb); g = (RG[0] + (RG4[0] - RG[0]) * mv, RG[1] + (RG4[1] - RG[1]) * mv); sc = 1 + (SC4 - 1) * mv; at = ss(0.6, 2.0, tb)
    fl = ss(CA4['fill'], CA4['fill'] + 0.6, tb); sh = ss(CA4['sh'], CA4['sh'] + 1.4, tb); fr = sh
    for L in range(3):                                                 # gold ties: the same cells, held two ways (the layer being made is tied once it is whole)
        for j in range(5):
            x1, y1 = rpos(j, RR[L] + (RR[max(0, L - 1)] - RR[L]) * sh, g, sc)
            seg(c, TPX(5 * L + j), TPY + TPH + 2, x1, y1, GOLD, 0.34 * at * top * ((1 - sh) if L == 0 else (1.0 if L == 1 else fl)), 0.8)
    layer(c, at * top, lambda: _tape15(c, CA4_TR, CA4_CT, CA4_END, tb, 1.0, strip=False))
    note3(c, [('Xₜ = (xᵗ⁻¹, xᵗ)    ↦    Xₜ₊₁ = (xᵗ, xᵗ⁺¹)', CX, top * ss(CA4['fill'] + 1.2, CA4['fill'] + 2.2, tb))], 300.0, 12.0)
    if not rings: return
    run = win(tb, CA4_CT[0], CA4['fill'] + 0.4, 0.5)
    stage(c, XS[5], HIST[7], 0.5 + 0.5 * run if sh < 1 else 0.5, fl, sh, g=g, sc=sc, lcol=WH, room=1.0)
    legend(c, 1.0, y=92.0 + (196.0 - 92.0) * mv); record(c, 7 + fl, 5 + sh, glow=win(tb, CA4['fill'], CA4['fill'] + 2.4, 0.6))
    for s_, dy, col, sz in (('the rule, at every cell', -6, WH, 9.5), ('one generation: five results together', 12, SILVER, 9.0)): label(c, s_, RG[0] + 170, RG[1] + dy, 1 - ss(0.0, 0.8, tb), col, sz)

# ---- ca5: the inverse, acting on the complete state
CA5_T = [3.0] + [7.6 + 1.5 * j for j in range(5)]; CA5_D = [4.4] + [1.5] * 5; CA5_END = CA5_T[-1] + CA5_D[-1]

def ca5(c, tb):
    mv = 1 - ss(0.2, 1.8, tb); g = (RG[0] + (RG4[0] - RG[0]) * mv, RG[1] + (RG4[1] - RG[1]) * mv); sc = 1 + (SC4 - 1) * mv
    if tb < 1.4: ca4(c, DUR[(23, 'ca4')], 1 - ss(0.0, 1.2, tb), False)      # the tape and its ties withdraw
    j = max(0, sum(1 for t0 in CA5_T if tb >= t0) - 1); x = min(1.0, max(0.0, (tb - CA5_T[j]) / CA5_D[j])); first = j == 0
    sh, la, fl, f3 = (ss(0.0, 0.27, x), win(x, 0.27, 0.86, 0.12), ss(0.6, 0.78, x), ss(0.8, 0.98, x)) if first else (ss(0.0, 0.34, x), win(x, 0.25, 0.8, 0.15), ss(0.5, 0.75, x), ss(0.7, 0.95, x))
    X = RET[j]; new = RET[j + 1][0]; assert new == M.rca_back(X)[0]
    if tb < CA5_T[0]: stage(c, X, None, 0.5 * (1 - ss(1.0, 2.6, tb)), g=g, sc=sc, lcol=WH, room=1 - ss(1.0, 2.6, tb))
    elif tb >= CA5_END: stage(c, RET[6], None)
    else: stage(c, X, new, la, fl, sh, to=0, g=g, sc=sc, fade3=f3, lcol=WH)
    names = ROLE if tb < CA5_T[0] + 0.6 else ('before', 'now', 'after')
    legend(c, 1.0, names, y=196.0 + (92.0 - 196.0) * (1 - mv))
    if first and tb >= CA5_T[0]:
        s = [ss(0.30, 0.38, x), ss(0.38, 0.46, x), ss(0.46, 0.54, x)]; hl = win(x, 0.27, 1.0, 0.1) * (1 - ss(CA5_T[1] - 0.6, CA5_T[1], tb))
        panel(c, [(WH, X[1][CA_SEL], 'its own state, after', s[0]), (CYAN, X[0][0], 'one neighbour, now', s[1]), (CYAN, X[0][2], 'the other, now', s[2]), (GOLD, new[CA_SEL], 'its state before', fl)], hl)
    br = 6 - sum(ss(t0 + 0.6 * d, t0 + 0.95 * d, tb) for t0, d in zip(CA5_T, CA5_D)); end = ss(CA5_END, CA5_END + 1.0, tb)
    record(c, 8.0, br, glow=end)
    label(c, 'the first two rows, again', RG[0], RG[1] + 100, end, GOLD, 9.5)
    if end > 0: path(c, [(REC_X - 31, REC_Y + 7), (RG[0] + 150, REC_Y + 7), (RG[0] + 70, RG[1] - 40)], GOLD, 0.4 * end, 0.9, (3, 3))

def rca(c, kind, u, tb, tq):
    if kind == 'ca1': ca1(c, tb)
    elif kind == 'ca2': ca2(c, tb)
    elif kind == 'ca3': ca3(c, tb)
    elif kind == 'ca4': ca4(c, tb)
    else: ca5(c, tb if kind == 'ca5' else DUR[(23, 'ca5')])

# ================================================================ 24: what one small rule makes
# The rule is 158R: a table of eight digits (Rule 30's, with the case 111 changed), and each cell's own state before added in.
# The complete state is two rows; the step loses nothing, and from one cell it makes a figure with no evident order.
R_N = 240; R_W = 2 * R_N + 5; R_C = R_W // 2                          # generations kept; a ring wide enough that they never reach its join
RULE = M.R158_TABLE                                                    # 111, 110, ..., 000 and the digit of each
_TAB = np.array([M.R158(l, c_, r) for l in (0, 1) for c_ in (0, 1) for r in (0, 1)], np.uint8)
def _np158(x): return _TAB[4 * np.roll(x, 1).astype(int) + 2 * x.astype(int) + np.roll(x, -1).astype(int)]
FIELD = np.zeros((R_N + 1, R_W), np.uint8); FIELD[0, R_C] = 1          # from (empty row, one cell)
for _r in range(R_N): FIELD[_r + 1] = _np158(FIELD[_r]) ^ (FIELD[_r - 1] if _r > 0 else 0)
_X = ((0,) * R_W, M.seed(R_W))
for _r in range(1, 41):
    _X = M.rule158r_step(_X); assert tuple(FIELD[_r]) == _X[1]         # the fast rows are the checked rows
assert not FIELD[:, 0].any() and not FIELD[:, -1].any()                # the join is never reached
BACK_R = np.zeros((R_N + 2, R_W), np.uint8); BACK_R[R_N + 1], BACK_R[R_N] = FIELD[R_N], FIELD[R_N - 1]                 # the inverse map, applied to the last complete state:
for _r in range(R_N - 1, -1, -1): BACK_R[_r] = BACK_R[_r + 2] ^ _np158(BACK_R[_r + 1])                                 # BACK_R[r + 1] is the row x(r) it recovers; BACK_R[0] is x(-1)
assert (BACK_R[1:] == FIELD).all() and not BACK_R[0].any() and BACK_R[1].sum() == 1 and BACK_R[1, R_C] == 1            # every row recovered, down to the empty row and the one cell
SILW = (0xDD, 0xE6, 0xE8)

def tiles(c, cx, y, pitch, hs, a=1.0, outs=8.0, lit=None, la=1.0, parts=8.0):
    """The rule as a table: eight neighbourhoods, 111 down to 000, each with its digit beneath."""
    if a <= 0: return
    for k, (nb, o) in enumerate(RULE):
        ak = a * min(1.0, max(0.0, parts - k)); x = cx + pitch * (k - 3.5)
        if ak <= 0: continue
        for m_ in range(3): bcell(c, x + (m_ - 1) * (2 * hs + 1.5), y, hs, nb[m_], SILVER, ak, w=0.9)
        bcell(c, x, y + 2 * hs + 5, hs, o, CYAN, ak * min(1.0, max(0.0, outs - k)), w=0.9)
        if lit == k and la > 0: rect(c, x - 3 * hs - 5, y - hs - 4, x + 3 * hs + 5, y + 3 * hs + 9, WH, 0.9 * a * la, 1.1, r=3.5)

def draw_field(c, F, ax, ay, s, rgb, al, cell_a=None, grid=0.0, jmax=None, rmax=None):
    """The rows of an automaton, kept. Cell (r, j) lies at x = ax + (j - R_C) s (its centre), y = ay + r s (its top). rgb, al: colour and strength
    of each row. Small cells are drawn as one image, large ones one by one, with the lattice of empty cells shown faintly (grid)."""
    R = F.shape[0] if rmax is None else min(F.shape[0], rmax + 1); v = ss(4.0, 5.5, s)
    r0, r1 = max(0, int(math.floor(-ay / s)) - 1), min(R - 1, int(math.ceil((H - ay) / s)) + 1)
    if r1 < r0: return
    if v < 1:
        img = np.zeros((R, R_W, 4), np.uint8); on = F[:R] > 0
        img[..., :3] = np.clip(rgb[:R, None, :], 0, 255); img[..., 3] = np.clip(al[:R, None] * 255 * (1 - v), 0, 255) * on
        if jmax is not None: img[:, :R_C - jmax, 3] = 0; img[:, R_C + jmax + 1:, 3] = 0
        j0 = max(0, int(math.floor(R_C + 0.5 + (0 - ax) / s)) - 2); j1 = min(R_W, int(math.ceil(R_C + 0.5 + (W - ax) / s)) + 2)          # only what is in view
        if j1 > j0:
            sub = np.ascontiguousarray(np.repeat(np.repeat(img[r0:r1 + 1, j0:j1], 3, 0), 3, 1))                                         # each cell three by three, so that a slow change of scale does not shimmer
            im = skia.Image.fromarray(sub, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType).withDefaultMipmaps()
            c.drawImageRect(im, skia.Rect.MakeWH(sub.shape[1], sub.shape[0]), skia.Rect.MakeXYWH(ax + (j0 - R_C - 0.5) * s, ay + r0 * s, (j1 - j0) * s, (r1 + 1 - r0) * s), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
    if v > 0:
        g = 0.42 * max(0.6, s / 20.0) if s > 9 else 0.5; rr = min(2.5, 0.14 * s)
        j0, j1 = int(math.floor((0 - ax) / s)) - 1, int(math.ceil((W - ax) / s)) + 1
        for r in range(r0, r1 + 1):
            if al[r] <= 0 and grid <= 0: continue
            col = tuple(int(x) for x in rgb[r]); y = ay + r * s; lim = (jmax if jmax is not None else R_C - 1) if grid > 0 else min(jmax if jmax is not None else R_C - 1, r + 1)
            for j in range(max(j0, -lim), min(j1, lim) + 1):
                a_ = v * (al[r] if cell_a is None else cell_a(r, j))
                if a_ <= 0: continue
                x = ax + j * s
                if F[r, R_C + j]: rect(c, x - s / 2 + g * 2.4, y + g * 2.4, x + s / 2 - g * 2.4, y + s - g * 2.4, col, 0.95 * a_, fill=True, r=rr)
                if grid > 0: rect(c, x - s / 2 + g, y + g, x + s / 2 - g, y + s - g, SILVER, 0.34 * grid * a_, 0.8, r=rr + 0.5)

def row_look(front, n=R_N + 1, live=8.0, base=0.86):
    """Colour and strength of each row when `front` rows have been made: the newest are the changing state (cyan), the rest settle to silver."""
    r = np.arange(n, dtype=float); age = np.clip((front - r) / live, 0.0, 1.0)
    rgb = np.array(CYAN, float)[None, :] * (1 - age[:, None]) + np.array(SILW, float)[None, :] * age[:, None]
    return rgb, base * np.clip(front - r + 1.0, 0.0, 1.0)

def _row_before(c, ax, ay, s, a):
    """The row before the first: empty, and part of the complete state all the same (gold: what is kept)."""
    if a <= 0: return
    g = 0.42 * max(0.6, s / 20.0) if s > 9 else 0.5; y = ay - s
    for j in range(-15, 16):
        e = 1.0 - ss(11.0, 15.5, abs(j)); x = ax + j * s
        if e > 0: rect(c, x - s / 2 + g, y + g, x + s / 2 - g, y + s - g, GOLD, 0.42 * a * e, 0.8, r=min(2.5, 0.14 * s) + 0.5)

# ---- r1: the rule, from the cube's eight corners; and the state before, added in
def cube_pt(l, c_, r, cx=150.0, cy=142.0): return cx + 36.0 * (2 * r - 1) + 15.0 * (2 * l - 1), cy - 34.0 * (2 * c_ - 1) - 11.0 * (2 * l - 1)
R1 = dict(nb=0.4, cube=2.2, fly=4.6, outs=8.4, name=14.4); R1_CASE = 0.75
R1_TY, R1_TP, R1_THS = 240.0, 64.0, 6.0
NB_AT = (404.0, 126.0)

def _nbhd(c, a, bits=None, out=None, oa=0.0, ba=1.0, more=0.0):
    """The shape of the rule: a cell with its two neighbours gives a digit; the cell's own state before is added to it."""
    x, y = NB_AT
    for m_, s in enumerate(('left', 'centre', 'right')):
        bcell(c, x + 30.0 * (m_ - 1), y, 12.0, bits[m_] if bits else 0, SILVER, a, ba); label(c, s, x + 30.0 * (m_ - 1), y - 19, a, SILVER, 8.5)
    for m_ in range(3): seg(c, x + 30.0 * (m_ - 1), y + 13, x + (m_ - 1) * 4.0, y + 29, SILVER, 0.5 * a, 0.9)
    bcell(c, x, y + 42, 12.0, out or 0, CYAN, a, oa); label(c, 'next', x + 20, y + 46, a * (1 - more), CYAN, 8.5, 'l')
    if more > 0:
        label(c, 'the table', x, y + 67, a * more, SILVER, 8.5)
        text(c, '⊕', x + 28, y + 46.5, 12.5, WH, a * more, 'c')
        bcell(c, x + 56, y + 42, 12.0, 0, GOLD, a * more); label(c, 'before', x + 56, y + 67, a * more, GOLD, 8.5)
        text(c, '=', x + 84, y + 46.5, 12.5, WH, a * more, 'c')
        bcell(c, x + 112, y + 42, 12.0, 0, CYAN, a * more); label(c, 'next', x + 112, y + 67, a * more, CYAN, 8.5)

def r1(c, tb, table=True):
    T = R1; a = {k_: ss(t0, t0 + 1.4, tb) for k_, t0 in T.items()}
    k_out = (tb - T['outs']) / R1_CASE; ko = min(7, max(0, int(math.floor(k_out)))); cyc = 0 <= k_out < 8
    _nbhd(c, a['nb'], RULE[ko][0] if cyc else None, RULE[ko][1] if cyc else None, ss(0.3, 0.66, k_out - ko) * (1 - ss(0.66, 1.0, k_out - ko)) if cyc else 0.0, win(k_out - ko, 0.0, 1.0, 0.36) if cyc else 0.0, a['name'])
    fly = [ss(T['fly'] + 0.32 * k, T['fly'] + 0.32 * k + 1.3, tb) for k in range(8)]; outs = min(8.0, max(0.0, k_out + 0.45))
    ac = a['cube']
    if ac > 0:                                                         # three marks: eight joint states, the corners of the cube
        P = {b: cube_pt(*b) for b, _ in RULE}
        for b in P:
            for m_ in range(3):
                if b[m_] == 0: b2 = b[:m_] + (1,) + b[m_ + 1:]; seg(c, P[b][0], P[b][1], P[b2][0], P[b2][1], CYAN, 0.5 * ac, 1.0)
        for k, (b, o) in enumerate(RULE):
            x, y = P[b]; on = min(1.0, max(0.0, outs - k)) if o else 0.0
            circ(c, x, y, 3.0, mixc(CYAN, GOLD, on), ac, fill=True)
            if on > 0: circ(c, x, y, 6.5, GOLD, 0.8 * ac * on, 1.1)
            text(c, '%d%d%d' % b, x + (9 if b[2] else -9), y + (-7 if b[1] else 13), 8, SILVER, 0.8 * ac, 'l' if b[2] else 'r', TFM)
            if 0 < fly[k] < 1: dot(c, [(x, y), (CX + R1_TP * (k - 3.5), R1_TY)], fly[k], CYAN, 1.0, 2.6)
        label(c, 'three marks: eight joint states', 150, 212, ac * (1 - ss(T['fly'] + 2.5, T['fly'] + 3.5, tb)))
    if table: tiles(c, CX, R1_TY, R1_TP, R1_THS, 1.0, outs, ko if cyc else None, win(k_out - ko, 0.0, 1.0, 0.36) if cyc else 0.0, parts=sum(ss(0.75, 1.0, f) for f in fly))
    note3(c, [('next  =  table(left, centre, right) ⊕ before', CX, ss(T['name'] + 0.4, T['name'] + 1.6, tb))], 302.0, 12.0)

# ---- r2: one cell on, an empty row before it; the first generations, with the rule seen at work
R2_S, R2_AY = 20.0, 126.0
R2_TY, R2_TP, R2_THS = 84.0, 40.0, 3.8
G1_T0, G1_D, G1_J = 2.8, 1.3, (-2, -1, 0, 1, 2)
G2_T0, G2_D, G2_J = 9.9, 0.5, (-3, -2, -1, 0, 1, 2, 3)
G3_T = {k: 13.8 + 1.25 * (k - 3) for k in range(3, 8)}; G3_D = 1.1

def _window(c, r, x, s, ay, a, ax=CX):
    """The rule at work on the cell (r, x): three cells of the row above it, and the cell above those, its own state before (gold).
    Taken back, it is the same figure: the top cell is then the one found."""
    if a <= 0: return
    y = ay + (r - 1) * s; rect(c, ax + (x - 1.5) * s - 1.5, y - 1.5, ax + (x + 1.5) * s + 1.5, y + s + 1.5, WH, 0.95 * a, 1.3, r=3.5)
    rect(c, ax + (x - 0.5) * s - 1.5, y + s + 1.5, ax + (x + 0.5) * s + 1.5, y + 2 * s + 1.5, WH, 0.6 * a, 1.0, r=3.5)
    rect(c, ax + (x - 0.5) * s - 1.5, y - s - 1.5, ax + (x + 0.5) * s + 1.5, y - 1.5, GOLD, 0.85 * a, 1.1, r=3.5)

def _r2_cell(tb):
    def f(r, j):
        if abs(j) > 15: return 0.0
        edge = 1.0 - ss(11.0, 15.5, abs(j))
        if r == 0: return edge * ss(0.6, 1.8, tb)
        if r == 1: return edge * (ss(G1_T0 + G1_D * (j + 2) + 0.55, G1_T0 + G1_D * (j + 2) + 0.95, tb) if abs(j) <= 2 else ss(G1_T0 + 5 * G1_D, G1_T0 + 5 * G1_D + 0.5, tb))
        if r == 2: return edge * (ss(G2_T0 + G2_D * (j + 3) + 0.15, G2_T0 + G2_D * (j + 3) + 0.45, tb) if abs(j) <= 3 else ss(G2_T0 + 7 * G2_D, G2_T0 + 7 * G2_D + 0.4, tb))
        if r in G3_T: return edge * ss(0.0, 0.3, (tb - G3_T[r]) / G3_D - 0.7 * (j + 15) / 30.0)
        return 0.0
    return f

def _r2_front(tb): return 0.0 + ss(G1_T0, G1_T0 + 5 * G1_D, tb) + ss(G2_T0, G2_T0 + 7 * G2_D, tb) + sum(ss(t0, t0 + G3_D, tb) for t0 in G3_T.values())

def r2(c, tb):
    m = ss(0.2, 2.0, tb)                                              # the table goes to the top and stays: the rule is fixed
    win_ = None
    for T0, D, J, r in ((G1_T0, G1_D, G1_J, 1), (G2_T0, G2_D, G2_J, 2)):
        if T0 <= tb < T0 + D * len(J):
            k = int((tb - T0) / D); f = (tb - T0) / D - k; x = J[k] + (ss(1.0 - max(0.28, 0.32 / D), 1.0, f) if k + 1 < len(J) else 0.0)
            nb = tuple(int(FIELD[r - 1, R_C + J[k] + d]) for d in (-1, 0, 1)); win_ = (r, x, [b for b, _ in RULE].index(nb), win(f, 0.0, 1.0, 0.25))
    tiles(c, CX, R1_TY + (R2_TY - R1_TY) * m, R1_TP + (R2_TP - R1_TP) * m, R1_THS + (R2_THS - R1_THS) * m, 1.0, 8.0, win_[2] if win_ else None, win_[3] if win_ else 0.0)
    if tb < 1.3: layer(c, 1 - ss(0.0, 1.2, tb), lambda: r1(c, DUR[(24, 'r1')], False))      # the cube and the shape of the rule withdraw; the table stays
    _row_before(c, CX, R2_AY, R2_S, ss(0.6, 1.8, tb))
    rgb, al = row_look(_r2_front(tb)); draw_field(c, FIELD, CX, R2_AY, R2_S, rgb, np.ones(R_N + 1), _r2_cell(tb), grid=1.0, rmax=7)
    if win_:
        t0_, t1_ = (G1_T0, G1_T0 + G1_D * len(G1_J)) if win_[0] == 1 else (G2_T0, G2_T0 + G2_D * len(G2_J)); _window(c, win_[0], win_[1], R2_S, R2_AY, win(tb, t0_, t1_, 0.3))

# ---- r3: the same two arrangements, writing the same rows
R3_N = 21; R3_H = R3_N // 2
def _rows(r): return tuple(int(b) for b in FIELD[r, R_C - R3_H:R_C + R3_H + 1])
_dl, _q0, _halt = M.rule158r_machine(3, R3_N); R3_TR = []; _T = M.run_turing_machine(_dl, _q0, _halt, M.tape_of(_rows(6), _rows(7), (0,) * R3_N), trace=R3_TR)
assert M.layers_of(_T, R3_N, 3)[1] == _rows(10) and M.layers_of(_T, R3_N, 3)[0] == _rows(9)        # three generations on: rows 9 and 10, the complete state
for _g in range(3):                                                    # and after each generation the tape holds that row of the field
    _k = next(k for k, (s_, _, _) in enumerate(R3_TR) if s_ == 'halt' or s_[1] == _g + 1)
    assert M.layers_of(R3_TR[_k][2], R3_N, 3)[(_g + 2) % 3] == _rows(8 + _g)
R3_T0, R3_GD, R3_PAUSE = 3.0, 3.5, 0.6
_st = [s_ for s_, _, _ in R3_TR[:-1]]; _d = []
for _g in range(3):
    _n = sum(1 for s_ in _st if s_[1] == _g); _d += [R3_GD / _n] * _n
R3_CT = [R3_T0]; R3_END = []
for _k, _dk in enumerate(_d):
    if _k > 0 and _st[_k][1] != _st[_k - 1][1]: R3_END.append(R3_CT[-1]); R3_CT[-1] += R3_PAUSE
    R3_CT.append(R3_CT[-1] + _dk)
R3_END.append(R3_CT[-1]); R3_CT = np.array(R3_CT)
R3_S, R3_AY, R3_XL, R3_XR = 6.6, 132.0, 160.0, 480.0
R3_TX = lambda p: 14.0 + 4.7 * p + 6.0 * (p // R3_N); R3_TY = 224.0
R3_MERGE = (15.6, 19.2)
R3_ROLE = ((GOLD, 'before', GOLD), (CYAN, 'now', CYAN), (WH, 'next', SILVER))

def r3(c, tb):
    m = ss(0.2, 2.6, tb); mg = ss(*R3_MERGE, tb); s = math.exp(math.log(R2_S) + (math.log(R3_S) - math.log(R2_S)) * m); ay = R2_AY + (R3_AY - R2_AY) * m
    xl, xr = CX + (R3_XL - CX) * m * (1 - mg), CX + (R3_XR - CX) * m * (1 - mg); cmp_ = ss(1.6, 2.8, tb) * (1 - ss(R3_MERGE[0] - 0.8, R3_MERGE[0] + 0.6, tb))
    tiles(c, CX, R2_TY, R2_TP, R2_THS, 1.0 - 0.4 * m)
    done = [ss(e, e + 0.5, tb) for e in R3_END]; front = 7 + sum(done); rgb, al = row_look(front)
    al = np.ones(R_N + 1) * 0.9; al[8:] = 0.0
    for g in range(3): al[8 + g] = 0.9 * done[g]
    grid = 1 - ss(0.0, 1.0, m)
    _row_before(c, xl, ay, s, grid)
    for x in ((xl, xr) if m > 0 and mg < 1 else (xl,)): draw_field(c, FIELD, x, ay, s, rgb, al, grid=grid, jmax=15 if m < 1 else R3_H, rmax=10)
    if cmp_ <= 0: return
    # the classical arrangement: a tape of three segments (before, now, next) and a reading that travels (the brief's pseudocode, running a real table)
    k = int(min(len(R3_CT) - 2, max(0, np.searchsorted(R3_CT, tb, side='right') - 1))); halted = tb >= R3_CT[-1]
    if halted: k = len(R3_CT) - 2
    st, h, T = R3_TR[k + 1] if halted else R3_TR[k]; g = 3 if halted else st[1]
    rot = sum(ss(e + 0.05, e + R3_PAUSE - 0.05, tb) for e in R3_END); g0 = int(math.floor(rot + 1e-9)); fr = rot - g0
    for L in range(3):
        r_a, r_b = (L - g0) % 3, (L - g0 - 1) % 3; col = mixc(R3_ROLE[r_a][0], R3_ROLE[r_b][0], fr)
        for j in range(R3_N):
            p = R3_N * L + j; x = R3_TX(p); on = T[p] == '1'
            rect(c, x - 1.9, R3_TY - 2.6, x + 1.9, R3_TY + 2.6, col, 0.7 * cmp_, 0.6, r=0.8)
            if on: rect(c, x - 1.2, R3_TY - 1.9, x + 1.2, R3_TY + 1.9, col, 0.95 * cmp_ * (0.4 if (r_a == 2 and g == g0 and not halted and j > (st[2] if st != 'halt' else 99)) else 1.0), fill=True, r=0.5)
        for r_, a_ in ((r_a, 1 - fr), (r_b, fr)):
            if a_ > 0: label(c, R3_ROLE[r_][1], R3_TX(R3_N * L + R3_H), R3_TY - 10, cmp_ * a_, R3_ROLE[r_][2], 8.0)
    ah = cmp_ * ss(R3_T0 - 0.8, R3_T0, tb) * (1 - ss(R3_END[-1], R3_END[-1] + 0.8, tb))
    if ah > 0:
        ks = range(max(0, int(np.searchsorted(R3_CT, tb - 1.0 / FPS, side='right') - 1)), min(len(R3_TR), k + 2)); xs = [R3_TX(min(3 * R3_N - 1, R3_TR[q][1])) for q in ks]
        rect(c, min(xs) - 3.6, R3_TY - 4.6, max(xs) + 3.6, R3_TY + 4.6, GOLD, 0.2 * ah, fill=True, r=2); hx = R3_TX(min(3 * R3_N - 1, h)); rect(c, hx - 3.6, R3_TY - 4.6, hx + 3.6, R3_TY + 4.6, GOLD, 0.95 * ah, 1.2, r=2)
    label(c, 'a reading travels a tape', R3_XL, 246, cmp_, SILVER, 9.0)
    # the spatial arrangement: the rule at every cell of the row being made, and the row before it held as well
    label(c, 'a lattice holds the rule at every cell', R3_XR, 246, cmp_, SILVER, 9.0)
    if not halted and tb >= R3_T0:
        r = 8 + g; la = cmp_ * win(tb, R3_CT[0] if g == 0 else R3_END[g - 1] + R3_PAUSE, R3_END[g] + 0.3, 0.4)
        y = R3_AY + r * R3_S; rect(c, xr - (R3_H + 0.5) * R3_S, y - 2 * R3_S, xr + (R3_H + 0.5) * R3_S, y - R3_S, GOLD, 0.24 * la, fill=True)
        for j in range(-R3_H, R3_H + 1):
            x = xr + j * R3_S
            for d in (-1, 0, 1):
                if abs(j + d) <= R3_H: seg(c, x + d * R3_S, y - 0.5, x, y + 2.2, WH, 0.42 * la, 0.7)
            rect(c, x - 2.4, y + 0.9, x + 2.4, y + R3_S - 0.9, SILVER, 0.3 * la, 0.7, r=1.0)
    for g_ in range(3):                                                # gold ties: the same row, from both
        y = R3_AY + (8 + g_ + 0.5) * R3_S; seg(c, xl + (R3_H + 1.5) * R3_S, y, xr - (R3_H + 1.5) * R3_S, y, GOLD, 0.75 * done[g_] * cmp_, 1.0)
    y = R3_AY + 3.5 * R3_S; seg(c, xl + (R3_H + 1.5) * R3_S, y, xr - (R3_H + 1.5) * R3_S, y, GOLD, 0.35 * cmp_, 0.8, (3, 3)); label(c, 'the same rows', CX, y - 6, cmp_, GOLD, 9.0)

# ---- r4: the rows accumulate, and the view widens to hold them
def _smin(a, b, p=6.0): return (a ** -p + b ** -p) ** (-1.0 / p)
def _r4_cam(t):
    rows = 10.0 + 110.0 * min(1.0, max(0.0, (t - 0.6) / 16.4)) ** 1.5; ay = R3_AY + (66.0 - R3_AY) * ss(0.0, 6.0, t)
    return rows, CX, ay, _smin(R3_S, (300.0 - ay) / (rows + 1.0))

def r4(c, tb):
    rows, ax, ay, s = _r4_cam(tb); tiles(c, CX, R2_TY, R2_TP, R2_THS, 0.6 * (1 - ss(1.0, 4.5, tb)))
    rgb, al = row_look(rows); draw_field(c, FIELD, ax, ay, s, rgb, al)

# ---- r5: the figure alone. The view goes in, to the rule at work inside it, and comes out to the whole
_E4 = _r4_cam(18.0)
def _focus(ax, ay, s): return ((CX - ax) / s, (180.0 - ay) / s, s)
R5_KEY = [(0.0, _focus(_E4[1], _E4[2], _E4[3])), (4.5, (0.0, 62.0, 1.9)), (8.5, (14.0, 70.5, 18.0)), (11.6, (14.0, 70.5, 18.0)), (16.0, (0.0, 120.0, 1.45)), (20.0, (0.0, 120.0, 1.45))]
R5_WIN = [(9.0 + 0.62 * k, 12 + k) for k in range(4)]                  # when, and at which cell of row 70, the rule is shown at work

def _cam(keys, t):
    k = max(0, sum(1 for t0, _ in keys if t >= t0) - 1); k = min(k, len(keys) - 2); (t0, a), (t1, b) = keys[k], keys[k + 1]; e = ss(t0, t1, t)
    s = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * e)
    w = e if abs(b[2] - a[2]) < 1e-9 else (1.0 / a[2] - 1.0 / s) / (1.0 / a[2] - 1.0 / b[2])       # the focus moves in step with what is seen, so the turn into a zoom is smooth
    fj, fr = a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w
    return CX - fj * s, 180.0 - fr * s, s

def r5(c, tb):
    rows = 120.0 + 120.0 * ss(0.0, 15.5, tb) ** 0.9 if tb > 0 else 120.0; ax, ay, s = _cam(R5_KEY, tb)
    rgb, al = row_look(rows + 9.0 * ss(15.5, 19.5, tb)); draw_field(c, FIELD, ax, ay, s, rgb, al, grid=ss(9.0, 14.0, s))      # at the end the last rows settle too
    for t0, j in R5_WIN:
        a = win(tb, t0, t0 + 0.62, 0.12)
        if a > 0: _window(c, 70, j, s, ay, a, ax)

# ---- the complete state, and the figure as it is taken back
def _band(c, a):
    """A ground for the caption where the figure runs beneath it."""
    if a <= 0: return
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 286), skia.Point(0, 314)], [skia.Color(INK[0], INK[1], INK[2], 0), skia.Color(INK[0], INK[1], INK[2], int(235 * a))]))
    c.drawRect(skia.Rect.MakeLTRB(0, 286, W, H), p)

_GOLDF, _CYANF, _SILWF = (np.array(x, float) for x in (GOLD, CYAN, SILW))

def _look(pf, ghost, tail, pa=1.0, keep=R_N, below=1.0):
    """Colour and strength of each row when the complete state is rows pf - 1 (before: gold) and pf (now: cyan). The rows above are only a
    trace of what was made (ghost); the rows below have been taken back and are gone. pf may lie between rows: the state is then in passage."""
    r = np.arange(R_N + 1, dtype=float)
    wb = np.clip(1 - np.abs(r - (pf - 1)), 0, 1) * pa; wn = np.clip(1 - np.abs(r - pf), 0, 1) * pa; wp = wb + wn
    rgb = wb[:, None] * _GOLDF + wn[:, None] * _CYANF + (1 - wp)[:, None] * _SILWF
    other = np.where(r < pf, ghost, below * ghost * (1 - np.clip((r - pf) / tail, 0, 1)) * (r <= keep))
    return rgb, wp * 0.95 + (1 - wp) * other

def _pair(c, pf, ax, ay, s, a=1.0):
    """The two rows of the complete state, marked: as two bands when the cells are small, as two rows of the lattice when they are large."""
    if a <= 0: return
    v = ss(4.0, 5.5, s)
    if v < 1:
        for rr, col in ((pf - 1, GOLD), (pf, CYAN)):
            y = ay + rr * s; h = max(s, 1.6); half = (max(rr, 0) + 1.5) * s
            rect(c, ax - half, y - (h - s) / 2, ax + half, y + s + (h - s) / 2, col, 0.22 * a * (1 - v), fill=True)
    if v > 0:
        p = int(math.floor(pf)); j0, j1 = max(-(R_C - 1), int(math.floor((0 - ax) / s)) - 1), min(R_C - 1, int(math.ceil((W - ax) / s)) + 1)
        for rr in (p - 1, p, p + 1):
            wb = max(0.0, 1 - abs(rr - (pf - 1))); wn = max(0.0, 1 - abs(rr - pf)); w_ = wb + wn
            if w_ <= 0: continue
            col = mixc(GOLD, CYAN, wn / w_); y = ay + rr * s
            for j in range(j0, j1 + 1):
                x = ax + j * s; edge = 1 - ss(0.32 * W, 0.5 * W, abs(x - CX))
                if edge > 0: rect(c, x - s / 2 + 1.2, y + 1.2, x + s / 2 - 1.2, y + s - 1.2, col, 0.5 * v * a * w_ * edge, 0.9, r=2.2)

# ---- r6: two rows are everything. The rule, applied to them, gives the row before
N6 = 3                                                                 # inverse steps shown close to
R6_J = next(j for j in range(-6, 7) if FIELD[R_N - 2, R_C + j:R_C + j + 4].sum() == 2)       # four cells of the row to be found, two of them on
WHOLE = (0.0, 153.6, 1.12)                                            # the whole figure, clear of the caption: its last rows can be seen
R6_KEY = [(0.0, (0.0, 120.0, 1.45)), (2.4, WHOLE), (4.2, WHOLE), (7.6, (R6_J + 1.5, R_N - 1.1, 18.0)), (14.0, (R6_J + 1.5, R_N - 1.1, 18.0)), (18.2, WHOLE), (20.0, WHOLE)]
R6_CT = [8.2 + 0.72 * k for k in range(4)]                             # the four cells found one by one
R6_STEP = ((11.2, 12.1), (12.4, 13.0), (13.2, 13.8))                   # then whole rows: the state moves back by one row, three times
def _pf6(tb): return R_N - sum(ss(a, b, tb) for a, b in R6_STEP)

def r6(c, tb):
    ax, ay, s = _cam(R6_KEY, tb); pf = _pf6(tb); pa = ss(1.6, 3.4, tb)
    ghost = 0.86 - 0.36 * ss(1.6, 4.0, tb) - 0.2 * ss(3.0, 9.0, s)      # close to, the rows above are fainter still: they are not what is held
    rgb, al = _look(pf, ghost, 1.0, pa); draw_field(c, BACK_R[1:], ax, ay, s, rgb, al); _pair(c, pf, ax, ay, s, pa)
    for k, t0 in enumerate(R6_CT):                                    # the same figure as before; now the top cell is the one found
        j = R6_J + k; _window(c, R_N, j, s, ay, win(tb, t0, t0 + 0.72, 0.14), ax)
        f = ss(t0 + 0.3, t0 + 0.56, tb) * (1 - ss(R6_STEP[0][1] - 0.3, R6_STEP[0][1], tb))
        if f > 0:
            x, y = ax + j * s, ay + (R_N - 2) * s; rect(c, x - s / 2 + 1.2, y + 1.2, x + s / 2 - 1.2, y + s - 1.2, GOLD, 0.9 * f, 1.0, r=2.2)
            if BACK_R[R_N - 1, R_C + j]: rect(c, x - s / 2 + 2.6, y + 2.6, x + s / 2 - 2.6, y + s - 2.6, GOLD, 0.95 * f, fill=True, r=1.8)
    _band(c, win(tb, 0.0, 20.0, 1.0))

# ---- ret: taken back. The inverse map carries the complete state up through the trace of its own figure, to the one cell
RET_KEY = [(0.0, WHOLE), (3.0, WHOLE), (11.0, (0.0, 0.5, 16.0)), (18.0, (0.0, 0.5, 16.0))]
RET_RUN = (0.8, 10.6)

def ret(c, tb):
    ax, ay, s = _cam(RET_KEY, tb); pf = (R_N - N6) * (1 - ss(*RET_RUN, tb))          # the state holds rows pf - 1 and pf, recovered by R_N - pf inverse steps
    out = 1 - ss(12.6, 15.2, tb); one = 1 - ss(14.6, 16.6, tb)
    rgb, al = _look(pf, 0.5, 10.0, 1.0, R_N - N6, 1 - ss(8.6, 11.4, tb)); al[0] *= one      # what has been taken back leaves a short wake, and then nothing
    draw_field(c, BACK_R[1:], ax, ay, s, rgb, al); _pair(c, pf, ax, ay, s, out)       # the rows drawn are the rows the inverse map gives (asserted equal to the figure's)
    glow_point(c, CX, CY, ss(13.6, 16.2, tb))

HEAD_R5 = lambda u: 1 - ss(0.0, 0.15, u)

def r30(c, kind, u, tb, tq):
    {'r1': r1, 'r2': r2, 'r3': r3, 'r4': r4, 'r5': r5, 'r6': r6, 'ret': ret}[kind](c, tb)


# ================================================================ what logos_c needs
SCENES = {21: tm, 22: gen, 23: rca, 24: r30}
XFADE = {(22, 'uni2'): (0.8, 0.0), (22, 'uni3'): (0.8, 0.0)}
NOTATION = {}
HEAD = {(24, 'r5'): HEAD_R5, (24, 'r6'): lambda u: 0.0, (24, 'ret'): lambda u: 0.0}
NOTES = dict(tm1='a tape, a reading, a kept state, a table', tm2='the brief’s pseudocode, run: 1011 to 1100', tm3='C = (q, h, T); one map, repeated', uni1='a fixed function, and what a machine adds',
             uni2='the turning row: look up, exchange, turn', uni3='G ∘ E = E ∘ F, for any table',
             ca1='five cells on a ring: the rule at one cell, then at all', ca2='the automaton on a tape: a real table, run', ca3='the arrangement as the rule', ca4='two arrangements, the same generations', ca5='the inverse map on the complete state',
             r1='a table of eight digits, and the state before added in (158R)', r2='one cell on; the rule at work', r3='two arrangements, the same rows', r4='the rows accumulate', r5='the figure: in to the rule, out to the whole',
             r6='two rows are the complete state; the rule gives the row before', ret='taken back by the inverse map, to the one cell')
