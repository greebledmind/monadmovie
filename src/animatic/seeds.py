"""Seeds planted inside existing questions of LOGOS (approved 6 Dec): short constructions that the later theorems grow from."""
import sys, math, itertools
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
from lib import *
import p7_witness as P7

CORN = list(itertools.product((0, 1), repeat=3))
A_, B_ = [1, 3, 0, 2], [2, 0, 4, 1]
T1 = [[a + b for b in B_] for a in A_]; T2 = [r[:] for r in T1]; T2[2][1] += 3
additive = lambda T: all(T[i][j] - T[i][0] - T[0][j] + T[0][0] == 0 for i in range(4) for j in range(4))
assert additive(T1) and not additive(T2)
assert (0 + 5 + 5) % 3 == ((0 + 2) + 2) % 3                          # two steps as one, read; and the kept rule taken twice


def seedA(c, u, tb):
    P = lambda b: (320 + 120 * (b[0] - 0.5) + 52 * (b[2] - 0.5), 180 - 120 * (b[1] - 0.5) - 34 * (b[2] - 0.5))
    a = win(u, 0.0, 1.0, 0.06); half = ss(9.0, 10.2, tb); quart = ss(11.4, 12.6, tb); dist = win(tb, 4.2, 9.0, 0.5)
    for p in CORN:
        for q in CORN:
            if p < q and sum(abs(x - y) for x, y in zip(p, q)) == 1:
                on = dist > 0 and (p, q) in (((0, 1, 0), (1, 1, 0)), ((1, 1, 0), (1, 1, 1)))
                (x0, y0), (x1, y1) = P(p), P(q); seg(c, x0, y0, x1, y1, GOLD if on else SILVER, (0.95 * dist if on else 0.4) * a, 2.0 if on else 0.9)
    for b in CORN:
        x, y = P(b); col = CYAN if (half > 0.5 and b[0] == 0) else SILVER
        circ(c, x, y, 3.4 if not quart else 3.4 + 1.2 * b[1] * quart, col, 0.95 * a, fill=True)
        text(c, '%d%d%d' % b, x + (12 if b[0] else -12), y + (14 if not b[1] else -8), 9.5, WH, 0.9 * a * ss(0.6, 2.4, tb), 'c', TFM)
        if dist > 0 and b in ((0, 1, 0), (1, 1, 1)): circ(c, x, y, 8, CYAN, 0.9 * dist * a, 1.3)
    text(c, 'two digits differ: two steps apart', 320, 292, 9.5, WH, 0.9 * dist * a, 'c', TFI)
    if half > 0:
        (x0, y0), (x1, y1) = (320 + 26, 180 - 60 - 17 - 22), (320 - 26, 180 + 60 + 17 + 22)
        seg(c, 320 + 26 - 0, 86, 320 - 26, 274, VIOLET, 0.7 * half * a, 1.0, (4, 4))
        text(c, 'each mark cuts the space in half' if quart < 0.5 else 'and each half in half again', 320, 292, 9.5, WH, 0.9 * half * a, 'c', TFI)


def seedB(c, u, tb):
    a = win(u, 0.0, 1.0, 0.06)
    for k, (T, x0, lab) in enumerate(((T1, 120.0, 'a sum of one part for each side'), (T2, 380.0, 'not such a sum'))):
        ap = a * (1.0 if k == 0 else ss(5.2, 6.4, tb)); y0 = 118.0
        for i in range(4):
            rect(c, x0 - 30, y0 + 26 * i, x0 - 6, y0 + 26 * i + 24, CYAN, 0.5 * ap, 0.9, r=2); text(c, str(A_[i]), x0 - 18, y0 + 26 * i + 16, 10, CYAN, ap, 'c', TFM)
            rect(c, x0 + 26 * i, y0 - 30, x0 + 26 * i + 24, y0 - 6, CYAN, 0.5 * ap, 0.9, r=2); text(c, str(B_[i]), x0 + 26 * i + 12, y0 - 14, 10, CYAN, ap, 'c', TFM)
            for j in range(4):
                odd = T[i][j] != A_[i] + B_[j]
                rect(c, x0 + 26 * j, y0 + 26 * i, x0 + 26 * j + 24, y0 + 26 * i + 24, WH if odd else SILVER, (0.95 if odd else 0.4) * ap, 1.4 if odd else 0.8, r=2)
                text(c, str(T[i][j]), x0 + 26 * j + 12, y0 + 26 * i + 16, 10, WH, ap, 'c', TFM)
        text(c, lab, x0 + 40, y0 + 132, 9.5, GOLD if k == 0 else WH, 0.9 * ap * ss(2.0 + 5.4 * k, 3.2 + 5.4 * k, tb), 'c', TFI)


def seedC(c, u, tb):
    a = win(u, 0.0, 1.0, 0.06)
    def dial(cx, cy, r, n, steps, big, lab):
        P = lambda k: (cx + r * math.cos(-math.pi / 2 + 2 * math.pi * k / n), cy + r * math.sin(-math.pi / 2 + 2 * math.pi * k / n))
        circ(c, cx, cy, r, SILVER, 0.3 * a, 0.9)
        for k in range(n): x, y = P(k); circ(c, x, y, 2.0, SILVER, 0.7 * a, fill=True)
        for i, (p, q) in enumerate(steps):
            f = ss(1.0 + 1.6 * i, 2.2 + 1.6 * i, tb); (x0, y0), (x1, y1) = P(p), P(q); arrow(c, x0, y0, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, CYAN, 0.9 * a * min(1, 4 * f), 1.3, 5)
        f = ss(5.2, 6.6, tb); (x0, y0), (x1, y1) = P(big[0]), P(big[1]); arrow(c, x0, y0, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, GOLD, a * min(1, 4 * f), 2.0, 6)
        text(c, lab, cx, cy + r + 24, 9.5, SILVER, 0.8 * a, 'c', TFI)
    dial(200, 172, 78, 12, ((0, 5), (5, 10)), (0, 10), 'the dial: two steps, and the two as one')
    dial(460, 172, 44, 3, ((0, 2), (2, 1)), (0, 1), 'what is kept: its rule, twice')


def seedD(c, u, tb):
    a = win(u, 0.0, 1.0, 0.06); bits = (1, 0, 1, 1)
    def xy(pre): k = len(pre); i = int(''.join(map(str, pre)) or '0', 2); span = 16 >> k; return 80 + 30 * (i * span + span / 2.0), 84 + 44 * k
    for k in range(4):
        for pre in itertools.product((0, 1), repeat=k):
            for b in (0, 1):
                on = pre == bits[:k] and b == bits[k]; f = ss(2.0 + 1.2 * k, 3.0 + 1.2 * k, tb) if on else 0.0
                (x0, y0), (x1, y1) = xy(pre), xy(pre + (b,)); seg(c, x0, y0, x1, y1, SILVER, 0.35 * a, 0.8)
                if f > 0: seg(c, x0, y0, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, GOLD, a, 2.0)
    for pre in itertools.product((0, 1), repeat=4): x, y = xy(pre); circ(c, x, y, 2.6, GOLD if pre == bits and tb > 6.6 else SILVER, 0.9 * a, fill=True)
    x, y = xy(bits); text(c, '1011', x, y + 18, 10.5, GOLD, a * ss(6.6, 7.6, tb), 'c', TFM); text(c, 'one path to each row of the program', CX, 296, 9.5, WH, 0.9 * a * ss(6.6, 7.6, tb), 'c', TFI)


def seedE(c, u, tb):
    a = win(u, 0.0, 1.0, 0.06)
    c.saveLayerAlpha(None, int(255 * a)); P7.content(c, 1.2 + 0.55 * tb, 1.0, True); c.restore()
    seg(c, 300, 92, 300, 262, SILVER, 0.3 * a, 0.9, (3, 5)); text(c, 'outside', 400, 176, 11, SILVER, 0.85 * a, 'c', TFI)
    text(c, 'only what crosses the wall is seen from here', 440, 236, 9.5, SILVER, 0.7 * a * ss(3.0, 4.2, tb), 'c', TFI)


def draw(c, kind, u, tb): {'seedA': seedA, 'seedB': seedB, 'seedC': seedC, 'seedD': seedD, 'seedE': seedE}[kind](c, u, tb)
