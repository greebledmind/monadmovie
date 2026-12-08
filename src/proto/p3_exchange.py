"""Motion study 3: one exchange, three readings (A14(d); the NOT reading is this production's derivation).
The pendulums obey the model's equation (50); every displacement drawn is propagator(...) applied to the start."""
from lib import *

NUM, TITLE, T_END = 3, 'one exchange, three readings', 77.0
STAND = 'A14(d): proved, ideal model'
LIMIT = 'Exact for k = 8κ/5 after one period: A14(d). The NOT reading is derived here, not in the paper.'
START = np.array([1.0, 0, 0, 0])
assert np.allclose(aq.P_OPEN @ START, [0, 1, 0, 0], atol=1e-12)                       # after one period the states have traded places
assert aq.rail_read(aq.rail_not(aq.rail(0))) == 1 and aq.rail_read(aq.rail_not(aq.rail(1))) == 0   # the same exchange, on a two-vessel bit
_z = aq.propagator(aq.M_W, aq.K_W, aq.KAPPA_W * 1.05, aq.T_W) @ START
LEFT = (0.5 * aq.M_W * _z[2] ** 2 + 0.5 * aq.K_W * _z[0] ** 2) / (0.5 * aq.K_W + 0.5 * aq.KAPPA_W)   # share of the energy still on the sender

RUNS, DUR = [(2.0, 1.0), (17.0, 1.0), (35.0, 1.0), (47.5, 1.0), (58.5, 1.05)], 7.0
CAPS = [(1.5, 9.8, 'Two coupled pendulums. One is set swinging. After one period the other holds all the motion.'),
        (10.5, 15.2, 'What this motion has computed depends on how it is read.'),
        (16.5, 26.5, 'Read as two states: they have traded places.'),
        (27.2, 33.6, 'Now one bit, held by which pendulum swings, under the same motion.'),
        (42.3, 45.8, 'It flips the bit. The same motion is a NOT.'),
        (47.0, 56.6, 'Read as sum and difference: the sum returns and the difference changes sign. Nothing is forgotten, only renamed.'),
        (58.0, 68.2, 'Mistune the coupling by one part in twenty and the exchange is no longer whole: %.0f parts in 1,000 of the energy stay behind.' % (1000 * LEFT)),
        (69.0, 75.6, 'What a motion computes is the motion together with how states are written in and read out.')]
STAGES = [(0, 'Encounter'), (10.5, 'Inquiry'), (16.0, 'Replay under the first reading'), (27.2, 'A second reading'), (34.0, 'Replay under the second reading'),
          (46.5, 'Replay under the third reading'), (57.5, 'Failure: a mistuned coupling'), (68.6, 'Formalization')]
PA, PB, PY, LEN = 118.0, 232.0, 80.0, 120.0
KX0, KX1 = 338.0, 624.0


def state(t):
    k = max([i for i, (s, _) in enumerate(RUNS) if t >= s - 1.0] or [0]); s, tune = RUNS[k]
    x = min(1.0, max(0.0, (t - s) / DUR))
    return k, x, aq.propagator(aq.M_W, aq.K_W, aq.KAPPA_W * tune, x * aq.T_W) @ START


def key(c, i, title, lit, a, emb=False):
    y = 84 + 62 * (i if not emb else (0, None, 1)[i]) + (20 if emb else 0)
    rect(c, KX0, y, KX1, y + 52, GOLD if lit else SILVER, (0.9 if lit else 0.3) * a, 1.3 if lit else 0.8, r=5)
    text(c, title, KX0 + 10, y + 15, 9.5, WH if lit else SILVER, (0.95 if lit else 0.6) * a, tf=TFI)
    return y + 38


def content(c, t, fade, emb):
    k, x, z = state(t)
    pa = fade
    for s, _ in RUNS[1:]: pa *= 1 - win(t, s - 1.5, s - 0.5, 0.45)
    rp = max(win(t, 16.0, 26.8, 0.5), win(t, 34.0, 45.4, 0.5), win(t, 46.5, 56.8, 0.5), win(t, 57.5, 68.4, 0.5))
    replay(c, rp * fade, 14, 58, 322, 304)
    # the apparatus: two pendulums on one bar, joined
    seg(c, PA - 40, PY, PB + 40, PY, SILVER, 0.7 * fade, 1.6)
    text(c, 'A', PA, PY - 9, 10.5, SILVER, 0.85 * fade, 'c'); text(c, 'B', PB, PY - 9, 10.5, SILVER, 0.85 * fade, 'c')
    xa, ya = pend(c, PA, PY, LEN, z[0], CYAN, pa); xb, yb = pend(c, PB, PY, LEN, z[1], CYAN, pa)
    ma = (PA + 0.4 * (xa - PA), PY + 0.4 * (ya - PY)); mb = (PB + 0.4 * (xb - PB), PY + 0.4 * (yb - PY))
    seg(c, ma[0], ma[1], mb[0], mb[1], VIOLET if RUNS[k][1] != 1.0 else SILVER, 0.55 * pa, 1.0, (2, 3))      # the coupling; violet when it has been altered
    # the clock of this picture: one period of the pair
    gx0, gx1, gy = 100.0, 250.0, 268.0
    seg(c, gx0, gy, gx1, gy, SILVER, 0.35 * fade, 1.0); seg(c, gx0, gy, gx0 + (gx1 - gx0) * min(1.0, x), gy, CYAN, 0.9 * pa, 2.2)
    for f in (0, 0.5, 1): seg(c, gx0 + (gx1 - gx0) * f, gy - 4, gx0 + (gx1 - gx0) * f, gy + 4, SILVER, 0.5 * fade, 1.0)
    text(c, 'one period', (gx0 + gx1) / 2, gy + 18, 9.5, SILVER, 0.7 * fade, 'c', TFI)
    if RUNS[k][1] != 1.0:
        text(c, 'coupling raised by 5%', (ma[0] + mb[0]) / 2, PY + 22, 9, VIOLET, 0.9 * pa, 'c', TFI)
        la = win(t, 65.6, 76.0, 0.4) * fade                                            # at one period A should be at rest; it still moves
        arrow(c, xa + 9, ya, xa + 9 + 320 * z[2], ya, WH, 0.95 * la, 1.4, 5)
        text(c, 'A still moves: %.1f%% of the energy is left on it' % (100 * LEFT), PA + 40, PY + LEN + 32, 9.5, WH, 0.9 * la, 'c', TFI)
    # the readings
    ka = ss(10.8, 12.2, t) * fade
    if ka <= 0: return
    text(c, 'how the same motion may be read', (KX0 + KX1) / 2, 76, 9.5, SILVER, 0.7 * ka, 'c', TFI)
    lit = [16.0 <= t < 27.0, 28.0 <= t < 46.0, 46.4 <= t < 57.2]; done = [ss(24.0, 24.8, t), ss(42.0, 42.8, t), ss(54.5, 55.3, t)]
    y = key(c, 0, 'read as two states', lit[0], ka, emb)
    for j, (xx, fa, fb) in enumerate(((KX0 + 34, 1, 0), (KX0 + 164, 0, 1))):
        al = ka * (1.0 if j == 0 else done[0])
        text(c, 'A', xx - 16, y + 4, 10, SILVER, 0.8 * al, 'c'); circ(c, xx, y, 5.5, CYAN, al, 1.2, fill=bool(fa))
        text(c, 'B', xx + 26, y + 4, 10, SILVER, 0.8 * al, 'c'); circ(c, xx + 42, y, 5.5, CYAN, al, 1.2, fill=bool(fb))
    arrow(c, KX0 + 100, y, KX0 + 132, y, SILVER, 0.7 * ka, 1.1, 5)
    if not emb:
      y = key(c, 1, 'read as one bit: 0 if A holds the motion, 1 if B', lit[1], ka)
      text(c, '0', KX0 + 52, y + 6, 17, WH, ka, 'c', TFM); arrow(c, KX0 + 100, y, KX0 + 132, y, SILVER, 0.7 * ka, 1.1, 5); text(c, '1', KX0 + 184, y + 6, 17, GOLD, ka * done[1], 'c', TFM)
    y = key(c, 2, 'read as sum and difference', lit[2], ka, emb)
    text(c, '(s, d)', KX0 + 52, y + 5, 13, WH, ka, 'c'); arrow(c, KX0 + 100, y, KX0 + 132, y, SILVER, 0.7 * ka, 1.1, 5); text(c, '(s, −d)', KX0 + 170, y + 5, 13, GOLD, ka * done[2], 'c')
    s, d = (z[0] + z[1]) / 2, (z[0] - z[1]) / 2; bx = KX1 - 44
    for j, (lab, v) in enumerate((('s', s), ('d', d))):                                  # live values of sum and difference, from the same state
        yy = y - 9 + 13 * j; seg(c, bx - 30, yy, bx + 30, yy, SILVER, 0.3 * ka, 0.8); seg(c, bx, yy, bx + 56 * v, yy, CYAN, 0.9 * ka * (1.0 if lit[2] else 0.45), 2.4)
        text(c, lab, bx - 38, yy + 3.5, 9.5, SILVER, 0.8 * ka, 'c', TFI)
    seg(c, bx, y - 16, bx, y + 11, SILVER, 0.4 * ka, 0.8)


if __name__ == '__main__': run(sys.modules[__name__])
