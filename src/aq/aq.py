"""Shared models for NOUS - LOGOS - NOUS.
Scientific source: Aquarius: Exact Reading and Writing in a Closed Circulation, v2.2.0 (theorem tags in comments).
All three rendering policies draw from these functions; none keeps numbers of its own."""
import itertools
import numpy as np
from scipy import integrate, special, linalg

# ------------------------------------------------------------------ circulation (A1 - A5)
def psi(u, w):                       # A1: normalised streamfunction
    return u * (1 - u - w * w)

def flow(t, s):                      # A3: meridional system in normalised time
    u, w = s
    return [2 * u * w, 1 - 2 * u - w * w]

def period(a):                       # A3 (9): elliptic form of the period of a turn
    return 2 / np.sqrt(0.5 + a) * special.ellipk(2 * a / (0.5 + a))

def chart(a, th):                    # A3: circle chart, angle theta (NOT the A12 parameter)
    u = 0.5 - a * np.cos(th)
    return u, a * np.sin(th) / np.sqrt(u)

def turn(a, n=480):
    """One full turn sampled uniformly in TIME: arrays u, w, v=w*sqrt(u) (n+1 points) and the period."""
    P = period(a)
    sol = integrate.solve_ivp(flow, [0, P], [0.5 - a, 0.0], t_eval=np.linspace(0, P, n + 1), rtol=1e-11, atol=1e-13)
    u, w = sol.y
    return u, w, w * np.sqrt(u), P

def exchange(u, w, a):               # A12(b) (40): the constituent exchange of the pair
    return (0.25 - a * a) / u, -w

def paired(a, th):                   # A12 Definition 7.2 (31): paired chart, parameter vartheta
    c = 0.25 - a * a
    D = np.sqrt(0.25 - a * a * np.cos(th) ** 2)
    return np.sqrt(c) * (1 - 2 * a * np.cos(th)) / (2 * D), a * np.sin(th) / np.sqrt(D * (D + np.sqrt(c)))

# Production choice (user, 6 Dec): the home vessel is the sphere, half-height / radius = 1 (the classical Hill vortex of A1).
# The paper names no proportion; 0.8 was the earlier working value. K depends on this number; nothing in A0-A20 else does here.
HOME = 1.0

def _metric(a, th, R, Hc, mp):       # (32) paired parcel metric, with exact derivatives of the chart
    c = 0.25 - a * a
    rc = np.sqrt(c)
    D = np.sqrt(0.25 - a * a * np.cos(th) ** 2)
    ua = rc * (1 - 2 * a * np.cos(th)) / (2 * D)
    dua = ua * a * np.sin(th) / (2 * D * D)
    Dp = a * a * np.cos(th) * np.sin(th) / D
    q = D * (D + rc)
    dwa = a * np.cos(th) / np.sqrt(q) - 0.5 * a * np.sin(th) * (2 * D + rc) * Dp / q ** 1.5
    return mp * (R * R * (ua + c / ua) * dua ** 2 / (4 * ua * ua) + 2 * Hc * Hc * dwa ** 2), ua

def pair_profiles(a, R=1.0, Hc=None, mp=1.0, n=40001):
    """Arc length s, inertia j(s) and geometric coupling g(s) of the paired turn (41). H/R is a production choice (HOME)."""
    Hc = HOME if Hc is None else Hc
    th = np.linspace(0, 2 * np.pi, n)
    M, ua = _metric(a, th, R, Hc, mp)
    c = 0.25 - a * a
    s = integrate.cumulative_trapezoid(np.sqrt(M), th, initial=0)
    return dict(th=th, s=s, S=s[-1], j=(ua + c / ua) / (mp * R * R * c), g=-a * np.cos(th), M=M)

def shape(s, j, g):
    """Shape scalars of Definition 7.1: K (26), Q_g (27 with G = g), D (28)."""
    ct = integrate.cumulative_trapezoid
    chi = -s * s * j + 2 * ct(s * j, s, initial=0)
    K = np.trapezoid(j * g * (s * chi + ct(chi, s, initial=0)), s)
    Lg = s * j * g - ct(j * g, s, initial=0)
    Qg = np.trapezoid(j * (ct(Lg, s, initial=0) + s * Lg - 0.5 * g * chi), s)
    return dict(K=K, Qg=Qg, D=-np.trapezoid(chi, s), chi=chi)

def dtheta_na(s, j, g, mu, F, alpha=1.0):        # (29), (30): leading non-affine return angle, by its integral
    ct = integrate.cumulative_trapezoid
    Pm = 0.5 * j * (mu + F * s) ** 2 - F * ct(j * (mu + F * s), s, initial=0)
    return alpha ** 6 * np.trapezoid(j * g * ((mu + F * s) * Pm + F * ct(Pm, s, initial=0)), s)

def normal_form(K, S, mu, F, alpha=1.0):         # (42): the same angle in cubic normal form
    return -alpha ** 6 * (K / S) * F * F * (mu + S * F / 2)

def seam_force(b, rho, phi):                     # Definition 7.2: F = sum b rho cos(phi)
    return float(np.sum(np.asarray(b) * np.asarray(rho) * np.cos(phi)))

def triad(phi1, phi2, psi_):                     # the coset with triple relation psi
    return np.array([phi1, phi2, phi1 + phi2 + psi_])

def read_mean(K, b, rho, psi_, alpha=1.0):       # (44): ensemble mean at zero launch momentum
    return -0.75 * K * np.prod(b) * np.prod(rho) * alpha ** 6 * np.cos(psi_)

def write_c3(K, S, b, rho, alpha=1.0):           # (45): leading torsion response of the connected third cumulant
    r = np.asarray(rho) ** 2
    return K / (2 * S) * np.prod(b) * (r[0] * r[1] + r[0] * r[2] + r[1] * r[2]) * alpha ** 5

def c3_quadrature(b, rho, Qg, alpha, um, vm, sig, shifted=True, N=24):
    """(34)-(36) evaluated directly on the three-torus: C3(A0, dA) for the shifted or the unshifted tangent."""
    ph = (np.arange(N) + 0.5) * 2 * np.pi / N
    P = np.stack(np.meshgrid(ph, ph, ph, indexing='ij'))
    b, rho = np.asarray(b), np.asarray(rho)
    F = sum(b[m] * rho[m] * np.cos(P[m]) for m in range(3))
    A = [rho[m] * np.exp(-1j * P[m]) for m in range(3)]
    dA = []
    for m in range(3):
        d = -alpha ** 5 * b[m] * F * F * Qg + 1j * A[m] * sum(um[m, k] * np.cos(P[k]) + vm[m, k] * np.sin(P[k]) for k in range(3)) + sig[m]
        if not shifted:
            d = d + alpha ** 5 * b[m] * F * F * Qg
        dA.append(d - d.mean())
    return (dA[0] * A[1] * A[2] + A[0] * dA[1] * A[2] + A[0] * A[1] * dA[2]).mean()

def return_angles(a, alpha, mu, b, rho, phi, om=(1.0, 1.3, 2.3), R=1.0, Hc=None, mp=1.0):
    """A12(a) by direct integration of (37) at zero torsion and V = 0: (true return angle, affine reference).
    Integrated in the chart parameter, where j, g and the metric are explicit."""
    Hc = HOME if Hc is None else Hc
    c = 0.25 - a * a
    b, rho, om = np.asarray(b, float), np.asarray(rho, float), np.asarray(om, float)
    H0 = 0.5 * np.sum(rho ** 2)
    def rhs(th, y):
        M, ua = _metric(a, th, R, Hc, mp)
        ds = np.sqrt(M)
        j = (ua + c / ua) / (mp * R * R * c)
        g = -a * np.cos(th)
        out = np.empty(18)
        for k, aff in ((0, False), (9, True)):
            q, p = y[k], y[k + 1]
            A = y[k + 2:k + 8:2] + 1j * y[k + 3:k + 8:2]
            if aff:
                iv = alpha
            else:
                Eint = 0.5 * j * p * p + 0.5 * np.sum(np.abs(A) ** 2)
                iv = 1.0 / np.sqrt(alpha ** -2 - 2 * (Eint - H0))
            dq = j * p * iv
            dA = -1j * om * A * iv - b * j * p * iv
            out[k] = dq * ds
            out[k + 1] = np.sum(b * A.real) * iv * ds
            out[k + 2:k + 8:2] = dA.real * ds
            out[k + 3:k + 8:2] = dA.imag * ds
            out[k + 8] = g * dq * ds
        return out
    A0 = rho * np.exp(-1j * np.asarray(phi))
    y0 = np.zeros(18)
    for k in (0, 9):
        y0[k + 1] = alpha * mu
        y0[k + 2:k + 8:2] = A0.real
        y0[k + 3:k + 8:2] = A0.imag
    sol = integrate.solve_ivp(rhs, [0, 2 * np.pi], y0, method='DOP853', rtol=1e-13, atol=1e-18)
    return sol.y[8, -1], sol.y[17, -1]

# ------------------------------------------------------------------ ring of twelve (A9, A17)
G1, G3, G5 = (4 + 2 * 3 ** 0.5) / 3, 1 / 3, (4 - 2 * 3 ** 0.5) / 3

def ring_matrix(g=(G1, G3, G5)):                 # A17: stiffness circulant, couplings at distances 1, 3, 5
    A = np.zeros((12, 12))
    for i in range(12):
        A[i, i] = 1 + 2 * sum(g)
        for d, gk in zip((1, 3, 5), g):
            A[i, (i + d) % 12] -= gk
            A[i, (i - d) % 12] -= gk
    return A

def ring_levels():                               # A17(a): spatial eigenvalues by Fourier mode m
    return np.array([2 * min(m, 12 - m) + 1 for m in range(12)])

# ------------------------------------------------------------------ exact exchange (A14(d))
def pair_propagator(M=1.0, kappa=0.5, T=None):
    k = 8 * kappa / 5                            # k = (8/5) kappa gives modes in ratio 3 : 2
    L = np.array([[0, 0, 1, 0], [0, 0, 0, 1], [-(k + kappa) / M, kappa / M, 0, 0], [kappa / M, -(k + kappa) / M, 0, 0]])
    T = 2 * np.pi / np.sqrt(k / M) if T is None else T
    return linalg.expm(L * T)

def exchange_motion(x):
    """Displacements of two vessels tuned 3:2, started as (1, 0); x = fraction of the period T. At x = 1 they are (0, 1)."""
    s, d = 0.5 * np.cos(2 * np.pi * x), 0.5 * np.cos(3 * np.pi * x)
    return s + d, s - d

# ------------------------------------------------------------------ junction and network (A10, A13, A14)
def level(x1, x2):                               # A10(a): junction level in units of the step
    return (x1 + x2) / 3

def gate(x1, x2, beta):                          # A10(b),(c): strict threshold at bias beta (units of the step)
    return int(level(x1, x2) < beta)

NAND_WINDOW, NOR_WINDOW = (1 / 3, 2 / 3), (0.0, 1 / 3)   # half-open: (lo, hi]

def nand(x, y):
    return gate(x, y, 0.5)

def mux(s, x0, x1):                              # (49): four junctions in the NAND window
    return nand(nand(x0, nand(s, s)), nand(x1, s))

def U(program, x):                               # A13: fixed network; program[v] set by bias, x the input word
    wires = list(program)
    for bit in x:
        wires = [mux(bit, wires[2 * i], wires[2 * i + 1]) for i in range(len(wires) // 2)]
    return wires[0]

def cswap(c, x0, x1):                            # A14(a)
    return (c, x1, x0) if c else (c, x0, x1)

def S_run(wires, x, reverse=False):              # A14(b): same wiring with controlled swaps; permutes the wires
    w = list(wires)
    n = len(x)
    stages = range(n)
    for h in (reversed(stages) if reverse else stages):
        step = 1 << h
        for i in range(0, len(w), 2 * step):
            _, w[i], w[i + step] = cswap(x[h], w[i], w[i + step])
    return w

def compute_copy_uncompute(program, x, y):       # A14(c): (p, y) -> (p, y xor f(x)), its own inverse
    w = S_run(program, x)
    y2 = y ^ w[0]
    return S_run(w, x, reverse=True), y2

# ------------------------------------------------------------------ the network in water (A15), and what one exchange means
def propagator(M, k, kappa, T):                  # (50): two vessels of stiffness k joined by a channel of coupling kappa, run for T
    L = np.array([[0, 0, 1, 0], [0, 0, 0, 1], [-(k + kappa) / M, kappa / M, 0, 0], [kappa / M, -(k + kappa) / M, 0, 0]])
    return linalg.expm(L * T)

M_W, KAPPA_W = 1.0, 0.5
K_W = 8 * KAPPA_W / 5                            # the paper's example: M = 1, kappa = 1/2, k = 4/5
T_W = 2 * np.pi / np.sqrt(K_W / M_W)
P_OPEN, P_CLOSED = propagator(M_W, K_W, KAPPA_W, T_W), propagator(M_W, K_W, 0.0, T_W)

def exchange_states(v1, v2, open_=True):         # A14(d): each v is (displacement, velocity); open: exchanged, closed: returned
    z = (P_OPEN if open_ else P_CLOSED) @ np.array([v1[0], v2[0], v1[1], v2[1]])
    return np.array([z[0], z[2]]), np.array([z[1], z[3]])

def rail(bit, x=(0.0, 1.0)):                     # A15: one bit on two vessels; bit b puts the state x on rail b and leaves the other at rest
    w = np.zeros((2, 2)); w[bit] = x
    return w

def rail_read(w, tol=1e-9):                      # decoding: which rail holds the moving water (None when neither or both)
    on = np.abs(w).sum(axis=1) > tol
    return int(on[1]) if on.sum() == 1 else None

def water_swap(wa, wb, c):                       # A15: rail 0 joined to rail 0, rail 1 to rail 1; the channels are open when c = 1
    a0, b0 = exchange_states(wa[0], wb[0], bool(c)); a1, b1 = exchange_states(wa[1], wb[1], bool(c))
    return np.array([a0, a1]), np.array([b0, b1])

def rail_not(w):                                 # production derivation from A14(d) and the encoding of A15 (not stated in the paper):
    r0, r1 = exchange_states(w[0], w[1], True)   # exchange the two rails of ONE bit. On vessel states, a swap; on the encoded bit, NOT.
    return np.array([r0, r1])

def W_run(wires, x, reverse=False):              # A15(b): S_n with a water swap in place of every controlled swap
    w = [v.copy() for v in wires]
    stages = range(len(x))
    for h in (reversed(stages) if reverse else stages):
        step = 1 << h
        for i in range(0, len(w), 2 * step):
            w[i], w[i + step] = water_swap(w[i], w[i + step], x[h])
    return w

def water_energy(wires):                         # A15(c)
    return float(sum(0.5 * M_W * v[1] ** 2 + 0.5 * K_W * v[0] ** 2 for w in wires for v in w))

def exchange_leak(rel):                          # production: energy left on the sending vessel when the coupling is off by a fraction rel
    P = propagator(M_W, K_W, KAPPA_W * (1 + rel), T_W)
    z = P @ np.array([0.0, 0.0, 1.0, 0.0])       # vessel 1 at zero displacement, unit velocity; vessel 2 at rest
    return float(0.5 * M_W * z[2] ** 2 + 0.5 * K_W * z[0] ** 2) / 0.5

# ------------------------------------------------------------------ arithmetic and contraction (A0)
def split12(n):                                  # A0(d)
    return n % 3, n % 4

def join12(r3, r4):
    return (4 * r3 + 9 * r4) % 12

def has_reduced_rule(states, F, pi):             # A0(a): classes of pi invariant under F
    return all(pi(F(g1)) == pi(F(g2)) for g1 in states for g2 in states if pi(g1) == pi(g2))

# ------------------------------------------------------------------ named events (shared by the three films)
EVENTS = [
    ('RING_OPEN', 'The ring has opened around the point', 'none'),
    ('EXCHANGE_1', 'The pair has traded places once (half a period of the turn)', 'A12(b)'),
    ('EXCHANGE_2', 'The pair is back where it began (one period)', 'A12(b)'),
    ('SIXTEEN', 'The sixteenth corner has appeared', 'counting'),
    ('GATHERED', 'The sixteen have gathered back to one', 'A13 by correspondence'),
    ('LAST_SOLID', 'The fifth solid has closed', 'classical'),
    ('VESSEL_IN', 'The vessel is first seen, holding the torus', 'A1'),
    ('TWELFTH', 'The count round twelve has completed one cycle', 'A0(d)'),
    ('WINDING_CLOSED', 'The winding has closed on itself', 'A5'),
    ('DIAGONAL', 'The operator has settled on its diagonal', 'A9, A17(a)'),
    ('SWAPPED', 'The two vessels have exchanged their states (one period of the slower mode)', 'A14(d)'),
    ('TURNING', 'The water has begun to turn', 'A7(a), as a tendency'),
    ('MEETING', 'Three ways meet and the level settles', 'A10(a)'),
    ('TRIAD_ON', 'Three oscillations are present on the ring', 'Definition 7.2'),
    ('SEAM_RETURN', 'The sheaf of pairs is back at the seam', 'A12(a), (d)(ii)'),
    ('COPY', 'The copy is made', 'A14(c)'),
    ('UNCOMPUTED', 'Everything but the copy has been withdrawn', 'A14(c)'),
    ('POINT', 'Only the point remains', 'none'),
]
