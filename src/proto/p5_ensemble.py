"""Motion study 5: the A12 read as an ensemble. Each return angle is the model's leading-order normal form (42) at zero launch
momentum, for phases drawn at random with the third fixed by the offset; scatter and shift are drawn in their true proportion."""
from lib import *
import nous_panels as NP

NUM, TITLE, T_END = 5, 'what an average brings into reach', 93.0
STAND = 'A12(a), (d)(ii): leading order'
LIMIT = 'Leading order, at zero launch momentum: A12(a), (d)(ii). The parity picture is an analogy.'
A_SURF, ALPHA, NRET = 0.30, 0.03, 1200
_pr = aq.pair_profiles(A_SURF); K, S = aq.shape(_pr['s'], _pr['j'], _pr['g'])['K'], _pr['S']
_rng = np.random.default_rng(12)
_big = _rng.uniform(0, 2 * np.pi, (400000, 2))
angle = lambda ph, psi: aq.normal_form(K, S, 0.0, np.cos(ph[:, 0]) + np.cos(ph[:, 1]) + np.cos(ph[:, 0] + ph[:, 1] + psi), ALPHA)
SIG = angle(_big, 0.0).std()                                     # the spread of single returns
RATIO = abs(aq.read_mean(K, (1, 1, 1), (1, 1, 1), 0.0, ALPHA)) / SIG   # shift over spread, from the paper's mean (44)
assert abs(angle(_big, 0.0).mean() / aq.read_mean(K, (1, 1, 1), (1, 1, 1), 0.0, ALPHA) - 1) < 0.02
N3 = (3 / RATIO) ** 2                                            # returns needed for three standard errors
PH = _rng.uniform(0, 2 * np.pi, (NRET, 2)); JIT = _rng.random(NRET)
RUNS = [(34.0, 56.0, 0.0, 2.2), (59.0, 61.6, math.pi / 3, 1.0), (69.0, 71.6, -math.pi / 3, 1.0), (77.0, 79.6, math.pi / 2, 1.0)]
Z = [angle(PH, r[2]) / SIG for r in RUNS]
CM = [np.cumsum(z) / np.arange(1, NRET + 1) for z in Z]
SE = [np.sqrt(np.maximum(1e-12, np.cumsum(z * z) / np.arange(1, NRET + 1) - m * m) / np.arange(1, NRET + 1)) for z, m in zip(Z, CM)]
CORN = [(b1, b2, b3) for b1 in (0, 1) for b2 in (0, 1) for b3 in (0, 1)]
EVEN = [b for b in CORN if sum(b) % 2 == 0]
for i, j in ((0, 1), (0, 2), (1, 2)): assert sorted((b[i], b[j]) for b in EVEN) == [(0, 0), (0, 1), (1, 0), (1, 1)]   # any two marks: every case once

CAPS = [(1.5, 7.6, 'Three marks obey one rule: an even number of them are on.'),
        (8.2, 14.0, 'Look at any two alone and every case appears equally. The rule lives only in all three.'),
        (15.2, 25.6, 'Three slow oscillations press on a turning pair of water. The third phase is the sum of the others, plus an offset.'),
        (26.2, 33.6, 'No two phases show the offset. Many returns are gathered, and their centre is watched.'),
        (35.0, 44.6, 'Each return lands somewhere in a wide scatter.'),
        (45.4, 57.6, 'The centre of many returns settles. Its uncertainty shrinks until it stands clear of zero.'),
        (58.4, 63.6, 'Turn the offset a sixth of a circle and the shift halves.'),
        (64.2, 68.8, 'Now the opposite offset.'),
        (71.9, 76.4, 'The centre moves the same way. Only the cosine of the offset is read.'),
        (77.2, 82.6, 'At a quarter turn the centre returns to zero.'),
        (83.4, 91.2, 'A relation that no pair holds comes within reach of one reading: on average, and at a cost in returns.')]
STAGES = [(0, 'Encounter: an analogy'), (15.2, 'Encounter: the carrier'), (26.2, 'No pair shows it'), (34.0, 'Realization: accumulation'), (58.4, 'Replay under another offset'),
          (64.2, 'The opposite offset'), (69.0, 'Replay under the opposite offset'), (77.0, 'Control: a quarter turn'), (83.4, 'Formalization')]
VX, VY, VR = 150.0, 148.0, 68.0
AX0, AXZ, AX1, AY, PX = 330.0, 475.0, 620.0, 168.0, 50.0


def cube(c, cx, cy, s, a, proj=0.0, labels=True):
    P = lambda b, f=0.0: (cx + s * (b[0] - 0.5) + 0.42 * s * (b[2] * (1 - f) - 0.5), cy - s * (b[1] - 0.5) - 0.28 * s * (b[2] * (1 - f) - 0.5))
    for p in CORN:
        for q in CORN:
            if p < q and sum(abs(x - y) for x, y in zip(p, q)) == 1: x0, y0 = P(p); x1, y1 = P(q); seg(c, x0, y0, x1, y1, SILVER, 0.35 * a, 0.9)
    for b in CORN:
        x, y = P(b)
        if b in EVEN: xg, yg = P(b, proj); seg(c, x, y, xg, yg, GOLD, 0.5 * a * proj, 1.0, (2, 3)); circ(c, xg, yg, max(2.0, 0.065 * s), GOLD, a, fill=True)
        else: circ(c, x, y, max(1.5, 0.045 * s), SILVER, 0.7 * a, 1.0)
    if labels: text(c, 'an analogy: three marks, an even number on', cx, cy + 0.95 * s, 9.5, SILVER, 0.75 * a, 'c', TFI)


def dialp(c, x, y, ang, lab, col, a, r=13.0):
    circ(c, x, y, r, SILVER, 0.4 * a, 0.9); seg(c, x, y, x + r * math.sin(ang), y - r * math.cos(ang), col, a, 1.6); text(c, lab, x, y + r + 13, 10, SILVER, 0.85 * a, 'c')


def content(c, t, fade, emb):
    # the analogy, then kept in the margin
    k = ss(14.0, 15.4, t)
    if not emb: cube(c, 190 + (46 - 190) * k, 170 + (84 - 170) * k, 96 - 70 * k, fade * (1 - 0.45 * k), ss(8.2, 10.6, t), labels=k < 0.5)   # the analogy is not part of the film
    va = ss(15.2, 16.8, t) * fade
    if va <= 0: return
    # the carrier and its three clocks
    NP.vessel(c, va, VX, VY, VR, VR * NP.ETA, ring=False); NP.streamlines(c, va, 2.6 * t, VX, VY, VR, VR * NP.ETA, surfaces=(0.2, 0.35))
    text(c, 'fast: the turn', VX, VY - VR - 8, 9, SILVER, 0.7 * va, 'c', TFI)
    ri = max([i for i, r in enumerate(RUNS) if t >= r[0]] or [-1])
    n = 0
    if ri >= 0:
        s0, s1, psi_run, pw = RUNS[ri]; n = int(NRET * min(1.0, (t - s0) / (s1 - s0)) ** pw)
    psi_prev = RUNS[ri - 1][2] if ri >= 1 else 0.0
    nxt = RUNS[ri + 1] if ri + 1 < len(RUNS) else None
    psi = (RUNS[ri][2] if ri >= 0 else 0.0)
    if nxt and t > nxt[0] - 1.0: psi = psi + (nxt[2] - psi) * ss(nxt[0] - 1.0, nxt[0] - 0.2, t)
    if n > 0 and n < NRET: p1, p2 = PH[n - 1]
    else: p1, p2 = 0.9 * t, 1.17 * t
    for x, ang, lab, col in ((62, p1, 'φ₁', CYAN), (106, p2, 'φ₂', CYAN), (150, p1 + p2 + psi, 'φ₃', CYAN), (226, psi, 'ψ', VIOLET)):
        dialp(c, x, 257, ang, lab, col, va)
    text(c, 'slow: the oscillations', 106, 236, 9, SILVER, 0.7 * va, 'c', TFI); text(c, 'the offset, set', 226, 236, 9, VIOLET, 0.8 * va, 'c', TFI)
    text(c, 'φ₃ = φ₁ + φ₂ + ψ', 106, 303, 10.5, WH, 0.85 * va * ss(17.5, 19.0, t), 'c')
    # where returns land
    xa = ss(33.2, 34.4, t) * fade
    if xa <= 0: return
    seg(c, AX0, AY, AX1, AY, SILVER, 0.5 * xa, 1.0); seg(c, AXZ, AY - 62, AXZ, AY + 8, SILVER, 0.6 * xa, 0.9, (3, 3))
    text(c, 'reference', AXZ, AY - 68, 9.5, SILVER, 0.8 * xa, 'c'); text(c, 'where each return lands, in units of the spread', AXZ, AY + 34, 9.5, SILVER, 0.7 * xa, 'c', TFI)
    for sgn in (-2, -1, 1, 2): seg(c, AXZ + PX * sgn, AY - 3, AXZ + PX * sgn, AY + 3, SILVER, 0.5 * xa, 0.9)
    counter(c, AX0, 272, 'slower: returns counted', n, WH, xa)
    if n < 1: return
    pa = xa * (1 - (ss(nxt[0] - 1.1, nxt[0] - 0.3, t) if nxt else 0.0))
    z = Z[ri]; xs = AXZ + PX * np.clip(z[:n], -2.88, 2.88); ys = AY - 5 - 50 * JIT[:n]; out = np.abs(z[:n]) > 2.88
    pt = paint(GOLD, 0.5 * pa, fill=True); po = paint(GOLD, 0.22 * pa, fill=True)
    for i in range(n): c.drawCircle(float(xs[i]), float(ys[i]), 1.3, po if out[i] else pt)
    if n < 160: thread(c, VX + VR, VY, xs[n - 1], ys[n - 1], 0.45 * pa, 1.0, GOLD, 0.8)       # the latest return, from the vessel to where it lands
    m, se = CM[ri][n - 1], SE[ri][n - 1]; clear = n >= 8 and abs(m) > 3 * se; col = GOLD if clear else WH
    xm = AXZ + PX * m
    line(c, [(xm - 4, AY + 12), (xm + 4, AY + 12), (xm, AY + 4)], col, pa, 1.0, close=True, fill=True)
    if n >= 8: seg(c, max(AX0, xm - 3 * se * PX), AY + 16, min(AX1, xm + 3 * se * PX), AY + 16, col, 0.9 * pa, 1.6)
    # the same centre, magnified sixfold, with three standard errors either side
    my = 226.0; seg(c, AX0, my, AX1, my, SILVER, 0.3 * xa, 0.8); seg(c, AXZ, my - 9, AXZ, my + 9, SILVER, 0.7 * xa, 0.9, (3, 3))
    text(c, 'the centre and its uncertainty, magnified sixfold', AXZ, my + 24, 9.5, SILVER, 0.7 * xa, 'c', TFI)
    xm6 = AXZ + 6 * PX * m
    if n >= 8:
        seg(c, max(AX0, xm6 - 18 * se * PX), my, min(AX1, xm6 + 18 * se * PX), my, col, 0.95 * pa, 2.2)
        circ(c, min(AX1, max(AX0, xm6)), my, 3.4, col, pa, fill=True)
        if clear: text(c, 'clear of zero', min(AX1 - 30, max(AX0 + 30, xm6)), my - 9, 9.5, GOLD, 0.95 * pa, 'c', TFI)
        elif n > 40: text(c, 'not resolved from zero', AXZ, my - 12, 9.5, WH, 0.85 * pa, 'c', TFI)


if __name__ == '__main__': run(sys.modules[__name__])
