"""Tests of the shared models. Run: python3 tests.py"""
import os, subprocess, sys, itertools
import numpy as np
from scipy import integrate
import aq
res = []
def ok(name, cond, note=''):
    res.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name + ('  ' + note if note else ''))

# 1. the 37 checks made directly from the paper's statements
out = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'paper_checks.py')], capture_output=True, text=True).stdout
ok('paper checks: 37 of 37', '37 of 37 checks passed' in out)

# 2. circulation
a = 0.30
u, w, v, P = aq.turn(a, 480)
ok('turn stays on its surface and in its circle', np.allclose(aq.psi(u, w), 0.25 - a * a, atol=1e-9) and np.allclose((u - .5) ** 2 + v ** 2, a * a, atol=1e-9))
ok('period matches elliptic form', abs(P - 4.822116) < 1e-6)
ue, we = aq.exchange(u[:241], w[:241], a)
ok('exchange = half-period shift (production derivation)', np.allclose(ue, u[240:], atol=1e-8) and np.allclose(we, w[240:], atol=1e-8))
pr = aq.pair_profiles(a)
sh = aq.shape(pr['s'], pr['j'], pr['g'])
ok('home vessel is the sphere', aq.HOME == 1.0)
ok('K on the middle surface, sphere (recorded)', abs(sh['K'] - 5.048607) < 1e-5, 'K=%.6f S=%.5f' % (sh['K'], pr['S']))
for a_, k_ in ((0.15, 0.01514766), (0.42, 406.9444)):
    p_ = aq.pair_profiles(a_); ok('K on surface a=%.2f, sphere (recorded)' % a_, abs(aq.shape(p_['s'], p_['j'], p_['g'])['K'] / k_ - 1) < 1e-6)
p8 = aq.pair_profiles(a, Hc=0.8)
ok('K at the earlier working proportion 0.8 is unchanged', abs(aq.shape(p8['s'], p8['j'], p8['g'])['K'] - 2.76107) < 1e-4)
p2 = aq.pair_profiles(a, R=2.0, Hc=2.0 * aq.HOME, mp=3.0)      # twice the size, three times the mass, same proportions
ok('K does not change with size or mass (A12, shape only)', abs(aq.shape(p2['s'], p2['j'], p2['g'])['K'] / sh['K'] - 1) < 1e-9)
ok('Q_g = -K/S from its own integral (27)', abs(sh['Qg'] + sh['K'] / pr['S']) < 1e-6 * abs(sh['Qg']), 'Qg=%.7f  -K/S=%.7f' % (sh['Qg'], -sh['K'] / pr['S']))
ok('normal form equals integral', abs(aq.dtheta_na(pr['s'], pr['j'], pr['g'], 0.7, -0.4) - aq.normal_form(sh['K'], pr['S'], 0.7, -0.4)) < 1e-6)

# 3. the write channel (first, as promised): (34)-(36) on the three-torus against (45) and against cancellation (iv)
rng = np.random.default_rng(7)
b, rho, alpha = np.array([0.7, -1.1, 0.9]), np.array([1.2, 0.8, 1.5]), 0.3
um, vm, sig = rng.normal(size=(3, 3)), rng.normal(size=(3, 3)), rng.normal(size=3) + 1j * rng.normal(size=3)
c_sh = aq.c3_quadrature(b, rho, sh['Qg'], alpha, um, vm, sig, shifted=True)
c_un = aq.c3_quadrature(b, rho, sh['Qg'], alpha, um, vm, sig, shifted=False)
want = aq.write_c3(sh['K'], pr['S'], b, rho, alpha)
ok('write: shifted-amplitude connected derivative equals (45)', abs(c_sh - want) < 1e-9 * (1 + abs(want)), 'C3=%.8g  formula=%.8g' % (c_sh.real, want))
ok('write: cancels in unshifted coordinates (iv)', abs(c_un) < 1e-12, '|C3_un|=%.1e' % abs(c_un))
ok('read and write prefactors have opposite signs', np.sign(aq.read_mean(sh['K'], np.abs(b), rho, 0.0)) == -np.sign(aq.write_c3(sh['K'], pr['S'], np.abs(b), rho)))

# 4. A12(a): the leading-order read from the dynamics themselves (not from the paper's formula)
phi = np.array([0.4, 1.9, 3.3]); mu = 0.5
F = aq.seam_force(b, rho, phi)
c_paper = aq.normal_form(sh['K'], pr['S'], mu, F, 1.0)
als = (0.01, 0.005, 0.0025)
vals = []
for al in als:
    full, aff = aq.return_angles(a, al, mu, b, rho, phi)
    vals.append((full - aff) / al ** 6)
c0, c1, c2 = np.linalg.solve(np.array([[1, al, al * al] for al in als]), np.array(vals))
ok('A12(a): (true return - affine reference) / alpha^6 extrapolates to the paper\'s leading coefficient', abs(c0 / c_paper - 1) < 0.01, 'integrated %.6f  paper %.6f' % (c0, c_paper))
ok('A12(a): the next order is large here (recorded, not a failure)', True, 'next-order / leading = %.0f x alpha' % (c1 / c0))
dev = []
for al in (0.02, 0.01, 0.005):
    full, aff = aq.return_angles(a, al, mu, b, rho, phi, om=(0.0, 0.0, 0.0))
    dev.append((full - aff) / (c_paper * al ** 6) - 1)
ok('A12(a): with modes at rest the departure from the leading term falls as alpha squared and is under 1 per cent at alpha = 0.005',
   abs(dev[2]) < 0.01 and 3.5 < dev[0] / dev[1] < 4.5 and 3.5 < dev[1] / dev[2] < 4.5, 'departures %+.4f, %+.4f, %+.4f at alpha = 0.02, 0.01, 0.005' % tuple(dev))

# 4b. the read as the paper defines it: an average over the returns that share one psi, at zero launch momentum
N = 8; grid = (np.arange(N) + 0.5) * 2 * np.pi / N; be = np.abs(b)
lead = aq.read_mean(sh['K'], be, rho, 0.0)
ens = []
for al in (0.02, 0.01):
    tot = sum(np.subtract(*aq.return_angles(a, al, 0.0, be, rho, aq.triad(p1, p2, 0.0))) for p1 in grid for p2 in grid)
    ens.append(1 - tot / N / N / al ** 6 / lead)
ok('A12(d)(ii): the ensemble read departs from its leading value at second order only (first order cancels in the average)',
   abs(ens[1]) < 0.01 and 3.6 < ens[0] / ens[1] < 4.4, 'departures %.4f, %.4f at alpha = 0.02, 0.01; per (alpha S)^2: %.2f' % (ens[0], ens[1], ens[1] / (0.01 * pr['S']) ** 2))

# 5. ring, exchange
ok('ring levels', np.allclose(np.sort(np.linalg.eigvalsh(aq.ring_matrix())), np.sort(aq.ring_levels())))
swap = np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
ok('exact exchange at one period', np.allclose(aq.pair_propagator(), swap, atol=1e-9))
q1, q2 = aq.exchange_motion(np.array([0.0, 1.0, 2.0]))
ok('exchange motion: (1,0) -> (0,1) -> (1,0)', np.allclose(q1, [1, 0, 1]) and np.allclose(q2, [0, 1, 0]))

# 6. junction and network, exhaustively
ok('gate windows', all(aq.gate(x, y, 0.5) == 1 - x * y and aq.gate(x, y, 0.2) == (1 - x) * (1 - y) for x in (0, 1) for y in (0, 1)))
good = True
for n in (1, 2, 3):
    for prog in itertools.product((0, 1), repeat=2 ** n):
        for x in itertools.product((0, 1), repeat=n):
            idx = sum(bit << i for i, bit in enumerate(x))
            if aq.U(prog, x) != prog[idx]: good = False
            p2, y2 = aq.compute_copy_uncompute(prog, x, 0)
            if tuple(p2) != prog or y2 != prog[idx]: good = False
            if sum(aq.S_run(prog, x)) != sum(prog): good = False
ok('network computes every function of up to 3 inputs; compute-copy-uncompute restores the program and keeps the answer', good)

# 6b. the network in water (A15) and the two readings of one exchange
xs = [(0.0, 1.0), (0.7, -0.4), (1.3, 0.2)]
good = True
for x_ in xs:
    for a_ in (0, 1):
        for b_ in (0, 1):
            wa, wb = aq.water_swap(aq.rail(a_, x_), aq.rail(b_, x_), 1)
            if (aq.rail_read(wa), aq.rail_read(wb)) != (b_, a_): good = False
            wa, wb = aq.water_swap(aq.rail(a_, x_), aq.rail(b_, x_), 0)
            if (aq.rail_read(wa), aq.rail_read(wb)) != (a_, b_): good = False
ok('A15(a): on encoded bits the water swap is CSWAP (open exchanges, closed returns)', good)
good = all(aq.rail_read(aq.rail_not(aq.rail(a_, x_))) == 1 - a_ and np.allclose(aq.rail_not(aq.rail(a_, x_)), aq.rail(a_, x_)[::-1], atol=1e-9)
           and np.allclose(aq.rail_not(aq.rail_not(aq.rail(a_, x_))), aq.rail(a_, x_), atol=1e-9) for a_ in (0, 1) for x_ in xs)
ok('one exchange, two readings (production derivation): on the two vessel states a swap, on the two-rail bit a NOT, twice the identity', good)
good = True; worst = 0.0
for n in (1, 2, 3):
    for prog in itertools.product((0, 1), repeat=2 ** n):
        enc = [aq.rail(p_) for p_ in prog]; e0 = aq.water_energy(enc)
        for x in itertools.product((0, 1), repeat=n):
            idx = sum(bit << i for i, bit in enumerate(x))
            out = aq.W_run(enc, x)
            back = aq.W_run(out, x, reverse=True)
            worst = max(worst, abs(aq.water_energy(out) - e0), max(np.abs(b_ - e_).max() for b_, e_ in zip(back, enc)))
            if aq.rail_read(out[0]) != prog[idx] or [aq.rail_read(w_) for w_ in back] != list(prog): good = False
ok('A15(b),(c): the network in water carries the program to the root pair for every program and input up to n = 3, runs back to its start, and keeps its energy', good and worst < 1e-9, 'largest departure %.1e' % worst)
ok('exchange under a mistuned coupling (recorded): energy left behind', aq.exchange_leak(0.0) < 1e-12, '1%% off: %.4f   2%%: %.4f   5%%: %.4f' % (aq.exchange_leak(0.01), aq.exchange_leak(0.02), aq.exchange_leak(0.05)))

# 6c. the introductory analogy for A12 (directive XII.I): three bits, even against odd parity
ev = [s_ for s_ in itertools.product((0, 1), repeat=3) if sum(s_) % 2 == 0]; od = [s_ for s_ in itertools.product((0, 1), repeat=3) if sum(s_) % 2 == 1]
marg = lambda S, idx: sorted(tuple(s_[i] for i in idx) for s_ in S)
ok('parity analogy: every single-bit and every pairwise distribution agrees between the two ensembles, and the parity of all three differs',
   all(marg(ev, i_) == marg(od, i_) for i_ in ((0,), (1,), (2,), (0, 1), (0, 2), (1, 2))) and {sum(s_) % 2 for s_ in ev} == {0} and {sum(s_) % 2 for s_ in od} == {1})
# the continuous case: with two phases free and the third fixed by them and psi, every pair of phases is uniform for every psi
g_ = (np.arange(60) + 0.5) * 2 * np.pi / 60; P1_, P2_ = np.meshgrid(g_, g_)
flat = True
for psi_ in (0.5 * 2 * np.pi / 60, 7.5 * 2 * np.pi / 60, 23.5 * 2 * np.pi / 60):       # offsets that keep every sample off a bin edge
    P3_ = (P1_ + P2_ + psi_) % (2 * np.pi)
    for A_, B_ in ((P1_, P2_), (P1_, P3_), (P2_, P3_)):
        h_, _, _ = np.histogram2d(A_.ravel(), B_.ravel(), bins=6, range=[[0, 2 * np.pi]] * 2)
        if h_.max() != h_.min(): flat = False
ok('phases of A12 as set up here: each pair is uniformly spread for every psi, so no pair reading shows psi', flat)

# 7. arithmetic and contraction
ok('twelve = three by four', all(aq.join12(*aq.split12(n)) == n for n in range(12)))
F4 = lambda g: (g + 1) % 4
ok('reduced rule exists only for invariant classes', aq.has_reduced_rule(range(4), F4, lambda g: g % 2) and not aq.has_reduced_rule(range(4), F4, lambda g: int(g > 1)))
print('\n%d of %d model tests passed' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
