"""Independent re-checks of selected statements in Aquarius 2.2.0 (not a substitute for its proofs)."""
import sys
import numpy as np, sympy as sp
from scipy import integrate, special, linalg
res = []
def ok(name, cond, note=''):
    res.append((name, bool(cond), note)); print(('PASS' if cond else 'FAIL'), name, note)

# ---- A1: mass-flux field
x, y, z, R, H, J0, rho, U, mu, p0 = sp.symbols('x y z R H J0 rho U mu p0', positive=True)
u = (x**2 + y**2) / R**2; w = z / H
B = u + w**2; Psi = u * (1 - u - w**2)
J = sp.Matrix([J0 * x * z / H**2, J0 * y * z / H**2, J0 * (1 - 2 * u - w**2)])
grad = lambda f: sp.Matrix([sp.diff(f, x), sp.diff(f, y), sp.diff(f, z)])
div = lambda F: sp.diff(F[0], x) + sp.diff(F[1], y) + sp.diff(F[2], z)
ok('A1 div J = 0', sp.simplify(div(J)) == 0)
ok('A1 grad B . J = (2 J0/H) w (1-B)', sp.simplify(grad(B).dot(J) - 2 * J0 / H * w * (1 - B)) == 0)
ok('A1 grad Psi . J = 0', sp.simplify(grad(Psi).dot(J)) == 0)
# ---- A2
us = sp.symbols('us', positive=True)
ok('A2 Jz on midplane = J0(1-2u), zero only at u=1/2', sp.simplify(J[2].subs(z, 0) - J0 * (1 - 2 * u)) == 0 and sp.solve(1 - 2 * us, us) == [sp.Rational(1, 2)])
# ---- A4: Navier-Stokes momentum with the stated pressure
v = sp.Matrix([U * x * z / H**2, U * y * z / H**2, U * (1 - 2 * u - w**2)])
conv = sp.Matrix([sum(v[k] * sp.diff(v[i], [x, y, z][k]) for k in range(3)) for i in range(3)])
lap = sp.Matrix([sum(sp.diff(v[i], s, 2) for s in (x, y, z)) for i in range(3)])
p = p0 - rho * U**2 * R**2 / (2 * H**2) * (u - u**2) + rho * U**2 * (w**2 - w**4 / 2) - 2 * mu * U * (4 / R**2 + 1 / H**2) * z
resid = sp.simplify(rho * conv + grad(p) - mu * lap)
ok('A4 steady Navier-Stokes momentum residual = 0 for every mu', resid == sp.zeros(3, 1))
ok('A4 velocity independent of mu; div v = 0', sp.simplify(div(v)) == 0)
pm = sp.simplify(p.subs(z, 0)); uu = sp.symbols('uu')
pmid = p0 - rho * U**2 * R**2 / (2 * H**2) * (uu - uu**2)
ok('A4 midplane pressure minimum at u=1/2', sp.solve(sp.diff(pmid, uu), uu) == [sp.Rational(1, 2)] and sp.diff(pmid, uu, 2) > 0)
# ---- A3: contraction to circles and the period
uu_, ww_ = sp.symbols('u_ w_', positive=True)
vv = ww_ * sp.sqrt(uu_)
ok('A3 Psi = 1/4 - [(u-1/2)^2 + v^2]', sp.simplify(uu_ * (1 - uu_ - ww_**2) - (sp.Rational(1, 4) - ((uu_ - sp.Rational(1, 2))**2 + vv**2))) == 0)
a = 0.3
Pnum = integrate.quad(lambda th: 1 / (2 * np.sqrt(0.5 - a * np.cos(th))), 0, 2 * np.pi)[0]
Pell = 2 / np.sqrt(0.5 + a) * special.ellipk(2 * a / (0.5 + a))
ok('A3 period = elliptic form (a=0.3)', abs(Pnum - Pell) < 1e-9, '%.6f vs %.6f' % (Pnum, Pell))
# integrate the meridional ODE and confirm closure with that period
f = lambda t, s: [2 * s[0] * s[1], 1 - 2 * s[0] - s[1]**2]
sol = integrate.solve_ivp(f, [0, Pnum], [0.5 - a, 0.0], rtol=1e-11, atol=1e-13)
ok('A3 orbit closes after P(a)', np.hypot(sol.y[0, -1] - (0.5 - a), sol.y[1, -1]) < 1e-7)
# ---- A0(d)
ok('A0(d) x = 4(x mod 3) - 3(x mod 4) mod 12; inverse (4 r3 + 9 r4) mod 12', all((4 * (k % 3) - 3 * (k % 4)) % 12 == k and (4 * (k % 3) + 9 * (k % 4)) % 12 == k for k in range(12)))
# ---- A9 / A17
g1, g3, g5 = (4 + 2 * 3**0.5) / 3, 1 / 3, (4 - 2 * 3**0.5) / 3
A = np.zeros((12, 12))
for i in range(12):
    A[i, i] = 1 + 2 * (g1 + g3 + g5)
    for d_, g_ in ((1, g1), (3, g3), (5, g5)):
        A[i, (i + d_) % 12] -= g_; A[i, (i - d_) % 12] -= g_
ev = np.sort(np.linalg.eigvalsh(A)); want = np.sort([2 * min(m, 12 - m) + 1 for m in range(12)])
ok('A17 ring with couplings at 1,3,5 has eigenvalues 2min(m,12-m)+1 (odd 1..13)', np.allclose(ev, want), str(np.round(ev, 6)))
k0, kap = 1.0, 0.7
ok('A9 nearest-neighbour ring: seven distinct levels', len(set(np.round([k0 + 4 * kap * np.sin(np.pi * k / 12)**2 for k in range(12)], 9))) == 7)
# ---- A10 junction: carry trit and the two bias windows
ok('A10 junction pressure = (a+b)/3; NAND window (1/3,2/3], NOR window (0,1/3]',
   all(((a_ + b_) / 3 < th) == bool(1 - a_ * b_) for a_ in (0, 1) for b_ in (0, 1) for th in (0.34, 0.5, 2 / 3)) and
   all(((a_ + b_) / 3 < th) == bool((1 - a_) * (1 - b_)) for a_ in (0, 1) for b_ in (0, 1) for th in (0.01, 0.2, 1 / 3)))
nand = lambda p_, q_: 1 - p_ * q_
ok('A10(d) four NANDs give XOR', all(nand(nand(a_, nand(a_, b_)), nand(b_, nand(a_, b_))) == (a_ ^ b_) for a_ in (0, 1) for b_ in (0, 1)))
# ---- A14(d)/A15: two vessels tuned 3:2 exchange exactly
M_, k_ = 1.3, 2.1; kp = 5 * k_ / 8
Om_s, Om_d = np.sqrt(k_ / M_), np.sqrt((k_ + 2 * kp) / M_)
T = 2 * np.pi / Om_s
L = np.array([[0, 0, 1, 0], [0, 0, 0, 1], [-(k_ + kp) / M_, kp / M_, 0, 0], [kp / M_, -(k_ + kp) / M_, 0, 0]])
Pm = linalg.expm(L * T); swap = np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
ok('A14(d) modes 3:2 (kappa = 5k/8): open channel swaps the two vessels exactly', abs(Om_d / Om_s - 1.5) < 1e-12 and np.allclose(Pm, swap, atol=1e-9))
ok('A14(d) applied twice returns every state', np.allclose(Pm @ Pm, np.eye(4), atol=1e-8))
# CSWAP facts
cs = lambda c_, x0, x1: (c_, x1, x0) if c_ else (c_, x0, x1)
ok('A14(a) controlled swap is its own inverse and keeps the number of ones', all(cs(*cs(c_, a_, b_)) == (c_, a_, b_) and sum(cs(c_, a_, b_)) == c_ + a_ + b_ for c_ in (0, 1) for a_ in (0, 1) for b_ in (0, 1)))
ok('A16(a) wall compliance 5/8 gives c-/c0 = 2/3; 4 gives 1/3', abs(1 / np.sqrt(1 + 2 * 5 / 8) - 2 / 3) < 1e-12 and abs(1 / np.sqrt(1 + 8) - 1 / 3) < 1e-12)
# ---- A12(b): the paired chart
def chart(a, Rr=1.0, Hc=0.8, mp=1.0, n=40001):
    c = 0.25 - a * a
    th = np.linspace(0, 2 * np.pi, n)
    D = np.sqrt(0.25 - a * a * np.cos(th)**2)
    ua = np.sqrt(c) * (1 - 2 * a * np.cos(th)) / (2 * D)
    wa = a * np.sin(th) / np.sqrt(D * (D + np.sqrt(c)))
    du = np.gradient(ua, th); dw = np.gradient(wa, th)
    Mrec = mp * (Rr**2 * (ua + c / ua) * du**2 / (4 * ua**2) + 2 * Hc**2 * dw**2)
    s = integrate.cumulative_trapezoid(np.sqrt(Mrec), th, initial=0)
    j = (ua + c / ua) / (mp * Rr**2 * c); g = -a * np.cos(th)
    return th, ua, wa, s, j, g, c
th, ua, wa, s, j, g, c = chart(0.3)
n = len(th); half = (n - 1) // 2
ok('A12(b) paired curve lies on the stream surface Psi = c', np.allclose(ua * (1 - ua - wa**2), c, atol=1e-12))
ok('A12(b) half-turn exchange u -> c/u, w -> -w', np.allclose(ua[half:], c / ua[:half + 1], atol=1e-9) and np.allclose(wa[half:], -wa[:half + 1], atol=1e-9))
ok('A12(b) stays strictly inside the vessel (u + w^2 < 1)', (ua + wa**2).max() < 1)
Hh = s[half]; S = s[-1]
ok('A12(b) full turn = two equal half-turns in arc length', abs(S - 2 * Hh) < 1e-6 * S)
jf = lambda q: np.interp(q % S, s, j); gf = lambda q: np.interp(q % S, s, g)
qq = np.linspace(0, Hh, 400)
ok('reciprocal symmetry (24): j(s+H)=j(s), j(H-s)=j(s), g(s+H)=-g(s), g(H-s)=-g(s)',
   np.allclose(jf(qq + Hh), jf(qq), rtol=1e-5) and np.allclose(jf(Hh - qq), jf(qq), rtol=1e-5) and np.allclose(gf(qq + Hh), -gf(qq), atol=1e-5) and np.allclose(gf(Hh - qq), -gf(qq), atol=1e-5))
# ---- A12(c): shape scalar K and the cubic normal form
def shape(s, j, g):
    ct = integrate.cumulative_trapezoid
    chi = -s**2 * j + 2 * ct(s * j, s, initial=0)
    K = np.trapezoid(j * g * (s * chi + ct(chi, s, initial=0)), s)
    Dd = -np.trapezoid(chi, s)
    return K, Dd, chi
K, Dd, chi = shape(s, j, g)
ok('A12(c) K > 0 and D > 0 on the shell a=0.3, H/R=0.8', K > 0 and Dd > 0, 'K=%.6g D=%.6g' % (K, Dd))
def dtheta(mu_, F, alpha=1.0):
    ct = integrate.cumulative_trapezoid
    P = 0.5 * j * (mu_ + F * s)**2 - F * ct(j * (mu_ + F * s), s, initial=0)
    return alpha**6 * np.trapezoid(j * g * ((mu_ + F * s) * P + F * ct(P, s, initial=0)), s)
errs = []
for mu_, F in ((0.0, 1.0), (0.7, -0.4), (-1.3, 0.9), (2.0, 0.25)):
    lhs = dtheta(mu_, F); rhs = -(K / S) * F**2 * (mu_ + S * F / 2)
    errs.append(abs(lhs - rhs) / (abs(rhs) + 1e-12))
ok('A12(c) return angle (30) equals the normal form -(K/S) F^2 (mu + S F/2)', max(errs) < 2e-4, 'max rel err %.2e' % max(errs))
Ks = []
for a_, hr in ((0.1, 0.8), (0.2, 0.8), (0.4, 0.8), (0.45, 0.8), (0.3, 0.4), (0.3, 1.0), (0.3, 2.0)):
    t_, u_, w_, s_, j_, g_, c_ = chart(a_, Hc=hr); Ks.append(shape(s_, j_, g_)[0])
ok('A12(c) K > 0 on seven other shells and aspect ratios', all(k_ > 0 for k_ in Ks), str(np.round(Ks, 5)))
t_, u_, w_, s_, j_, g_, c_ = chart(0.3, Rr=3.0, Hc=2.4, mp=5.0)
ok('A12(b) K invariant under rescaling mass and size at fixed aspect ratio', abs(shape(s_, j_, g_)[0] - K) < 1e-4 * K, '%.6g vs %.6g' % (shape(s_, j_, g_)[0], K))
Kc = shape(s, np.full_like(s, 1.7), g)[0]
ok('A12(e) constant inertia: K = 0 and D = 0', abs(Kc) < 1e-9 and abs(shape(s, np.full_like(s, 1.7), g)[1]) < 1e-9)
# ---- A12(d): pair blindness and the cos(psi) reading
N = 240; ph = (np.arange(N) + 0.5) * 2 * np.pi / N
P1, P2 = np.meshgrid(ph, ph, indexing='ij')
bm, rh = np.array([0.7, -1.1, 0.9]), np.array([1.2, 0.8, 1.5])
def avg_theta(psi):
    F = bm[0] * rh[0] * np.cos(P1) + bm[1] * rh[1] * np.cos(P2) + bm[2] * rh[2] * np.cos(P1 + P2 + psi)
    return (-(K / S) * F**2 * (S * F / 2)).mean()
vals = [(avg_theta(psi), -0.75 * K * bm.prod() * rh.prod() * np.cos(psi)) for psi in (0.0, 0.9, 2.0, np.pi)]
ok('A12(d)(ii) coset average of the return angle = -(3/4) K b0b1b2 r0r1r2 cos(psi)', all(abs(a_ - b_) < 1e-9 * (1 + abs(b_)) for a_, b_ in vals))
obs = lambda xx, yy: np.cos(xx - 2 * yy) + np.sin(xx) * np.cos(3 * yy) + np.cos(yy)**2
pair = [[obs(P1, P2).mean(), obs(P1, P1 + P2 + psi).mean(), obs(P2, P1 + P2 + psi).mean()] for psi in (0.0, 1.1, 2.7)]
ok('A12(d)(i) every pair of the three phases is blind to psi', np.allclose(pair[0], pair[1]) and np.allclose(pair[0], pair[2]))

# ---- Added for revision 2: relation between the A3 clock and the A12(b) exchange (derived here, not stated in the paper)
worst = 0.0
for a_ in (0.1, 0.3, 0.45):
    c_ = 0.25 - a_ * a_
    P_ = integrate.quad(lambda th: 1 / (2 * np.sqrt(0.5 - a_ * np.cos(th))), 0, 2 * np.pi)[0]
    for th0 in (0.0, 0.7, 2.1, 4.0):
        u0 = 0.5 - a_ * np.cos(th0); w0 = a_ * np.sin(th0) / np.sqrt(u0)
        s_ = integrate.solve_ivp(f, [0, P_ / 2], [u0, w0], rtol=1e-12, atol=1e-14)
        worst = max(worst, abs(s_.y[0, -1] - c_ / u0), abs(s_.y[1, -1] + w0))
ok('derived: the exchange (u,w)->(c/u,-w) is the half-period shift of the A3 flow', worst < 1e-8, 'worst %.1e' % worst)
# the A3 angle and the A12 parameter are different clocks on the same curve
a_ = 0.3; c_ = 0.25 - a_ * a_; th_ = 1.0
uA3 = 0.5 - a_ * np.cos(th_ + np.pi); D_ = np.sqrt(0.25 - a_**2 * np.cos(th_)**2)
ok('A3 angle + pi is NOT the exchange (u -> 1-u, not c/u)', abs(uA3 - (1 - (0.5 - a_ * np.cos(th_)))) < 1e-12 and abs(uA3 - c_ / (0.5 - a_ * np.cos(th_))) > 1e-3)
# A17(b): frequencies are odd harmonics only under p'' = -kn kw A^2 p; under M q'' + A q = 0 they are sqrt(eigenvalue)
ok('A17: under q" = -A q the frequencies are sqrt(1,3,...,13), not harmonics; under p" = -A^2 p they are 1,3,...,13',
   np.allclose(np.sqrt(np.sort(np.linalg.eigvalsh(A @ A))), want) and not np.allclose(np.sqrt(ev), want))
# A19: work at zero displacement is zero whatever the velocity; nonzero at zero velocity with displacement
wk = lambda k0_, k1_, q_: 0.5 * (k1_ - k0_) * q_**2
ok('A19: switch work vanishes at q = 0 (any velocity), not at zero velocity with q != 0', wk(1.0, 2.5, 0.0) == 0 and wk(1.0, 2.5, 0.4) > 0)
# A0(a): an observation whose classes are not invariant has no reduced rule (counterexample on Z/4 with F = +1)
F4 = lambda g_: (g_ + 1) % 4
pi_bad = lambda g_: 0 if g_ in (0, 1) else 1          # merges 0,1 whose images 1,2 are read differently
pi_good = lambda g_: g_ % 2
inv = lambda pi_: all(pi_(F4(g1)) == pi_(F4(g2)) for g1 in range(4) for g2 in range(4) if pi_(g1) == pi_(g2))
ok('A0(a): invariant classes give a reduced rule; non-invariant classes do not', inv(pi_good) and not inv(pi_bad))
# <F^3> on the triad coset = (3/2) b0b1b2 r0r1r2 cos(psi)  (the origin of the factor 3/4)
F3 = [(lambda psi: ((bm[0]*rh[0]*np.cos(P1) + bm[1]*rh[1]*np.cos(P2) + bm[2]*rh[2]*np.cos(P1+P2+psi))**3).mean())(psi) for psi in (0.0, 1.3)]
ok('coset mean of F^3 = (3/2) b0b1b2 r0r1r2 cos(psi)', all(abs(v_ - 1.5 * bm.prod() * rh.prod() * np.cos(psi)) < 1e-9 for v_, psi in zip(F3, (0.0, 1.3))))
print('\n%d of %d checks passed' % (sum(r[1] for r in res), len(res)))
sys.exit(0 if all(r[1] for r in res) else 1)
