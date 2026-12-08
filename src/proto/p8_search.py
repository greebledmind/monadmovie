"""Motion study 8: a search made one side at a time, and a search pruned without loss (A22(b), A26(b)), on the toy instances of the
reconstruction file. Costs, bounds, the order of examination and every count are computed here; no candidate is ever removed from the picture."""
from lib import *
import io, contextlib, itertools, ext
with contextlib.redirect_stdout(io.StringIO()): ext.a22(); ext.a26()

NUM, TITLE, T_END = 8, 'split search and pruning', 94.0
STAND = 'A22(b), A26(b): proved in the paper · toy run here'
LIMIT = 'Toy instances. Holds when the cost is a sum of separate parts and the bound never overstates: A22(b), A26(b).'
# ---- part one: 8 x 8 pairs for one target
_d = ext.TOY22; DL, DR = _d['dL'][1], _d['dR'][1]
JOIN = [[3 * bin(_d['Lw'][r] ^ _d['Rw'][c]).count('1') // 4 for c in range(8)] for r in range(8)]
COST = [[DL[r] + DR[c] for c in range(8)] for r in range(8)]
assert min(min(row) for row in COST) == min(DL) + min(DR)          # the least sum is the sum of the two leasts
R0, C0 = DL.index(min(DL)), DR.index(min(DR))
COSTJ = [[COST[r][c] + JOIN[r][c] for c in range(8)] for r in range(8)]
BESTJ = min(min(row) for row in COSTJ); RJ, CJ = next((r, c) for r in range(8) for c in range(8) if COSTJ[r][c] == BESTJ)
assert COSTJ[R0][C0] > BESTJ                                        # with a joining cost the separate leasts miss
# ---- part two: four branches, a threshold, least possible remainders
_t = ext.TOY26; ALPH, D, TAU, SIG = _t['alph'], _t['d'], _t['tau'], _t['sig']
NL = math.prod(ALPH)
full = lambda b: sum(D[k][b[k]] for k in range(4))
EXH = {b for b in itertools.product(*[range(a) for a in ALPH]) if full(b) <= TAU}


def search(bound):
    ev, out = [], set()
    def go(pre, cost):
        k = len(pre)
        for s in range(ALPH[k]):
            c2 = cost + D[k][s]; ok_ = c2 + bound[k] <= TAU; ev.append((pre + (s,), c2, bound[k], ok_))
            if ok_:
                if k == 3: out.add(pre + (s,))
                else: go(pre + (s,), c2)
    go((), 0); return ev, out
EV, SURV = search(SIG)
assert SURV == EXH == _t['surv'] and len(EV) == _t['visited']       # pruning keeps exactly what exhaustive evaluation keeps
LOST = EXH - search([s + 2 for s in SIG])[1]
assert len(LOST) > 0
ev_time = lambda k: 50.0 if k == 0 else 55.2 + (k - 1) * 0.14

CAPS = [(1.5, 8.6, 'Eight candidates on one side, eight on the other: sixty-four pairs, each with a cost.'),
        (9.2, 15.0, 'Tried pair by pair, finding the cheapest takes sixty-four evaluations.'),
        (15.6, 24.6, 'Each cost is a sum of one part from each side: a table that is a sum of parts. The least of each side gives the least of all: sixteen parts settle sixty-four pairs.'),
        (25.2, 31.6, 'Every pair is still there. None had to be tried.'),
        (32.2, 40.6, 'Add a cost that depends on both sides together, and the two separate leasts miss the true least.'),
        (41.4, 48.6, 'Now four choices in a row: a tree with one path to each of %d candidates, and a threshold to pass.' % NL),
        (49.2, 54.6, 'Before finishing a candidate, weigh what it has cost against the least the rest could cost.'),
        (55.2, 68.0, 'A branch that cannot pass is set aside whole. %d partial candidates are examined; %d pass.' % (len(EV), len(SURV))),
        (68.6, 75.6, 'Evaluating all %d in full gives the same %d. Nothing was lost.' % (NL, len(EXH))),
        (76.2, 84.6, 'With a bound that overstates what remains, %d candidates that should pass are thrown away.' % len(LOST)),
        (85.2, 92.2, 'A cost that is a sum of separate parts can be searched one part at a time, and a bound that never overstates loses no answer.')]
STAGES = [(0, 'Encounter: pairs and their costs'), (9.2, 'Pair by pair'), (15.6, 'Realization: the table parts into two strips'), (25.2, 'What fell, what stayed'),
          (32.2, 'Failure: a cost that joins the sides'), (41.4, 'Encounter: a search in four stages'), (49.2, 'A weighing'), (55.2, 'Realization: branches set aside'),
          (68.6, 'Verification: every candidate in full'), (76.2, 'Failure: a bound that overstates'), (85.2, 'Formalization')]
GX0, GY0, CELL = 74.0, 96.0, 23.0
TX0, TXW, LY = 40.0, 560.0, (96.0, 132.0, 168.0, 204.0, 240.0)


def leaf_index(b):
    i = 0
    for k in range(len(b)): i = i * ALPH[k] + b[k]
    return i


def node_xy(b):
    k = len(b); span = NL // math.prod(ALPH[:k]) if k else NL
    return TX0 + TXW * (leaf_index(b) * span + span / 2.0) / NL, LY[k]


NODES = [b for k in range(5) for b in itertools.product(*[range(a) for a in ALPH[:k]])]


def part1(c, t, a):
    join = ss(32.4, 34.0, t); table = COSTJ if join > 0.5 else COST
    nb = int(64 * min(1.0, max(0.0, (t - 3.0) / 5.0))); ns = int(16 * min(1.0, max(0.0, (t - 16.4) / 3.2)))
    best = BESTJ if join > 0.5 else min(DL) + min(DR)
    for r in range(8):
        for q in range(8):
            x, y = GX0 + CELL * q, GY0 + CELL * r; done = r * 8 + q < nb
            gold = done and table[r][q] == best and t > 8.2
            rect(c, x + 1, y + 1, x + CELL - 1, y + CELL - 1, GOLD if gold else SILVER, (0.9 if gold else 0.28) * a, 1.2 if gold else 0.7, r=2)
            if done: text(c, str(table[r][q]), x + CELL / 2, y + CELL / 2 + 3.5, 8.5, GOLD if gold else (VIOLET if join > 0.5 else WH), (1.0 if gold else 0.6) * a, 'c', TFM)
    sa = ss(15.6, 16.4, t) * a
    for i in range(8):                                               # the two strips: one part for each side
        on_l, on_r = i < ns, 8 + i < ns
        for (x, y, v, on, least) in ((GX0 - 30, GY0 + CELL * i, DL[i], on_l, DL[i] == min(DL)), (GX0 + CELL * i, GY0 - 28, DR[i], on_r, DR[i] == min(DR))):
            g = on and least and t > 19.8
            rect(c, x + 1, y + 1, x + CELL - 1, y + CELL - 1, GOLD if g else CYAN, (0.95 if g else 0.4) * sa, 1.3 if g else 0.8, r=2)
            if on: text(c, str(v), x + CELL / 2, y + CELL / 2 + 3.5, 8.5, GOLD if g else CYAN, sa, 'c', TFM)
    if sa > 0 and t > 20.4 and join < 0.5:                           # the two leasts meet on the least of the table
        f = ss(20.4, 21.6, t)
        seg(c, GX0 - 6, GY0 + CELL * (R0 + 0.5), GX0 - 6 + (CELL * (C0 + 0.5) + 6) * f, GY0 + CELL * (R0 + 0.5), GOLD, 0.6 * sa, 1.0, (3, 3))
        seg(c, GX0 + CELL * (C0 + 0.5), GY0 - 5, GX0 + CELL * (C0 + 0.5), GY0 - 5 + (CELL * (R0 + 0.5) + 5) * f, GOLD, 0.6 * sa, 1.0, (3, 3))
    if join > 0.5:
        for (r, q, col, lab) in ((R0, C0, WH, 'where the separate leasts point: %d' % COSTJ[R0][C0]), (RJ, CJ, GOLD, 'the true least: %d' % BESTJ)):
            x, y = GX0 + CELL * q, GY0 + CELL * r; rect(c, x - 1, y - 1, x + CELL + 1, y + CELL + 1, col, a, 1.6, r=3)
        text(c, 'a joining cost, added to every pair', 300, 226, 9.5, VIOLET, 0.95 * a, 'l', TFI)
        text(c, 'where the separate leasts point: %d' % COSTJ[R0][C0], 300, 246, 10.5, WH, 0.95 * a * ss(35.0, 36.0, t), 'l')
        text(c, 'the true least: %d' % BESTJ, 300, 264, 10.5, GOLD, 0.95 * a * ss(36.4, 37.4, t), 'l')
    counter(c, 300, 104, 'pairs: the candidates', 64, WH, a)
    counter(c, 300, 144, 'costs evaluated, pair by pair', nb, WH, a)
    counter(c, 300, 184, 'costs evaluated, one side at a time', ns, CYAN, sa)
    text(c, 'left', GX0 - 19, GY0 - 6, 8.5, CYAN, 0.8 * sa, 'c', TFI); text(c, 'right', GX0 + CELL * 8 + 16, GY0 - 14, 8.5, CYAN, 0.8 * sa, 'c', TFI)


def part2(c, t, a):
    ne = sum(1 for k in range(len(EV)) if t >= ev_time(k)); aside, passed, seen = set(), set(), set()
    for (b, c2, bd, ok_) in EV[:ne]:
        seen.add(b)
        if not ok_: aside.add(b)
        elif len(b) == 4: passed.add(b)
    is_aside = lambda b: any(b[:k] in aside for k in range(1, len(b) + 1))
    sweep = int(NL * min(1.0, max(0.0, (t - 69.4) / 4.6))); lost_a = ss(78.0, 79.2, t)
    for b in NODES:                                                  # every candidate stays drawn; set-aside branches become ghosts
        if not b: continue
        (x, y), (px, py) = node_xy(b), node_xy(b[:-1]); gh = is_aside(b)
        seg(c, px, py, x, y, SILVER, (0.10 if gh else 0.3) * a, 0.6)
    for b in NODES:
        x, y = node_xy(b); k = len(b); gh = is_aside(b); r = (3.2, 3.0, 2.2, 1.5, 1.2)[k]
        if k == 4 and (b in passed or (leaf_index(b) < sweep and b in EXH)): circ(c, x, y, 2.2, GOLD, a, fill=True)
        elif b in aside: circ(c, x, y, r + 0.8 if k < 4 else 1.5, WH, (0.85 if k < 4 else 0.55) * a, 1.0 if k < 4 else 0.7)
        else: circ(c, x, y, r, CYAN if b in seen else SILVER, (0.16 if gh else (0.9 if b in seen else 0.45)) * a, fill=True)
        if k == 4 and b in LOST and lost_a > 0: circ(c, x, y, 5.0, WH, 0.95 * lost_a * a, 1.2)
    if 0 < sweep < NL: xs = TX0 + TXW * (sweep + 0.5) / NL; seg(c, xs, LY[4] - 8, xs, LY[4] + 8, WH, 0.9 * a, 1.0)
    # the weighing of the candidate now examined
    if ne and t < 68.4:
        b, c2, bd, ok_ = EV[ne - 1]; u = 11.0; gx, gy = 44.0, 74.0
        seg(c, gx, gy, gx + u * c2, gy, CYAN, a, 5.0); seg(c, gx + u * c2, gy, gx + u * (c2 + bd), gy, SILVER, 0.8 * a, 5.0, (2, 4))
        seg(c, gx + u * TAU, gy - 9, gx + u * TAU, gy + 9, VIOLET, a, 1.4); text(c, 'threshold %d' % TAU, gx + u * TAU, gy - 13, 8.5, VIOLET, 0.95 * a, 'c', TFI)
        text(c, 'cost so far %d  +  least the rest could cost %d' % (c2, bd), gx + 250, gy + 3, 9.5, WH, 0.9 * a, 'l', TFI)
        text(c, 'can still pass' if ok_ else 'cannot pass: set aside', gx + 250, gy + 17, 9.5, CYAN if ok_ else WH, 0.95 * a, 'l', TFI)
        x, y = node_xy(b); circ(c, x, y, 6.5, WH, 0.9 * a, 1.1)
    counter(c, 60, 262, 'candidates', NL, WH, a, 'c'); counter(c, 210, 262, 'partial candidates examined', ne, CYAN, a, 'c')
    counter(c, 360, 262, 'pass', len(passed), GOLD, a, 'c')
    if t >= 69.0: counter(c, 470, 262, 'evaluated in full', sweep if t < 76.0 else NL, WH, a * ss(69.0, 69.8, t), 'c')
    if lost_a > 0: counter(c, 580, 262, 'lost', len(LOST), WH, a * lost_a, 'c'); text(c, 'the bound raised by 2', 580, 294, 8.5, VIOLET, 0.9 * lost_a * a, 'c', TFI)


def content(c, t, fade, emb):
    k = ss(40.6, 41.6, t)
    if k < 1: part1(c, t, fade * (1 - k))
    if k > 0: part2(c, t, fade * k)


if __name__ == '__main__': run(sys.modules[__name__])
