"""A20 to A26 of Aquarius 2.2.0 rebuilt as the smallest executable examples, each with a failing case.
These are this production's reconstructions at toy scale, made from the paper's statements. They are not the
paper's scripts, they do not reach the paper's sizes, and they establish nothing the paper does not state.
Run: python3 ext.py"""
import hashlib, itertools, math, sys
import numpy as np

res = []
def ok(name, cond, note=''):
    res.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name + ('  | ' + note if note else ''))

pop = lambda x: bin(x).count('1')

# ================================================================ A20: interior and boundary
def mirror_split(a, b):                      # (a): even drive and odd torsion under the mirror (a, b) -> (b, a)
    return ((a + b) / 2, (a + b) / 2), ((a - b) / 2, (b - a) / 2)

def root(leaves, nbytes=32):                 # (c): a commitment to a list of leaves (a hash, truncated to nbytes)
    h = hashlib.sha256()
    for x in leaves: h.update(repr(x).encode() + b'|')
    return h.digest()[:nbytes]

def a20():
    rng = np.random.default_rng(1)
    good = True
    for a, b in rng.normal(size=(50, 2)):
        ev, od = mirror_split(a, b)
        good &= np.allclose(np.add(ev, od), (a, b)) and np.isclose(a * a + b * b, sum(x * x for x in ev + od)) and np.allclose(od[::-1], np.negative(od))
    ok('A20(a) every state is one even part plus one odd part, and the energy splits between them', good)
    # (b) interior steps that are bijections compose to a bijection; a boundary reading is many-to-one
    S = list(range(12)); f1 = lambda s: (s + 5) % 12; f2 = lambda s: (7 * s) % 12; f3 = lambda s: 11 - s
    F = lambda s: f3(f2(f1(s))); inv = {F(s): s for s in S}
    speech = lambda s: s % 3                 # what crosses the boundary
    ok('A20(b) three interior steps that lose nothing compose to one that loses nothing; the boundary reading is 12 states to 3',
       len(inv) == 12 and all(inv[F(s)] == s for s in S) and len({speech(s) for s in S}) == 3)
    # (c) additive overlays undo exactly; a commitment detects a changed leaf, given no collision
    W0 = rng.integers(0, 1000, size=16); deltas = [rng.integers(-50, 50, size=16) for _ in range(5)]
    Wt = W0 + sum(deltas)
    ok('A20(c) five additive overlays are removed exactly and the base is recovered', np.array_equal(Wt - sum(deltas), W0))
    leaves = list(W0); tam = list(W0); tam[3] += 1
    ok('A20(c) a full-length commitment changes when one leaf changes', root(leaves) != root(tam))
    seen = {}; coll = None
    for i in range(5000):                    # counterexample: a commitment cut to one byte must collide
        r = root([i], 1)
        if r in seen: coll = (seen[r], i); break
        seen[r] = i
    ok('counterexample: a commitment cut to 8 bits gives two different records one name, so tamper evidence is an assumption about the hash, not a theorem',
       coll is not None, 'records %s and %s share a name' % coll)
    # (d) two carriers that share a kept state and rule give the same answers at every depth
    out1 = lambda x, k: ((x + k) % 12) % 3           # carrier one: a dial of twelve read in threes
    out2 = lambda x, k: ((x + 4 * k) % 6) % 3        # carrier two: a dial of six stepped by four, read in threes
    ok('A20(d), A18(c) two different carriers with one kept state and rule agree for every input and depth', all(out1(x, k) == out2(x, k) for x in range(3) for k in range(40)))
    out3 = lambda x, k: int(((x + k) % 12) >= 6)     # a carrier read as upper or lower: no shared rule
    ok('counterexample: a carrier whose reading has no rule of its own does not agree', any(out3(x, k) != out1(x, k) % 2 for x in range(3) for k in range(12)))

# ================================================================ A21: a witness that keeps only the kept state
def a21():
    NG, NQ = 35, 7
    F = lambda g: (3 * g + 1) % NG; pi = lambda g: g % NQ
    Fbar = [(3 * r + 1) % NQ for r in range(NQ)]
    ok('A21 uses A0(a): the kept state of this carrier has a rule', all(pi(F(g)) == Fbar[pi(g)] for g in range(NG)))
    J = 10; L = [Fbar]; built = 0
    for j in range(J): L.append([L[-1][L[-1][r]] for r in range(NQ)]); built += NQ      # L_{j+1} = L_j after L_j
    def corotate(r, n, lad=L):
        steps = 0
        for j in range(n.bit_length()):
            if n >> j & 1: r = lad[j][r]; steps += 1
        return r, steps
    good = True; worst = 0
    for g0 in range(NG):
        g = g0
        for n in range(0, 600):
            r, steps = corotate(pi(g0), n)
            good &= (r == pi(g)) and steps == pop(n) and 2 ** pop(n) <= n + 1
            worst = max(worst, steps); g = F(g)
    ok('A21(a) the witness crosses n quiet steps in as many moves as n has binary ones, and lands on the kept state of the carrier', good,
       'up to 599 steps: at most %d moves. The carrier still takes every step itself' % worst)
    ok('resources recorded: ladder of %d maps, %d table entries stored, %d compositions to build it' % (J + 1, (J + 1) * NQ, built), True,
       'the saving is in moves and messages; building and storing the ladder is a cost the count of moves does not show')
    # counterexample 1: a reading with no rule of its own cannot be transported
    piB = lambda g: int(g >= 18)
    ok('counterexample: read as upper or lower, two states with one reading have different futures, so no witness can follow',
       any(piB(a) == piB(b) and piB(F(a)) != piB(F(b)) for a in range(NG) for b in range(NG)))
    # counterexample 2: a ladder that breaks the doubling law
    bad = [list(x) for x in L]; bad[3] = [(r + 1) % NQ for r in bad[3]]
    ok('counterexample: with one rung of the ladder wrong, the witness disagrees with the carrier',
       any(corotate(pi(0), n, bad)[0] != corotate(pi(0), n)[0] for n in range(64)))
    # counterexample 3: a kept state that repeats cannot tell two silences apart
    per = next(p for p in range(1, 50) if all(corotate(r, p)[0] == r for r in range(NQ)))
    ok('counterexample: the kept state repeats after %d steps, so silences of n and n + %d leave the same state; a tick count has to be carried too' % (per, per),
       corotate(2, 5)[0] == corotate(2, 5 + per)[0])

# ================================================================ A22: steps that lose nothing; a search made one side at a time
def turn(s, k, bits=4, inverse=False):
    M = (1 << bits) - 1; rol = lambda x, r: ((x << r) | (x >> (bits - r))) & M if r % bits else x; ror = lambda x, r: rol(x, bits - (r % bits)) if r % bits else x
    a, b, c, d = s
    if not inverse:
        for k1, k2 in ((k[0], k[1]), (k[2], k[3])):
            a = (a + b) & M; d ^= a; d = rol(d, k1); c = (c + d) & M; b ^= c; b = rol(b, k2)
    else:
        for k1, k2 in ((k[2], k[3]), (k[0], k[1])):
            b = ror(b, k2); b ^= c; c = (c - d) & M; d = ror(d, k1); d ^= a; a = (a - b) & M
    return (a, b, c, d)

def a22():
    k = (1, 3, 2, 1); states = list(itertools.product(range(16), repeat=4))
    img = {turn(s, k) for s in states}
    ok('A22(a) one register turn on four 4-bit words is a bijection of all 65,536 states, with an explicit inverse', len(img) == len(states) and all(turn(turn(s, k), k, inverse=True) == s for s in states[::97]))
    s = (3, 9, 12, 5); t = turn(s, k); fresh = 0 ^ t[0]; back = turn(t, k, inverse=True)
    ok('A22(a) compute, copy one word into a fresh register, undo: the register is as it began and the copy remains', back == s and fresh == t[0])
    ok('A22(a) the paper\'s counts: eight particles of 56 bits and one trit each hold between 2^460 and 2^461 states', 2 ** 460 < 2 ** 448 * 3 ** 8 < 2 ** 461)
    rng = np.random.default_rng(5); n, R, C, B = 16, 8, 8, 4
    Lw = [int(x) for x in rng.integers(0, 1 << n, size=R)]; Rw = [int(x) for x in rng.integers(0, 1 << n, size=C)]; P = [int(x) for x in rng.integers(0, 1 << n, size=B)]
    dL = [[pop(l ^ p) for l in Lw] for p in P]; dR = [[pop(r ^ p) for r in Rw] for p in P]
    joint = [min(dL[v][r] + dR[v][c] for r in range(R) for c in range(C)) for v in range(B)]
    globals()['TOY22'] = dict(dL=dL, dR=dR, Lw=Lw, Rw=Rw, P=P)
    fact = [min(dL[v]) + min(dR[v]) for v in range(B)]
    ok('A22(b) the least sum over pairs is the sum of the two leasts', joint == fact,
       '%d candidate pairs settled by %d distances: every candidate still exists, only the evaluations change' % (R * C * B, (R + C) * B))
    # counterexample: an interaction between the two sides destroys the split
    lam = 3; found = None
    for v in range(B):
        cost = lambda r, c: dL[v][r] + dR[v][c] + lam * pop(Lw[r] ^ Rw[c]) // 4
        best = min(cost(r, c) for r in range(R) for c in range(C)); r0, c0 = int(np.argmin(dL[v])), int(np.argmin(dR[v]))
        if cost(r0, c0) > best: found = (v, cost(r0, c0), best); break
    ok('counterexample: add a cost that depends on both sides together and the two separate leasts no longer give the least', found is not None,
       '' if found is None else 'target %d: separate choices cost %d, the true least is %d' % found)

# ================================================================ A23: dividing one space; phases that cancel
class Ledger:
    def __init__(self, D): self.D = D; self.free = [(0, 0)]; self.used = []
    def span(self, cell): d, i = cell; w = 1 << (self.D - d); return i * w, (i + 1) * w
    def split(self, cell): self.free.remove(cell); d, i = cell; self.free += [(d + 1, 2 * i), (d + 1, 2 * i + 1)]
    def allocate(self, cell): self.free.remove(cell); self.used.append(cell)
    def release(self, cell): self.used.remove(cell); self.free.append(cell)
    def merge(self, x, y, check=True):
        if check and not (x[0] == y[0] and x[1] ^ 1 == y[1]): raise ValueError('not buddies')
        self.free.remove(x); self.free.remove(y); self.free.append((x[0] - 1, x[1] >> 1))
    def cover(self):
        cnt = np.zeros(1 << self.D, int)
        for cell in self.free + self.used: a, b = self.span(cell); cnt[a:b] += 1
        return cnt

def a23():
    rng = np.random.default_rng(2); Lg = Ledger(6); good = True
    for _ in range(400):
        mv = rng.integers(4)
        if mv == 0 and Lg.free:
            c = Lg.free[rng.integers(len(Lg.free))]
            if c[0] < Lg.D: Lg.split(c)
        elif mv == 1 and Lg.free: Lg.allocate(Lg.free[rng.integers(len(Lg.free))])
        elif mv == 2 and Lg.used: Lg.release(Lg.used[rng.integers(len(Lg.used))])
        elif mv == 3:
            pairs = [(x, y) for x in Lg.free for y in Lg.free if x[0] == y[0] and x[1] ^ 1 == y[1] and x[1] < y[1]]
            if pairs: Lg.merge(*pairs[rng.integers(len(pairs))])
        good &= bool((Lg.cover() == 1).all())
    ok('A23(a) through 400 random splits, allocations, releases and merges every state lies in exactly one cell', good, '%d cells held, %d free at the end' % (len(Lg.used), len(Lg.free)))
    L2 = Ledger(3); L2.split((0, 0)); L2.split((1, 0)); L2.split((1, 1)); L2.merge((2, 1), (2, 2), check=False)
    c = L2.cover()
    ok('counterexample: merging two neighbours that are not buddies leaves some states covered twice and others not at all', (c == 2).any() and (c == 0).any(), 'coverage %s' % c.tolist())
    N = 12; th = 2 * np.pi * np.arange(N) / N
    S = [abs(np.exp(1j * m * th).sum()) for m in range(1, 25)]
    ok('A23(b) twelve evenly placed phases cancel every harmonic except multiples of twelve', all((abs(s - N) < 1e-9) if m % N == 0 else s < 1e-9 for m, s in zip(range(1, 25), S)))
    ok('A23(b) the mirror lens pairs each phase with its conjugate: each pair sums to a real number', all(abs((np.exp(1j * 5 * t) + np.exp(-1j * 5 * t)).imag) < 1e-12 for t in th))
    sig, m = 0.05, 5; sim = np.mean([abs(np.exp(1j * m * (th + rng.normal(0, sig, N))).sum()) ** 2 for _ in range(40000)])
    exact = N + (0 - N) * math.exp(-m * m * sig * sig)
    ok('A23(b) with independent jitter the cancelled harmonic leaks, on average, as the formula says', abs(sim / exact - 1) < 0.05, 'simulated %.4f, formula %.4f, first-order N m^2 sigma^2 = %.4f' % (sim, exact, N * m * m * sig * sig))

# ================================================================ A24: one record whatever the order; nothing lost in the accounts
def epoch(P, c, V, b, w, U):                 # (58)
    tot = sum(w); q = [((b + V) * wi) // tot if tot else 0 for wi in w]
    p = [(ci + qi) // U for ci, qi in zip(c, q)]
    return [Pi + pi for Pi, pi in zip(P, p)], [(ci + qi) % U for ci, qi in zip(c, q)], b + V - sum(q)

def a24():
    rng = np.random.default_rng(3); events = ['e%d' % i for i in range(12)]
    def deliver(merge, start):
        order = list(rng.permutation(events)) + list(rng.choice(events, 6)); s = start
        while order:
            k = int(rng.integers(1, 4)); s = merge(s, order[:k]); order = order[k:]
        return s
    sets = [deliver(lambda s, B: s | set(B), frozenset()) for _ in range(20)]
    ok('A24(a) twenty observers hear the same twelve events in different orders, batches and with repeats, and end with one record', len(set(sets)) == 1 and len({root(sorted(s)) for s in sets}) == 1)
    lists = [tuple(deliver(lambda s, B: s + list(B), [])) for _ in range(20)]
    ok('counterexample: if the record is a list that appends, the observers end with different records', len(set(lists)) > 1)
    sums = [deliver(lambda s, B: s + len(B), 0) for _ in range(20)]
    ok('counterexample: if the record is a running count, a repeated event is counted twice', any(x != 12 for x in sums))
    part = deliver(lambda s, B: s | set(B), frozenset()) - {'e7'}
    ok('counterexample: an observer who never receives one event never converges; agreement is eventual, not instant', part != sets[0])
    U = 16; P, c, V = [0, 0, 0], [0, 0, 0], 0; good = True; total = 0
    for _ in range(300):
        b = int(rng.integers(0, 200)); w = [int(x) for x in rng.integers(0, 9, size=3)]
        before = U * sum(P) + sum(c) + V; P, c, V = epoch(P, c, V, b, w, U); total += b
        good &= (U * sum(P) + sum(c) + V == before + b) and all(ci < U for ci in c) and (V < 3 or sum(w) == 0)
    ok('A24(b) over 300 epochs with any budgets and weights the value held rises by exactly the budgets; no fraction is lost', good and U * sum(P) + sum(c) + V == total)
    P2 = [0, 0, 0]; lost = 0
    for _ in range(300):
        b = int(rng.integers(0, 200)); w = [1, 1, 1]
        for i in range(3): P2[i] += (b * w[i] // 3) // U
        lost += b - U * sum((b * w[i] // 3) // U for i in range(3))
    ok('counterexample: paying only whole units and keeping no carry loses value every epoch', lost > 0, '%d sub-units lost in 300 epochs' % lost)

# ================================================================ A25: when cooperation pays, in the paper's model
def a25():
    uS = lambda rho, f, s, t, e: ((1 - f) * (1 - s) * rho - t) / e - 1
    uR = lambda rho, sR, v, e: ((1 - sR) * rho + v) / e - 1
    rng = np.random.default_rng(4); good = True
    for _ in range(2000):
        rho, f, s, sR, t, v, e = rng.uniform(0.1, 3), rng.uniform(0, .5), rng.uniform(0, .5), rng.uniform(0, 1), rng.uniform(0, .3), rng.uniform(0, .3), rng.uniform(0.2, 3)
        diff = uR(rho, sR, v, e) - uS(rho, f, s, t, e)
        good &= abs(diff - (rho * (f + s - f * s - sR) + v + t) / e) < 1e-12
        if sR < f + s - f * s: good &= diff > 0
    ok('A25(a) the gain from joining equals the stated expression, and is positive whenever the ring wastes less than standing alone', good)
    d1 = uR(1.0, 0.6, 0.0, 1.0) - uS(1.0, 0.1, 0.1, 0.0, 1.0)
    d2 = uR(1.0, 0.25, 0.2, 1.0) - uS(1.0, 0.1, 0.1, 0.0, 1.0)
    ok('counterexample: when the ring wastes more and pays nothing for verification, standing alone is better', d1 < 0, 'gain %.3f' % d1)
    ok('the stated condition is sufficient, not necessary: it can fail and joining still pay, through verification income', 0.25 > 0.1 + 0.1 - 0.01 and d2 > 0, 'gain %.3f' % d2)
    ok('noted: in this model a device\'s return does not depend on what the others choose, and the paper records no value for the fee, the stale fractions or the reward', True)

# ================================================================ A26: cycles as coordinates; a search pruned without loss
def a26():
    V = 8; edges = [(i, j) for i in range(V) for j in range(i + 1, V)]
    tree = [(0, j) for j in range(1, V)]; chords = [e for e in edges if e not in tree]
    cyc = np.zeros((len(chords), len(edges)), int)
    for k, (i, j) in enumerate(chords):
        for e in ((0, i), (0, j), (i, j)): cyc[k, edges.index(e)] = 1          # the cycle a chord closes with the tree
    M = cyc.copy() % 2; rank = 0
    for col in range(M.shape[1]):
        piv = next((r for r in range(rank, M.shape[0]) if M[r, col]), None)
        if piv is None: continue
        M[[rank, piv]] = M[[piv, rank]]
        for r in range(M.shape[0]):
            if r != rank and M[r, col]: M[r] ^= M[rank]
        rank += 1
    ok('A26(a) eight vertices fully joined: 28 edges, a tree of 7, and 21 chords each closing one cycle; the 21 cycles are independent', len(edges) == 28 and len(chords) == 21 and rank == 21)
    rad = (18,) * 6 + (12,)
    def enc(b):
        x = 0
        for bi, r in zip(reversed(b), reversed(rad)): x = x * r + bi
        return x
    ok('A26(a) the seven-part tuple space has 18^6 x 12 = 408,146,688 members', math.prod(rad) == 408146688 and enc((17,) * 6 + (11,)) == 408146687 and enc((0,) * 7) == 0)
    small = (3, 3, 2)
    def enc_s(b):
        x = 0
        for bi, r in zip(reversed(b), reversed(small)): x = x * r + bi
        return x
    ok('A26(a) mixed-radix numbering names every tuple once (checked whole on a small case)', sorted(enc_s(b) for b in itertools.product(*[range(r) for r in small])) == list(range(18)))
    def Pi(c, l, m): return ((c >> 15) % 2 ** 11 + 2 ** 11 * l, ((c >> 3) % 2 ** 12) ^ (2 ** 9 * (m >> 29)), 2 ** 29 * (c % 8) + m % 2 ** 29)
    rng = np.random.default_rng(6); seen = {}; inj = True
    for _ in range(200000):
        key = (int(rng.integers(2 ** 26)), int(rng.integers(32)), int(rng.integers(408146688))); val = Pi(*key)
        if val in seen and seen[val] != key: inj = False
        seen[val] = key
    ok('A26(a) the coordinate map sends 200,000 random triples to distinct coordinates, within the stated field widths', inj and all(v[0] < 2 ** 16 and v[1] < 4096 and v[2] < 2 ** 32 for v in seen))
    # (b) a small search: four branches, costs that add
    alph = (5, 4, 4, 3); d = [rng.integers(0, 9, size=a) for a in alph]; tau = int(sum(x.min() for x in d)) + 3
    m = [int(x.min()) for x in d]; sig = [sum(m[k + 1:]) for k in range(len(alph))]
    exhaustive = {b for b in itertools.product(*[range(a) for a in alph]) if sum(int(d[r][b[r]]) for r in range(len(alph))) <= tau}
    def search(bound):
        out, visited, stack = set(), 0, [((), 0)]
        while stack:
            pre, cost = stack.pop(); k = len(pre)
            if k == len(alph):
                if cost <= tau: out.add(pre)
                continue
            for sym in range(alph[k]):
                visited += 1; c2 = cost + int(d[k][sym])
                if c2 + bound[k] <= tau: stack.append((pre + (sym,), c2))
        return out, visited
    surv, visited = search(sig); total = math.prod(alph)
    globals()['TOY26'] = dict(alph=alph, d=[[int(x) for x in r] for r in d], tau=tau, sig=sig, surv=surv, visited=visited, search=search)   # the same toy, for the motion study
    ok('A26(b) pruning by the least possible remainder keeps exactly the candidates that exhaustive evaluation keeps', surv == exhaustive,
       '%d of %d candidates survive; %d partial candidates were examined. The pruned ones still exist: they were shown unable to pass' % (len(surv), total, visited))
    badb = [s + 2 for s in sig]; s2, _ = search(badb)
    ok('counterexample: a bound that overstates the least remainder throws away candidates that should pass', len(s2) < len(exhaustive), '%d valid candidates lost' % (len(exhaustive) - len(s2)))
    inter = lambda b: sum(int(d[r][b[r]]) for r in range(len(alph))) + (4 if b[0] == int(np.argmin(d[0])) and b[1] == int(np.argmin(d[1])) else 0)
    ex2 = {b for b in itertools.product(*[range(a) for a in alph]) if inter(b) <= tau}
    ok('counterexample: if the cost has a term that depends on two branches together, the same pruning admits candidates that fail', not surv <= ex2, '%d wrongly kept' % len(surv - ex2))
    # (c) the count of discoveries is unbiased whatever the dependence; its spread is another matter
    N, p = 50, 0.1; ind = rng.random((20000, N)) < p; allsame = np.repeat(rng.random((20000, 1)) < p, N, axis=1)
    ok('A26(c) the expected number of discoveries is N times p for independent trials and for fully dependent ones alike',
       abs(ind.sum(1).mean() - N * p) < 0.1 and abs(allsame.sum(1).mean() - N * p) < 0.3,
       'but the spread differs: standard deviation %.2f against %.2f. The theorem speaks of the mean only' % (ind.sum(1).std(), allsame.sum(1).std()))

if __name__ == '__main__':
    for f in (a20, a21, a22, a23, a24, a25, a26): f()
    print('\n%d of %d reconstruction checks passed' % (sum(res), len(res)))
    sys.exit(0 if all(res) else 1)
