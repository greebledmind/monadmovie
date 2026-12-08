"""The mathematics of the final culmination (brief 25, 7 December 2026): the Turing machine, an equivalent
organization of it, a small reversible cellular automaton, and Rule 30.

None of this is in the Aquarius paper. The paper proves a finite statement (A13: one fixed network computes every Boolean
function of its inputs) and cites Turing completeness only for other systems. What is here is the brief's own material
and this production's explicitly defined abstractions, checked by execution:

    run_turing_machine   the brief's pseudocode, line for line
    F                    one transition of the classical machine on a whole configuration C = (q, h, T)
    E, G, D              the turning row: the tape is carried past one fixed place of reading, with a count of the turns.
                         G o E = E o F for every table and every configuration; D o E = id; D o G^n o E = F^n
    lookup, act, turn    G as three operations taken in order (one classical transition is three steps here)
    G_rev, G_back        the same, with what each step overwrites set aside: every step can be retraced
    rca_step, rca_back   the five-cell reversible automaton  x(t+1) = x(t-1) xor x_left(t) xor x_right(t)
    local_machine        a real transition table for a Turing machine that carries out a local rule cell by cell
    rule30, rule30r      Rule 30, and the second-order reversible automaton built on its local function (kept as the reason the film
                         does not end on Rule 30: the one loses rows on a ring, the other is regular)
    rule158r             the film's last automaton: Rule 30's table with one digit changed (the case 111), with each cell's own
                         state before added in. Reversible, and from one cell as disordered as Rule 30

"Extensible memory" is an abstraction: a row of cells that can always be made longer. A blank cell is one not yet written.
Run: python3 machines.py"""
import itertools, random, sys

BLANK = '_'


# ================================================================ the classical machine
def run_turing_machine(transitions, start_state, halt_states, initial_tape, max_steps=None, trace=None):
    """The brief's pseudocode. initial_tape: {position: symbol}. trace, if given, receives (state, head, tape) before
    every transition and once at the end. Returns the tape, or None if the machine stops for want of a rule."""
    tape = dict(initial_tape); head = 0; state = start_state; n = 0
    while state not in halt_states:
        if trace is not None: trace.append((state, head, dict(tape)))
        symbol = tape.get(head, BLANK)
        rule = transitions.get((state, symbol))
        if rule is None: return None
        write_symbol, direction, next_state = rule
        tape[head] = write_symbol
        if direction == 'R': head = head + 1
        elif direction == 'L': head = head - 1
        state = next_state
        n += 1
        if max_steps is not None and n >= max_steps: break
    if trace is not None: trace.append((state, head, dict(tape)))
    return tape


def norm(T):
    """A tape as a value: blanks are not stored."""
    return tuple(sorted((p, s) for p, s in dict(T).items() if s != BLANK))


def F(delta, C):
    """One transition on a whole configuration C = (q, h, T). A configuration with no rule is left as it is."""
    q, h, T = C; T = dict(T); r = delta.get((q, T.get(h, BLANK)))
    if r is None: return (q, h, norm(T))
    w, d, q2 = r; T[h] = w
    return (q2, h + (1 if d == 'R' else (-1 if d == 'L' else 0)), norm(T))


def power(f, n, x):
    for _ in range(n): x = f(x)
    return x


# binary increment: the number is written most significant digit first, the head starts on its first digit
INC = {('seek', '0'): ('0', 'R', 'seek'), ('seek', '1'): ('1', 'R', 'seek'), ('seek', BLANK): (BLANK, 'L', 'carry'),
       ('carry', '1'): ('0', 'L', 'carry'), ('carry', '0'): ('1', 'L', 'done'), ('carry', BLANK): ('1', 'L', 'done')}


def read_number(T):
    T = dict(T); ps = [p for p, s in T.items() if s != BLANK]
    return int(''.join(T[p] for p in range(min(ps), max(ps) + 1)), 2)


# ================================================================ the turning row
# The same machine, organized another way. Nothing travels along the memory: the row of cells is carried past one fixed
# place of reading (place 0), as the water is carried past the seam. The count k says how far the row has turned.
def E(C):
    q, h, T = C
    return (q, norm({p - h: s for p, s in dict(T).items()}), h)


def D(S):
    q, row, k = S
    return (q, k, norm({p + k: s for p, s in dict(row).items()}))


def lookup(delta, S):
    """The table is consulted: the state and the symbol at the place of reading select one rule (or none)."""
    q, row, k = S[:3]
    return (q, row, k, delta.get((q, dict(row).get(0, BLANK))))


def act(S):
    """The rule's symbol and state are exchanged with the cell and the control. What they held comes out."""
    q, row, k, r = S
    if r is None: return (q, row, k, None, None)
    w, d, q2 = r; row = dict(row); s = row.get(0, BLANK); row[0] = w
    return (q2, norm(row), k, d, (q, s))


def turn(S):
    """The row turns one place under the reading, and the count follows."""
    q, row, k, d, out = S
    j = 1 if d == 'R' else (-1 if d == 'L' else 0)
    return (q, norm({p - j: s for p, s in dict(row).items()}), k + j), out


def G(delta, S):
    """One step of the turning row: look up, act, turn. What came out of the cell and the control is dropped."""
    return turn(act(lookup(delta, S)))[0]


def G_rev(delta, SH):
    """The same step with nothing dropped: what came out is set aside, in order."""
    S, H = SH; S2, out = turn(act(lookup(delta, S)))
    return (S2, H + (out,)) if out is not None else (S, H)


def G_back(delta, SH):
    """The step retraced from the complete state: the last thing set aside names the rule that was used."""
    (q2, row, k), H = SH
    if not H: return SH
    (q, s) = H[-1]; w, d, q2_ = delta[(q, s)]; assert q2_ == q2
    j = 1 if d == 'R' else (-1 if d == 'L' else 0)
    row = {p + j: x for p, x in dict(row).items()}; assert row.get(0, BLANK) == w
    row[0] = s
    return ((q, norm(row), k - j), H[:-1])


# ================================================================ a reversible cellular automaton on a ring
def rca_step(X):
    """X = (previous, current)  ->  (current, next):  next_i = previous_i xor current_(i-1) xor current_(i+1)."""
    p, c = X; n = len(c)
    return (c, tuple(p[i] ^ c[i - 1] ^ c[(i + 1) % n] for i in range(n)))


def rca_back(X):
    """X = (current, next)  ->  (previous, current):  previous_i = next_i xor current_(i-1) xor current_(i+1)."""
    c, x = X; n = len(c)
    return (tuple(x[i] ^ c[i - 1] ^ c[(i + 1) % n] for i in range(n)), c)


def exchange(X): return (X[1], X[0])

bits = lambda s: tuple(int(ch) for ch in s)
RCA0 = (bits('00000'), bits('00100'))                       # the brief's example


# ================================================================ Rule 30
R30 = lambda l, c, r: l ^ (c | r)
R30_TABLE = [((l, c, r), R30(l, c, r)) for l, c, r in itertools.product((1, 0), repeat=3)]      # 111, 110, ..., 000


def rule30(c):
    n = len(c)
    return tuple(R30(c[i - 1], c[i], c[(i + 1) % n]) for i in range(n))


def rule30r_step(X):
    """The second-order automaton on Rule 30's local function: next_i = previous_i xor R30(neighbourhood of current)."""
    p, c = X
    return (c, tuple(a ^ b for a, b in zip(p, rule30(c))))


def rule30r_back(X):
    c, x = X
    return (tuple(a ^ b for a, b in zip(x, rule30(c))), c)


def seed(n):
    return tuple(1 if i == n // 2 else 0 for i in range(n))


# ================================================================ rule 158R: a reversible rule that makes a complex figure
R158 = lambda l, c, r: l ^ (c | r) ^ (l & c & r)            # Rule 30's table with the case 111 changed from 0 to 1
R158_TABLE = [((l, c, r), R158(l, c, r)) for l, c, r in itertools.product((1, 0), repeat=3)]     # 111, 110, ..., 000


def rule158(c):
    n = len(c)
    return tuple(R158(c[i - 1], c[i], c[(i + 1) % n]) for i in range(n))


def rule158r_step(X):
    """The complete state is (row before, row now). next_i = table(left, centre, right of now) xor before_i."""
    p, c = X
    return (c, tuple(a ^ b for a, b in zip(p, rule158(c))))


def rule158r_back(X):
    """The inverse: from (row now, row after), before_i = after_i xor table(left, centre, right of now)."""
    c, x = X
    return (tuple(a ^ b for a, b in zip(x, rule158(c))), c)


def disorder(rows):
    """How poorly the rows compress, on a scale where 1 is noise (the lower half of the figure, inside its cone)."""
    import zlib
    n = len(rows) - 1; c = len(rows[0]) // 2; b = [v for t in range(n // 2, n + 1) for v in rows[t][c - t:c + t + 1]]
    by = bytes(sum(v << (7 - k) for k, v in enumerate(b[i:i + 8])) for i in range(0, len(b) - 7, 8))
    return len(zlib.compress(by, 9)) / len(by)


# ================================================================ a Turing machine that carries out a local rule
def local_machine(n, layers, visits, rule, generations):
    """A transition table for a machine whose tape is `layers` segments of n cells, on a ring.

    visits(i) lists the cells read for cell i, as (layer role, cell) with role 0 the oldest kept layer; the result
    rule(bits read) is written to cell i of the layer after the last role. The roles move on by one segment after each
    generation, so the layer being written is never one that is being read. The control state holds the generation,
    the cell, how many readings are done, the digits read so far, and the places still to walk: all finite.
    Returns (transitions, start_state, halt_states)."""
    delta = {}; plan = []
    for g in range(generations):
        for i in range(n):
            pos = [n * ((g + role) % layers) + j for role, j in visits(i)] + [n * ((g + layers - 1) % layers) + i]
            plan.append((g, i, pos))
    def walk(a, b): return ('R', b - a) if b > a else ('L', a - b)
    assert plan[0][2][0] == 0                                # the pseudocode starts the head at 0
    for m, (g, i, pos) in enumerate(plan):
        nxt = plan[m + 1][2][0] if m + 1 < len(plan) else None
        for st in range(len(pos)):
            last = st == len(pos) - 1
            for acc in itertools.product((0, 1), repeat=st):
                here = ('at', g, i, st, acc)                 # standing on the st-th place of this cell's round
                for s in '01':
                    a2 = acc + (int(s),)
                    if not last:
                        d, k = walk(pos[st], pos[st + 1])
                        to = ('at', g, i, st + 1, a2) if k == 1 else ('go', g, i, st + 1, a2, d, k - 1)
                        delta[(here, s)] = (s, d, to)
                    else:
                        w = str(rule(acc))
                        if nxt is None: delta[(here, s)] = (w, 'R', 'halt')
                        else:
                            g2, i2 = plan[m + 1][:2]; d, k = walk(pos[st], nxt)
                            to = ('at', g2, i2, 0, ()) if k == 1 else ('go', g2, i2, 0, (), d, k - 1)
                            delta[(here, s)] = (w, d, to)
                if st > 0 or m > 0:
                    prev = pos[st - 1] if st > 0 else plan[m - 1][2][-1]
                    d, k = walk(prev, pos[st])
                    for kk in range(1, k):                   # walking: every symbol is left as it is
                        to = ('at', g, i, st, acc) if kk == 1 else ('go', g, i, st, acc, d, kk - 1)
                        for s in '01': delta[(('go', g, i, st, acc, d, kk), s)] = (s, d, to)
    return delta, ('at', 0, 0, 0, ()), {'halt'}


def rca_machine(generations, n=5):
    return local_machine(n, 3, lambda i: [(0, i), (1, (i - 1) % n), (1, (i + 1) % n)], lambda a: a[0] ^ a[1] ^ a[2], generations)


def rule158r_machine(generations, n):
    """Three segments: before, now, next. For cell i it reads its own state before, then left, centre and right of now."""
    return local_machine(n, 3, lambda i: [(0, i), (1, (i - 1) % n), (1, i), (1, (i + 1) % n)], lambda a: a[0] ^ R158(a[1], a[2], a[3]), generations)


def rule30_machine(generations, n):
    return local_machine(n, 2, lambda i: [(0, i), (0, (i - 1) % n), (0, (i + 1) % n)], lambda a: R30(a[1], a[0], a[2]), generations)      # its own cell first, then the two beside it


def tape_of(*layers):
    return {k: str(b) for k, b in enumerate(itertools.chain(*layers))}


def layers_of(tape, n, layers):
    return [tuple(int(tape[n * L + j]) for j in range(n)) for L in range(layers)]


# ================================================================ checks
res = []
def ok(name, cond, note=''):
    res.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name + ('  | ' + note if note else ''))


def random_table(rng, nq, syms, holes=0.15):
    return {(q, s): (rng.choice(syms), rng.choice('LR'), rng.randrange(nq)) for q in range(nq) for s in syms if rng.random() > holes}


def random_config(rng, nq, syms, span=6):
    return (rng.randrange(nq), rng.randrange(-span, span), norm({p: rng.choice(syms) for p in range(-span, span) if rng.random() < 0.6}))


def checks():
    rng = random.Random(7)
    # ---- the classical machine
    good = all(read_number(run_turing_machine(INC, 'seek', {'done'}, {k: ch for k, ch in enumerate(format(v, 'b'))})) == v + 1 for v in range(1, 300))
    ok('binary increment: the pseudocode, run on every number from 1 to 299, returns the next number', good)
    tr = []; run_turing_machine(INC, 'seek', {'done'}, {k: ch for k, ch in enumerate('1011')}, trace=tr)
    C0 = ('seek', 0, norm({k: ch for k, ch in enumerate('1011')}))
    ok('the run is the composition of one map: C_n = F^n(C_0) at every step of the trace', all((q, h, norm(T)) == power(lambda C: F(INC, C), n, C0) for n, (q, h, T) in enumerate(tr)), '%d transitions for 1011' % (len(tr) - 1))
    # ---- the turning row, for arbitrary tables
    good1 = good2 = good3 = good4 = True; cases = 0
    for _ in range(400):
        nq, syms = rng.randrange(1, 5), ['0', '1', BLANK][:rng.randrange(2, 4)] if rng.random() < 0.5 else ['0', '1', '2', BLANK]
        dl = random_table(rng, nq, syms)
        for _ in range(12):
            C = random_config(rng, nq, syms); cases += 1
            good1 &= G(dl, E(C)) == E(F(dl, C)) and D(E(C)) == C
            n = rng.randrange(1, 40); Fn = power(lambda X: F(dl, X), n, C)
            good2 &= power(lambda S: G(dl, S), n, E(C)) == E(Fn) and D(power(lambda S: G(dl, S), n, E(C))) == Fn
            SH = (E(C), ()); SHn = power(lambda X: G_rev(dl, X), n, SH)
            good3 &= SHn[0] == E(Fn) and power(lambda X: G_back(dl, X), len(SHn[1]), SHn) == SH
            good4 &= G_back(dl, G_rev(dl, SH)) == SH
    ok('G o E = E o F and D o E = id, for random tables and configurations', good1, '%d cases' % cases)
    ok('G^n o E = E o F^n and D o G^n o E = F^n', good2)
    ok('with what is overwritten set aside, the row reaches the same state and every run is retraced to its start', good3 and good4)
    merge = {(0, '0'): ('0', 'R', 1), (0, '1'): ('0', 'R', 1)}; Ca, Cb = (0, 0, norm({0: '0'})), (0, 0, norm({0: '1'}))
    ok('a table can send two configurations to one; the retained state keeps them apart', F(merge, Ca) == F(merge, Cb) and G_rev(merge, (E(Ca), ())) != G_rev(merge, (E(Cb), ())))
    # ---- the reversible automaton
    X = RCA0; rows = [X[0], X[1]]
    for _ in range(2): X = rca_step(X); rows.append(X[1])
    ok('the brief\'s example: 00000, 00100, 01010, 10101', [''.join(map(str, r)) for r in rows] == ['00000', '00100', '01010', '10101'])
    allX = [(bits(format(a, '05b')), bits(format(b, '05b'))) for a in range(32) for b in range(32)]
    ok('the step is a bijection of the 1024 complete states, and rca_back is its inverse', len({rca_step(X) for X in allX}) == 1024 and all(rca_back(rca_step(X)) == X for X in allX))
    ok('the inverse is the same step between two exchanges of the layers', all(exchange(rca_step(exchange(X))) == rca_back(X) for X in allX))
    ok('one layer alone does not determine the next: two complete states share a current layer and differ after a step', rca_step((bits('00000'), bits('00100')))[1] != rca_step((bits('10000'), bits('00100')))[1])
    per = next(k for k in range(1, 2000) if power(rca_step, k, RCA0) == RCA0)
    ok('the example returns to its beginning', per > 0, 'after %d generations' % per)
    # ---- the classical machine carrying out the automaton
    for gens in (1, 2, 3, 4):
        dl, q0, halt = rca_machine(gens); tr = []
        T = run_turing_machine(dl, q0, halt, tape_of(RCA0[0], RCA0[1], (0,) * 5), trace=tr)
        L = layers_of(T, 5, 3); Xg = power(rca_step, gens, RCA0)
        good = L[(gens + 1) % 3] == Xg[1] and L[gens % 3] == Xg[0]
        if gens == 4: ok('a Turing machine, run by the pseudocode, writes the automaton\'s generations on its tape', good, '%d rules, %d transitions for %d generations' % (len(dl), len(tr) - 1, gens))
    good = True
    for _ in range(40):
        X = (tuple(rng.randrange(2) for _ in range(5)), tuple(rng.randrange(2) for _ in range(5)))
        dl, q0, halt = rca_machine(3); T = run_turing_machine(dl, q0, halt, tape_of(X[0], X[1], tuple(rng.randrange(2) for _ in range(5))))
        L = layers_of(T, 5, 3); X3 = power(rca_step, 3, X); good &= L[1] == X3[1] and L[0] == X3[0]
    ok('and does so from every starting state tried, whatever the third segment held', good)
    # ---- Rule 30
    ok('Rule 30: the eight neighbourhoods give 0 0 0 1 1 1 1 0, the binary digits of thirty', [o for _, o in R30_TABLE] == [0, 0, 0, 1, 1, 1, 1, 0] and int(''.join(str(o) for _, o in R30_TABLE), 2) == 30)
    n = 41; c = seed(n); hist = [c]
    for _ in range(8): c = rule30(c); hist.append(c)
    first = [''.join('#' if b else '.' for b in r[n // 2 - 8:n // 2 + 9]) for r in hist[:4]]
    ok('from one cell: 1, 111, 11001, 1101111', [r.strip('.') for r in first] == ['#', '###', '##..#', '##.####'])
    dl, q0, halt = rule30_machine(4, 11); T = run_turing_machine(dl, q0, halt, tape_of(seed(11), (0,) * 11))
    ok('a Turing machine writes the same rows of Rule 30', layers_of(T, 11, 2)[0] == power(rule30, 4, seed(11)), '%d rules' % len(dl))
    N = 120; n = 2 * N + 5; a = seed(n); b = seed(n); edge = True
    for _ in range(N): a = rule30(a); edge &= a[0] == 0 and a[-1] == 0
    ok('on a ring of %d cells, %d generations never reach the join' % (n, N), edge)
    X0 = ((0,) * n, seed(n)); X = X0; same1 = rule30r_step(X0)[1] == rule30(seed(n)); differs = False; cur = seed(n)
    for k in range(N):
        X = rule30r_step(X); cur = rule30(cur); differs |= X[1] != cur
    ok('the second-order automaton agrees with Rule 30 for one generation and is another automaton after', same1 and differs)
    ok('and its inverse, applied %d times to the complete state, recovers the single cell exactly' % N, power(rule30r_back, N, X) == X0)
    ok('it too is the same step between two exchanges', all(exchange(rule30r_step(exchange(Y))) == rule30r_back(Y) for Y in [X, X0, rule30r_step(X0)]))
    im = len({rule30(bits(format(a_, '08b'))) for a_ in range(256)})
    ok('Rule 30 itself merges: on a ring of eight cells, 256 rows have fewer than 256 successors', im < 256, '%d successors' % im)
    # ---- rule 158R
    ok('rule 158: the eight neighbourhoods give 1 0 0 1 1 1 1 0, Rule 30 with one digit changed', [o for _, o in R158_TABLE] == [1, 0, 0, 1, 1, 1, 1, 0] and int(''.join(str(o) for _, o in R158_TABLE), 2) == 158
       and sum(a != b for (_, a), (_, b) in zip(R158_TABLE, R30_TABLE)) == 1)
    N = 240; n = 2 * N + 5; X0 = ((0,) * n, seed(n)); X = X0; rows = [X0[1]]; rows30 = [seed(n)]; rows30r = [seed(n)]; Y = X0; edge = True
    for _ in range(N):
        X = rule158r_step(X); rows.append(X[1]); rows30.append(rule30(rows30[-1])); Y = rule30r_step(Y); rows30r.append(Y[1]); edge &= X[1][0] == 0 and X[1][-1] == 0
    ok('158R from an empty row and one cell: 1, 111, 11001', [''.join(map(str, r)).strip('0') for r in rows[:3]] == ['1', '111', '11001'] and edge)
    d158, d30, d30r = disorder(rows), disorder(rows30), disorder(rows30r)
    ok('its figure is about as disordered as Rule 30, and the reversible form of Rule 30 is not', d158 > 0.9 * d30 and d30r < 0.4 * d30, 'compress to %.2f, %.2f, %.2f' % (d158, d30, d30r))
    ok('its inverse, applied %d times to the last two rows, recovers the empty row and the one cell' % N, power(rule158r_back, N, X) == X0)
    ok('the step is one-to-one on all 65,536 complete states of a ring of eight', len({rule158r_step((bits(format(a_, '08b')), bits(format(b_, '08b')))) for a_ in range(256) for b_ in range(256)}) == 65536)
    ok('the inverse is the same step between two exchanges', all(exchange(rule158r_step(exchange(Z))) == rule158r_back(Z) for Z in [X, X0, rule158r_step(X0)]))
    n = 11; A = ((0,) * n, seed(n)); dl, q0, halt = rule158r_machine(3, n); T = run_turing_machine(dl, q0, halt, tape_of(A[0], A[1], (0,) * n)); B = power(rule158r_step, 3, A)
    ok('a Turing machine writes the same rows on a tape of three segments', layers_of(T, n, 3)[1] == B[1] and layers_of(T, n, 3)[0] == B[0], '%d rules' % len(dl))


if __name__ == '__main__':
    checks()
    print('\n%d of %d checks passed' % (sum(res), len(res)))
    sys.exit(0 if all(res) else 1)
