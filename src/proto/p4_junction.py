"""Motion study 4: the junction as one instrument (A10, A11(c)). Level, threshold, table and fold in a single construction.
The level is aq.level; the outputs are the strict threshold of aq.gate; NAND and NOR are the paper's two windows for the bias."""
from lib import *

NUM, TITLE, T_END = 4, 'the junction as one instrument', 80.0
STAND = 'A10, A11(c): proved, ideal model'
LIMIT = 'An ideal strict detector; outputs restored by assumption: A10, A11(c). Inputs and bias are settings, not flows.'
ROWS = [(0, 0), (0, 1), (1, 0), (1, 1)]
B_NAND, B_NOR = 0.5, 0.2
assert aq.NAND_WINDOW[0] < B_NAND <= aq.NAND_WINDOW[1] and aq.NOR_WINDOW[0] < B_NOR <= aq.NOR_WINDOW[1]
assert [aq.gate(a, b, B_NAND) for a, b in ROWS] == [1, 1, 1, 0] and [aq.gate(a, b, B_NOR) for a, b in ROWS] == [1, 0, 0, 0]
assert abs((B_NAND - aq.level(1, 0)) - 1 / 6) < 1e-12 and abs((aq.level(1, 1) - B_NAND) - 1 / 6) < 1e-12      # the widest margin
KEYS = [(0, 0, 0), (7.2, 1, 0), (19.4, 0, 1), (22.4, 1, 1), (33.4, 0, 0), (35.9, 0, 1), (38.4, 1, 0), (40.9, 1, 1), (46.9, 0, 0), (48.4, 0, 1), (49.9, 1, 0), (51.4, 1, 1), (54.0, 1, 0)]
T_NAND, T_NOR = (33.6, 36.1, 38.6, 41.1), (47.0, 48.5, 50.0, 51.5)
CAPS = [(1.5, 8.8, 'Two inputs and a reference meet at one point. Each input is set high or low.'),
        (9.4, 14.8, 'One input high, the other low. The level at the meeting point settles.'),
        (15.6, 23.6, 'At one third: the mean of the three. Trade the inputs and the level does not move.'),
        (24.2, 31.8, 'The fold again, performed by water: four settings, three levels. The level counts the high inputs and cannot tell which.'),
        (32.6, 43.8, 'A strict detector with its bias between one third and two thirds reads the level as NAND.'),
        (44.4, 52.0, 'Moved below one third, the same junction reads NOR. The function is set by the bias.'),
        (52.8, 61.6, 'The widest margin is a sixth of a step. Disturb the level by more and the output is wrong.'),
        (62.4, 70.4, 'Ask for an answer that depends on which input is high. No bias can give it: the level has already forgotten.'),
        (71.2, 78.2, 'The gate is read through the sum of its inputs: a kept state of three levels.')]
STAGES = [(0, 'Encounter'), (9.4, 'One high, one low'), (15.6, 'Realization: the level is a sum'), (24.2, 'The fold, by water'), (32.6, 'Reading the level: NAND'),
          (44.4, 'The same junction: NOR'), (52.8, 'Failure: beyond the margin'), (62.4, 'Failure: an answer the level cannot give'), (71.2, 'Formalization')]
BASE, UNIT = 236.0, 104.0
CXS, GX = (62.0, 118.0, 174.0), 262.0
TX = (404.0, 436.0, 484.0, 538.0, 588.0)


def inputs(t):
    x1, x2 = KEYS[0][1], KEYS[0][2]
    for tk, a, b in KEYS[1:]:
        f = ss(tk - 1.0, tk, t); x1 += (a - x1) * f; x2 += (b - x2) * f
    return x1, x2


def column(c, x, v, col, a, w=30.0, top=1.0):
    rect(c, x - w / 2, BASE - UNIT * top - 6, x + w / 2, BASE, SILVER, 0.55 * a, 1.0, r=2)
    rect(c, x - w / 2 + 2, BASE - max(2.0, UNIT * v), x + w / 2 - 2, BASE - 1, col, 0.55 * a, fill=True)
    seg(c, x - w / 2 + 2, BASE - max(2.0, UNIT * v), x + w / 2 - 2, BASE - max(2.0, UNIT * v), col, a, 1.6)


def content(c, t, fade, emb):
    x1, x2 = inputs(t); row = ROWS.index((round(x1), round(x2)))
    beta = B_NAND + (B_NOR - B_NAND) * ss(44.6, 46.0, t) * (1 - ss(52.6, 53.6, t))
    amp = 0.24 * ss(55.0, 60.0, t) * (1 - ss(60.6, 61.4, t))
    L = aq.level(x1, x2) + amp * math.sin(2 * math.pi * 0.9 * t)
    out = int(L < beta)
    # the apparatus: two inputs and a reference, set; one meeting point
    for x, v, lab in zip(CXS, (x1, x2, 0.0), ('x₁', 'x₂', 'reference')):
        column(c, x, v, CYAN, fade); text(c, lab, x, BASE + 30, 10 if len(lab) < 3 else 9, SILVER, 0.85 * fade, 'c', None if len(lab) < 3 else TFI)
        seg(c, x, BASE, x, BASE + 10, SILVER, 0.5 * fade, 1.0)
    for x, v in zip(CXS[:2], (x1, x2)): text(c, 'high' if v > 0.5 else 'low', x, BASE - UNIT - 14, 9.5, WH, 0.85 * fade, 'c', TFI)
    seg(c, CXS[0], BASE + 10, GX, BASE + 10, SILVER, 0.5 * fade, 1.0); seg(c, GX, BASE, GX, BASE + 10, SILVER, 0.5 * fade, 1.0)
    shown = ss(15.6, 17.4, t)
    column(c, GX, L * shown, GOLD, fade, 34.0, 0.78); text(c, 'the meeting point', GX, BASE + 30, 9, SILVER, 0.8 * fade, 'c', TFI)
    for f, lab in ((1 / 3, '⅓'), (2 / 3, '⅔')):
        seg(c, GX + 17, BASE - UNIT * f, GX + 24, BASE - UNIT * f, SILVER, 0.7 * fade * shown, 1.0); text(c, lab, GX + 33, BASE - UNIT * f + 4, 11, SILVER, 0.85 * fade * shown, 'c')
    # the detector: a bias, set; a strict threshold
    ba = ss(32.6, 34.0, t) * fade
    if ba > 0:
        yb = BASE - UNIT * beta
        for (lo, hi), on in ((aq.NAND_WINDOW, 1 - ss(44.6, 46.0, t) * (1 - ss(52.6, 53.6, t))), (aq.NOR_WINDOW, ss(44.6, 46.0, t) * (1 - ss(52.6, 53.6, t)))):
            rect(c, GX - 17, BASE - UNIT * hi, GX + 17, BASE - UNIT * lo, VIOLET, 0.16 * ba * on, fill=True)      # the window the bias may lie in
        seg(c, GX - 24, yb, GX + 24, yb, VIOLET, ba, 1.4, (4, 3)); line(c, [(GX - 34, yb - 5), (GX - 34, yb + 5), (GX - 25, yb)], VIOLET, ba, 1.0, close=True, fill=True)
        text(c, 'bias, set', GX - 38, yb + 3.5, 9, VIOLET, 0.9 * ba, 'r', TFI)
        ox, oy = 338.0, 150.0; wrong = amp > 0 and out == 0
        circ(c, ox, oy, 13, GOLD, ba, 1.3); circ(c, ox, oy, 13, GOLD, 0.85 * ba * out, fill=True)
        text(c, str(out), ox, oy + 5, 14, INK if out else WH, ba, 'c', TFM); text(c, 'output', ox, oy + 30, 9.5, SILVER, 0.8 * ba, 'c', TFI)
        text(c, 'level below bias: 1', ox, oy - 22, 9, SILVER, 0.7 * ba, 'c', TFI)
        if wrong: circ(c, ox, oy, 19, WH, 0.9 * ba, 1.2); text(c, 'wrong', ox, oy + 46, 10, WH, 0.95 * ba, 'c', TFI)
        if amp > 0:                                                                     # the margin either side of the bias
            for s in (-1, 1): seg(c, GX + 40, yb + s * UNIT / 6, GX + 52, yb + s * UNIT / 6, WH, 0.8 * ba, 1.0)
            seg(c, GX + 46, yb - UNIT / 6, GX + 46, yb + UNIT / 6, WH, 0.6 * ba, 0.9); text(c, 'margin: a sixth', GX + 40, yb + UNIT / 6 + 15, 9, WH, 0.85 * ba, 'l', TFI)
    # the table of the same instrument
    ta = ss(15.6, 17.4, t) * fade
    if ta > 0:
        for x, h, on in zip(TX, ('x₁', 'x₂', 'level', 'NAND', 'NOR'), (1, 1, 1, ss(32.6, 34.0, t), ss(44.4, 45.8, t))): text(c, h, x, 92, 10, SILVER, 0.85 * ta * on, 'c')
        seg(c, TX[0] - 16, 99, TX[4] + 22, 99, SILVER, 0.4 * ta, 0.9)
        for i, (a, b) in enumerate(ROWS):
            y = 120 + 24 * i; on = i == row
            if on: rect(c, TX[0] - 18, y - 15, TX[4] + 24, y + 7, GOLD, 0.8 * ta, 1.0, r=3)
            al = ta * (0.95 if on else 0.55)
            text(c, str(a), TX[0], y, 12, WH, al, 'c'); text(c, str(b), TX[1], y, 12, WH, al, 'c')
            text(c, ('0', '⅓', '⅓', '⅔')[i], TX[2], y, 12, GOLD, al * ss((33.6, 19.6, 16.8, 22.6)[i], (33.6, 19.6, 16.8, 22.6)[i] + 0.5, t), 'c')
            text(c, str(aq.gate(a, b, B_NAND)), TX[3], y, 12, WH, al * ss(T_NAND[i], T_NAND[i] + 0.5, t), 'c')
            text(c, str(aq.gate(a, b, B_NOR)), TX[4], y, 12, WH, al * ss(T_NOR[i], T_NOR[i] + 0.5, t), 'c')
    # the fold of the four settings onto three levels, kept beside the table
    fa = ss(24.2, 25.4, t) * fade
    if fa > 0:
        f = ss(25.6, 28.8, t); fx, fy, h = 412.0, 256.0, 22.0             # the square of two marks as the film first drew it; 01 folds onto 10
        P = {(0, 0): (fx - h, fy + h), (1, 0): (fx + h, fy + h), (0, 1): (fx - h + 2 * h * f, fy - h + 2 * h * f), (1, 1): (fx + h, fy - h)}
        for p, q in (((0, 0), (1, 0)), ((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, 1), (1, 1))): seg(c, P[p][0], P[p][1], P[q][0], P[q][1], GOLD, 0.7 * fa, 1.1)
        seg(c, P[(0, 0)][0], P[(0, 0)][1], P[(1, 1)][0], P[(1, 1)][1], VIOLET, 0.6 * fa, 0.9, (3, 3))                 # the fold line
        for k, (x, y) in P.items():
            circ(c, x, y, 3.0, GOLD, fa, fill=True)
            if k == ROWS[row]: circ(c, x, y, 7.5, CYAN, 0.9 * fa, 1.3)
            text(c, '%d%d' % k, x + (-13 if k[0] == 0 and k[1] == 0 else 13 if k == (1, 1) else (-13 if k == (0, 1) else 13)), y + (3.5 if k in ((0, 0), (1, 1), (0, 1)) else 14), 8.5, SILVER, 0.8 * fa * (1 - f), 'c')
        for lab, (x, y) in (('0', (fx - h - 12, fy + h + 4)), ('1', (fx + h + 12, fy + h + 4)), ('2', (fx + h + 12, fy - h + 4))): text(c, lab, x, y, 10, GOLD, fa * f, 'c')
        text(c, 'high inputs', fx, fy + h + 20, 9, SILVER, 0.75 * fa * f, 'c', TFI)
    # an answer the level cannot give
    qa = ss(62.4, 63.8, t) * fade
    if qa > 0:
        qx = 452.0
        text(c, 'wanted: 1 only if x₁ alone is high', qx, 232, 9, WH, 0.9 * qa, 'l', TFI)
        for i, (lab, ans) in enumerate((('x₁ x₂ = 0 1   level ⅓', '0'), ('x₁ x₂ = 1 0   level ⅓', '1'))):
            text(c, lab, qx, 252 + 18 * i, 10.5, SILVER, 0.9 * qa, 'l'); text(c, ans, qx + 140, 252 + 18 * i, 12, WH, qa, 'c', TFM)
        text(c, 'one level, two answers', qx, 292, 9.5, GOLD, 0.95 * qa * ss(65.0, 66.2, t), 'l', TFI)


if __name__ == '__main__': run(sys.modules[__name__])
