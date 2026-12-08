"""Motion study 9: one space shared without overlap, and one record whatever the order (A23(a), A24(a)), on toy runs.
The ledger is the reconstruction file's; coverage is recomputed after every operation; the records are computed from the deliveries drawn."""
from lib import *
import copy, ext

NUM, TITLE, T_END = 9, 'shared space and one record', 88.0
STAND = 'A23(a), A24(a): proved in the paper · toy run here'
LIMIT = 'Toy runs. Every event must arrive: agreement is eventual. Names are assumed not to collide: A23(a), A24(a).'
# ---- part one: the ledger of shares
OPS = [('split', (0, 0)), ('split', (1, 0)), ('take', (2, 0), 'A'), ('split', (2, 1)), ('take', (3, 2), 'B'), ('take', (1, 1), 'C'),
       ('release', (2, 0)), ('release', (3, 2)), ('rejoin', (3, 2), (3, 3)), ('rejoin', (2, 0), (2, 1))]
OP_T = [12.5 + 2.0 * k for k in range(len(OPS))]
_L = ext.Ledger(5); _own = {}; SNAP = [(list(_L.free), dict(_own), _L.cover().tolist(), ())]
for op in OPS:
    if op[0] == 'split': _L.split(op[1]); hot = ((op[1][0] + 1, 2 * op[1][1]), (op[1][0] + 1, 2 * op[1][1] + 1))
    elif op[0] == 'take': _L.allocate(op[1]); _own[op[1]] = op[2]; hot = (op[1],)
    elif op[0] == 'release': _L.release(op[1]); del _own[op[1]]; hot = (op[1],)
    else: _L.merge(op[1], op[2]); hot = ((op[1][0] - 1, op[1][1] >> 1),)
    assert (_L.cover() == 1).all()                                  # each state in exactly one cell, after every operation
    SNAP.append((list(_L.free), dict(_own), _L.cover().tolist(), hot))
_B = ext.Ledger(3); _B.split((0, 0)); _B.split((1, 0)); _B.split((1, 1)); BAD0 = (list(_B.free), {}, _B.cover().tolist(), ())
_B.merge((2, 1), (2, 2), check=False); BAD1 = (list(_B.free), {}, _B.cover().tolist(), ((1, 0),))
assert BAD1[2] == [2, 2, 1, 1, 0, 0, 1, 1]
# ---- part two: twelve events, four observers
_rng = np.random.default_rng(9); NREP = (2, 3, 4, 3); ARR = []
for o in range(4):
    seq = [int(x) for x in _rng.permutation(12)]
    for _ in range(NREP[o]): seq.insert(int(_rng.integers(1, len(seq) + 1)), seq[int(_rng.integers(0, len(seq)))])
    ARR.append(seq)
ARR_T = [[56.8 + 9.6 * k / (len(s) - 1) for k in range(len(s))] for s in ARR]
NAMES = [ext.root(sorted(set(s)), 3).hex() for s in ARR]
assert len({frozenset(s) for s in ARR}) == 1 and len(set(NAMES)) == 1          # one record, one name
assert len({tuple(s[:12]) for s in ARR}) == 4 and [len(s) for s in ARR] != [12] * 4   # as lists they differ; as counts, repeats inflate

CAPS = [(1.5, 6.8, 'One space of thirty-two states. Many will hold parts of it.'),
        (7.4, 12.0, 'Parts will be taken, released and rejoined. Nothing may be counted twice, and nothing left out.'),
        (12.6, 22.2, 'Cells divide only by halves, as each mark halved the space. Each part takes its holder’s mark, and free space stays on the books.'),
        (22.8, 33.6, 'Parts are released, and the two halves of one cell rejoin. Through every change each state lies in exactly one cell.'),
        (34.4, 43.6, 'Join two neighbours that are not halves of one cell: some states are now held twice, and others by no one.'),
        (46.2, 51.6, 'Twelve events reach four observers in different orders, some more than once.'),
        (52.2, 56.2, 'Each observer keeps its own record of what arrives.'),
        (56.8, 67.6, 'Each keeps a set: a new event takes its place, and a repeat meets itself. All four end with one record, and one name for it.'),
        (68.4, 77.6, 'Kept as a list in order of arrival, the records differ. Kept as a count, repeats are counted again.'),
        (78.4, 86.2, 'Shares that cover a space exactly, and a merge that ignores order and repeats: many holders, one account.')]
STAGES = [(0, 'Encounter: one space'), (7.4, 'The condition'), (12.6, 'Realization: partitioning by halves'), (22.8, 'Release and rejoin'), (34.4, 'Failure: an invalid merge'),
          (46.2, 'Encounter: events in different orders'), (52.2, 'Four records'), (56.8, 'Realization: a merge that ignores order'), (68.4, 'Failure: a list, a count'), (78.4, 'Formalization')]
X0, XW, BY0, BY1 = 64.0, 512.0, 104.0, 136.0


def ledger(c, snap, D, a, flash=0.0):
    free, own, cover, hot = snap; u = XW / (1 << D)
    span = lambda cell: (X0 + u * cell[1] * (1 << (D - cell[0])), X0 + u * (cell[1] + 1) * (1 << (D - cell[0])))
    cells = [(cell, None) for cell in free] + [(cell, o) for cell, o in own.items()]
    for cell, o in sorted(cells, key=lambda z: -z[0][0]):
        xa, xb = span(cell); over = any(k != cell and span(k)[0] < xb and span(k)[1] > xa for k, _ in cells); dy = 9 if (over and cell in hot) else 0
        if o: rect(c, xa + 2, BY0 + 2, xb - 2, BY1 - 2, CYAN, 0.45 * a, fill=True); text(c, o, (xa + xb) / 2, BY1 - 10, 12, WH, a, 'c')
        col = WH if (over and cell in hot) else (CYAN if o else SILVER)
        rect(c, xa + 1, BY0 + 1 + dy, xb - 1, BY1 - 1 + dy, col, (0.95 if o or dy else 0.55) * a, 1.3 if o or dy else 0.9, r=2)
        if cell in hot and flash > 0: rect(c, xa - 2, BY0 - 2 + dy, xb + 2, BY1 + 2 + dy, WH, 0.9 * flash * a, 1.4, r=3)
    for i, n in enumerate(cover):                                    # how many cells hold each state
        x = X0 + u * (i + 0.5)
        if n == 1: seg(c, x, 162, x, 156, GOLD, 0.9 * a, 2.0)
        elif n == 0: circ(c, x, 159, 3.2, WH, 0.95 * a, 1.1)
        else: seg(c, x, 162, x, 146, WH, 0.95 * a, 2.6)
    text(c, 'cells holding each state', X0, 180, 9, SILVER, 0.75 * a, 'l', TFI)
    counter(c, 110, 206, 'states', len(cover), WH, a, 'c'); counter(c, 300, 206, 'held by exactly one cell', sum(1 for n in cover if n == 1), GOLD, a, 'c')
    counter(c, 490, 206, 'cells on the books', len(cells), WH, a, 'c')


def part1(c, t, a):
    if t < 34.0:
        k = sum(1 for s in OP_T if t >= s); fl = win(t, OP_T[k - 1], OP_T[k - 1] + 1.3, 0.3) if k else 0.0
        xfade(c, ss(OP_T[k - 1], OP_T[k - 1] + 0.5, t) if k else 1.0, lambda: ledger(c, SNAP[max(0, k - 1)], 5, a), lambda: ledger(c, SNAP[k], 5, a, fl))      # an operation is a half-second change, not a cut; cells it leaves alone do not flicker
        if k and t < OP_T[k - 1] + 1.9:
            op = OPS[k - 1]; words = ('taken by ' + op[2]) if op[0] == 'take' else {'split': 'divide by halves', 'release': 'released', 'rejoin': 'two halves rejoin'}[op[0]]
            text(c, words, CX, 86, 10.5, WH, 0.95 * a * win(t, OP_T[k - 1], OP_T[k - 1] + 1.9, 0.3), 'c', TFI)
    else:
        f = win(t, 34.0, 46.0, 0.6); m = ss(37.6, 38.1, t)
        def small():                                                 # the smaller ledger, and the invalid merge made on it
            replay(c, f * a, 40, 64, 600, 236)
            xfade(c, m, lambda: ledger(c, BAD0, 3, a * f), lambda: ledger(c, BAD1, 3, a * f, win(t, 37.6, 39.4, 0.3)))
            text(c, 'a smaller ledger: eight states in four cells', CX, 86, 10.5, WH, 0.95 * a * f * (1 - ss(37.6, 37.85, t)), 'c', TFI)
            text(c, 'two neighbours joined that are not halves of one cell', CX, 86, 10.5, WH, 0.95 * a * f * ss(37.85, 38.1, t), 'c', TFI)
        xfade(c, ss(34.0, 34.6, t), lambda: ledger(c, SNAP[-1], 5, a), small)      # the large ledger gives way to it


def part2(c, t, a):
    listed = ss(68.4, 69.8, t) * (1 - ss(77.8, 78.6, t))
    text(c, 'record', 356, 78, 9.5, SILVER, 0.8 * a, 'c', TFI); text(c, 'name' if listed < 0.5 else 'count', 566, 78, 9.5, SILVER, 0.8 * a, 'c', TFI)
    for o in range(4):
        y = 104 + 40 * o; got = [e for e, s in zip(ARR[o], ARR_T[o]) if t >= s + 0.5]
        text(c, 'observer %d' % (o + 1), 24, y + 4, 9.5, SILVER, 0.85 * a, 'l', TFI)
        for i in range(12):
            x = 213 + 26 * i
            if listed < 0.5:                                         # kept as a set: slot i holds event i, once
                on = i in got; rect(c, x - 10, y - 10, x + 10, y + 10, GOLD if on else SILVER, (0.9 if on else 0.3) * a * (1 - 2 * listed), 1.1 if on else 0.7, r=3)
                if on: text(c, str(i + 1), x, y + 4, 9.5, GOLD, a * (1 - 2 * listed), 'c', TFM)
            else:                                                    # kept as a list: slot i holds the i-th arrival
                e = ARR[o][i]; same = all(ARR[q][i] == e for q in range(4))
                rect(c, x - 10, y - 10, x + 10, y + 10, SILVER if same else WH, (0.4 if same else 0.9) * a * (2 * listed - 1), 0.9, r=3)
                text(c, str(e + 1), x, y + 4, 9.5, WH, a * (2 * listed - 1), 'c', TFM)
        for e, s in zip(ARR[o], ARR_T[o]):                           # an event arriving; a repeat meets itself
            f = (t - s) / 0.5
            if 0 <= f < 1: x = 100 + (213 + 26 * e - 100) * ss(0, 1, f); circ(c, x, y, 4.0, CYAN, 0.95 * a, fill=True)
            elif 1 <= f < 2.2 and e in [q for q, sq in zip(ARR[o], ARR_T[o]) if sq < s]: circ(c, 213 + 26 * e, y, 10 + 6 * (f - 1), WH, 0.8 * (2.2 - f) / 1.2 * a, 1.1)
        if listed < 0.5:
            text(c, NAMES[o] if len(set(got)) == 12 else '· · ·', 566, y + 4, 11, GOLD, a * (1 - 2 * listed), 'c', TFM)
        else:
            text(c, str(len(ARR[o])), 566, y + 4, 12, WH, a * (2 * listed - 1), 'c', TFM)
    if listed >= 0.5: text(c, 'twelve events happened', 566, 268, 9, SILVER, 0.85 * a * (2 * listed - 1), 'c', TFI)
    text(c, 'arriving', 100, 78, 9.5, SILVER, 0.7 * a, 'c', TFI)


def content(c, t, fade, emb):
    k = ss(44.6, 46.0, t)
    if k < 1: part1(c, t, fade * (1 - k))
    if k > 0: part2(c, t, fade * k)


if __name__ == '__main__': run(sys.modules[__name__])
