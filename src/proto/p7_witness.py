"""Motion study 7: interior and witness (A20(b), A21, A21(a)) on the toy carrier of the reconstruction file: 35 states, step g -> 3g + 1,
read by remainder on division by seven. Every state, leap and count drawn is computed here; the theorem is the paper's."""
from lib import *

NUM, TITLE, T_END = 7, 'interior and witness', 79.5
STAND = 'A21: proved in the paper · toy carrier run here'
LIMIT = 'A toy carrier. The theorem is A21. The ladder is built and stored beforehand, and a count of ticks is carried.'
NG, NQ, G0 = 35, 7, 3
F = lambda g: (3 * g + 1) % NG
pi = lambda g: g % NQ
FB = [(3 * r + 1) % NQ for r in range(NQ)]
assert all(pi(F(g)) == FB[pi(g)] for g in range(NG))               # the reading has a rule of its own: A0(a)
LAD = [FB]
for _ in range(4): LAD.append([LAD[-1][LAD[-1][r]] for r in range(NQ)])   # rungs for 1, 2, 4, 8, 16 steps: each is the one below, twice
BAD = [list(x) for x in LAD]; BAD[2] = [(r + 1) % NQ for r in BAD[2]]
STEP_T = [2.0 + 0.9 * k for k in range(6)] + [10.0 + 1.1 * k for k in range(6)] + [19.0 + 0.25 * k for k in range(21)] + [62.0 + 0.4 * k for k in range(6)]
ORB = [G0]
for _ in STEP_T: ORB.append(F(ORB[-1]))
RS = pi(ORB[12]); W = [RS, LAD[4][RS]]; W += [LAD[2][W[1]]]; W += [LAD[0][W[2]]]
B = [RS, BAD[4][RS]]; B += [BAD[2][B[1]]]; B += [BAD[0][B[2]]]
assert W[3] == pi(ORB[33]) and B[3] != W[3] and pi(ORB[39]) == pi(ORB[33])   # three leaps reach it; a wrong rung does not; six more steps repeat it
LEAP_T, BAD_T = (33.0, 35.0, 37.0), (52.5, 54.0, 55.5)
CAPS = [(1.5, 8.4, 'Inside the wall a carrier of thirty-five states takes its steps. At the wall only seven readings can be told apart.'),
        (9.2, 17.6, 'Outside, a witness holds only the reading and its rule. A message at each step shows that they agree.'),
        (18.4, 27.6, 'The messages stop. The carrier takes twenty-one steps in silence.'),
        (28.4, 33.0, 'A ladder prepared beforehand: each rung is the rung below, taken twice.'),
        (33.6, 41.0, 'Twenty-one is sixteen and four and one: three moves. The carrier took every one of its steps.'),
        (41.8, 49.6, 'Inside the wall nothing was skipped. And the ladder had to be built and stored first.'),
        (50.4, 59.6, 'With one rung wrong the witness lands elsewhere, and the first message shows it.'),
        (60.4, 69.6, 'The reading repeats every six steps, so silences of twenty-one and twenty-seven look alike. A count of ticks must be carried too.'),
        (70.4, 77.6, 'What is kept can be carried outside, and advanced there by composing its rule with itself.')]
STAGES = [(0, 'Encounter: an interior richer than its boundary'), (9.2, 'A witness outside'), (18.4, 'Silence'), (28.4, 'Realization: transport by doubling'),
          (41.8, 'What fell, what stayed, what rose'), (50.4, 'Failure: a wrong rung'), (60.4, 'Failure: a reading that repeats'), (70.4, 'Formalization')]
CXW, CYW, RW, RR = 140.0, 172.0, 86.0, 62.0
BX, WX, WR = CXW + RW, 372.0, 26.0
LX0, LX1 = 474.0, 606.0


def ring(g): a = -math.pi / 2 + 2 * math.pi * g / NG; return CXW + RR * math.cos(a), CYW + RR * math.sin(a)
def dial7(x, y, r, q): a = -math.pi / 2 + 2 * math.pi * q / NQ; return x + r * math.cos(a), y + r * math.sin(a)


def draw_dial(c, x, y, r, lit, a, col=GOLD):
    circ(c, x, y, r, col, 0.35 * a, 0.9)
    for q in range(NQ):
        px, py = dial7(x, y, r, q); circ(c, px, py, 2.4, col, 0.9 * a, 1.0)
    if lit is not None: px, py = dial7(x, y, r, lit); circ(c, px, py, 2.0 * 2.2 + 3, col, 0.2 * a, fill=True); circ(c, px, py, 4.2, col, a, fill=True)


def content(c, t, fade, emb):
    n = sum(1 for s in STEP_T if t >= s); mv = ss(STEP_T[n - 1], STEP_T[n - 1] + 0.2, t) if n else 1.0
    g_prev, g = ORB[max(0, n - 1)], ORB[n]; read = pi(g if mv > 0.5 else g_prev)
    # inside: the carrier, with the class of its present state outlined
    circ(c, CXW, CYW, RW, SILVER, 0.6 * fade, 1.2); circ(c, CXW, CYW, RW - 3, SILVER, 0.22 * fade, 0.8)
    text(c, 'inside', CXW, CYW - RW - 8, 9.5, SILVER, 0.75 * fade, 'c', TFI)
    for k in range(NG): x, y = ring(k); circ(c, x, y, 1.5, CYAN, 0.6 * fade, fill=True)
    poly(c, [ring(read + NQ * m) for m in range(5)], GOLD, 0.75 * fade, 1.3)
    (x0, y0), (x1, y1) = ring(g_prev), ring(g); token(c, x0 + (x1 - x0) * mv, y0 + (y1 - y0) * mv, CYAN, fade, 4.0)
    # at the wall: the reading. Only this crosses
    circ(c, BX, CYW, 21, INK, fade, fill=True); draw_dial(c, BX, CYW, 15, read, fade); text(c, 'the reading at the wall', BX + 24, CYW + 38, 9, SILVER, 0.75 * fade, 'l', TFI)
    # outside: the witness
    wa = ss(9.2, 10.4, t) * fade
    if wa > 0:
        if t < 18.4: wit = pi(ORB[sum(1 for s in STEP_T if t - 0.25 >= s)])
        elif t < 51.0 or t >= 59.8: wit = W[sum(1 for s in LEAP_T if t >= s)]
        else: wit = B[sum(1 for s in BAD_T if t >= s)]
        draw_dial(c, WX, CYW, WR, wit, wa); text(c, 'the witness, outside', WX, CYW - WR - 12, 9.5, SILVER, 0.8 * wa, 'c', TFI)
        for s in LEAP_T + BAD_T:
            fl = win(t, s, s + 0.9, 0.3)
            if fl > 0: px, py = dial7(WX, CYW, WR, wit); circ(c, px, py, 5 + 12 * ss(s, s + 0.9, t), GOLD, 0.8 * fl * wa, 1.2)
        silent = 18.4 <= t < 38.5 or 51.0 <= t < 59.8
        taut = 1 - ss(18.4, 19.4, t) * (1 - ss(38.3, 39.0, t)) - ss(51.0, 51.6, t) * (1 - ss(59.6, 60.0, t))
        bad = win(t, 57.0, 59.7, 0.3)
        thread(c, BX + 16, CYW, WX - WR - 4, CYW, (0.9 if not silent else 0.45) * wa * (1 - bad), taut)
        if bad > 0: seg(c, BX + 16, CYW, WX - WR - 4, CYW, WH, 0.9 * bad * wa, 1.2, (4, 4)); text(c, 'they differ', (BX + WX - WR) / 2 + 6, CYW - 8, 10, WH, 0.95 * bad * wa, 'c', TFI)
        msgs = sum(1 for s in STEP_T[6:12] if t - 0.25 >= s) + (1 if t >= 38.5 else 0)
        for s in STEP_T[6:12] + [38.25]:                               # a message crossing
            f = (t - s) / 0.25
            if 0 <= f <= 1: circ(c, BX + 16 + (WX - WR - BX - 20) * f, CYW, 2.6, WH, 0.9 * wa, fill=True)
        counter(c, 258, 268, 'messages', msgs, WH, wa, 'c')
        counter(c, WX, 268, 'witness: moves', sum(1 for s in LEAP_T if t >= s) if t >= 28.4 else 0, GOLD, wa * ss(18.4, 19.4, t), 'c')
    counter(c, CXW - 30, 268, 'carrier: steps in silence', min(27, max(0, n - 12)), CYAN, fade * ss(18.4, 19.4, t), 'c')
    # the ladder: stored maps, each the one below taken twice
    la = ss(28.4, 29.8, t) * fade
    if la > 0:
        seg(c, LX0, 118, LX0, 262, GOLD, 0.5 * la, 1.0); seg(c, LX1, 118, LX1, 262, GOLD, 0.5 * la, 1.0)
        text(c, 'the ladder: stored maps', (LX0 + LX1) / 2, 108, 9.5, SILVER, 0.8 * la, 'c', TFI)
        alt = win(t, 50.4, 59.8, 0.5)
        for j in range(5):
            y = 250 - 30 * j; app = ss(28.6 + 0.6 * j, 29.4 + 0.6 * j, t)
            used = any(t >= s and j == jj for s, jj in zip(LEAP_T, (4, 2, 0))) and not (51.0 <= t < 59.8) or any(t >= s and j == jj for s, jj in zip(BAD_T, (4, 2, 0))) and 51.0 <= t < 59.8
            col = VIOLET if (j == 2 and alt > 0.5) else GOLD
            seg(c, LX0, y, LX1, y, col, (1.0 if used else 0.45) * la * app, 2.4 if used else 1.2)
            text(c, '%d' % (1 << j), LX0 - 10, y + 4, 11, WH if used else SILVER, (1.0 if used else 0.7) * la * app, 'r', TFM)
            if j: text(c, 'twice the rung below', (LX0 + LX1) / 2, y + 15, 7.5, SILVER, 0.5 * la * app * (1 - ss(33.0, 34.0, t)), 'c', TFI)
            if j == 2 and alt > 0: text(c, 'altered', LX1 + 4, y - 6, 8.5, VIOLET, 0.95 * alt * la, 'r', TFI)
        text(c, 'steps', LX0 - 10, 110, 8.5, SILVER, 0.7 * la, 'r', TFI)
        text(c, '21 = 16 + 4 + 1', (LX0 + LX1) / 2, 282, 11.5, WH, 0.95 * la * ss(33.6, 35.0, t), 'c')
        text(c, 'built first: 4 compositions, 35 entries', (LX0 + LX1) / 2, 298, 8.5, SILVER, 0.8 * la * ss(41.8, 43.2, t), 'c', TFI)
    rp = win(t, 51.0, 59.8, 0.5); replay(c, rp * fade, 300, 62, 632, 306)
    f2 = win(t, 60.4, 70.0, 0.6)
    if f2 > 0: text(c, '21 steps and 27 steps: the same reading', CXW + 40, 300, 9.5, WH, 0.95 * f2 * fade * ss(64.6, 65.6, t), 'c', TFI)


if __name__ == '__main__': run(sys.modules[__name__])
