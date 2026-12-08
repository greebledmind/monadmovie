"""Motion study 6: one motif through NOUS, LOGOS and NOUS. Plate VI of the existing film (its own frames, untouched), the exchange
investigated with the model's pendulums at the plate's geometry, then the plate again in four stages: image, illumination, notation, withdrawal.
The plate still carries the earlier film's coupling values; nothing here claims its dials are the model's."""
from lib import *
import nous_panels as NP

NUM, TITLE, T_END = 6, 'one motif through NOUS, LOGOS and NOUS', 90.0
STAND = 'plate: image · LOGOS: A14(d), ideal model'
LIMIT = 'Exact for k = 8κ/5 after one period: A14(d). The plate keeps the earlier film’s coupling values.'
START = np.array([1.0, 0, 0, 0])
PA, PB, PY, LEN = 270.0, 370.0, 90.0, 130.0                       # the plate's own pivots and length
T1, T2 = 14.0, 60.0
CAPS = [(15.0, 21.4, 'Two pendulums, joined. One is set swinging.'),
        (21.9, 27.2, 'The other begins to take up the motion.'),
        (28.4, 37.6, 'Seen as a sum and a difference, the motion is two simple swings, each at its own rate.'),
        (38.4, 52.0, 'The rates stand as three to two. After one period the sum is home and the difference reversed: the motion has changed hands entirely.'),
        (53.0, 59.2, 'Alter the coupling a little and the hand-over is no longer whole.')]
STAGES = [(0, 'FIRST NOUS · encounter: Plate VI, nothing added'), (T1, 'LOGOS · encounter'), (21.9, 'LOGOS · the other takes up the motion'), (28.0, 'LOGOS · realization: a change of coordinates'),
          (53.0, 'LOGOS · failure'), (T2, 'SECOND NOUS · image'), (67.0, 'SECOND NOUS · illumination, without text'), (76.5, 'SECOND NOUS · one line of notation'),
          (82.5, 'SECOND NOUS · withdrawal')]


def model(t):
    if t < 27.2: x, tune = 0.45 * ss(15.5, 21.5, t) if t < 21.5 else 0.45, 1.0      # eased: a first, partial look
    elif t < 52.6: x, tune = min(1.0, max(0.0, (t - 28.0) / 18.0)), 1.0
    else: x, tune = min(1.0, max(0.0, (t - 53.5) / 5.0)), 1.05
    return x, tune, aq.propagator(aq.M_W, aq.K_W, aq.KAPPA_W * tune, x * aq.T_W) @ START


def mode_dial(c, x, y, turns, lab, a, col=CYAN, r=15.0):
    circ(c, x, y, r, SILVER, 0.4 * a, 0.9); ang = 2 * math.pi * turns
    seg(c, x, y, x + r * math.sin(ang), y - r * math.cos(ang), col, a, 1.6)
    for lap in range(int(turns) + 1):                                              # how far this swing has turned, lap by lap
        f = min(1.0, turns - lap)
        if f > 0: line(c, [(x + (r + 4 + 3 * lap) * math.sin(q), y - (r + 4 + 3 * lap) * math.cos(q)) for q in np.linspace(0, 2 * math.pi * f, 40)], GOLD, 0.85 * a, 1.2)
    if lab: text(c, lab, x, y + r + 20, 9.5, SILVER, 0.8 * a, 'c', TFI)


def logos(c, t, a):
    x, tune, z = model(t)
    pa = a * (1 - win(t, 27.3, 28.3, 0.45)) * (1 - win(t, 52.7, 53.7, 0.45))
    seg(c, PA - 60, PY, PB + 60, PY, SILVER, 0.7 * a, 1.5)
    xa, ya = pend(c, PA, PY, LEN, z[0], CYAN, pa); xb, yb = pend(c, PB, PY, LEN, z[1], CYAN, pa)
    seg(c, xa, ya, xb, yb, VIOLET if tune != 1.0 else SILVER, 0.5 * pa, 1.0, (2, 3))
    ma = ss(28.2, 29.6, t) * a
    if ma > 0:                                                                     # the same state in other coordinates: sum and difference
        s, d = (z[0] + z[1]) / 2, (z[0] - z[1]) / 2
        seg(c, 192, 157, 236, 157, SILVER, 0.5 * ma, 0.9, (3, 3)); text(c, 'the same state, renamed', 122, 84, 9.5, SILVER, 0.75 * ma, 'c', TFI)
        for yy, turns, lab, v in ((118.0, x, 'sum', s), (196.0, 1.5 * x, 'difference', d)):
            mode_dial(c, 100, yy, turns if tune == 1.0 else 0.0, lab, ma * (1.0 if tune == 1.0 else 0.4))
            seg(c, 136, yy, 184, yy, SILVER, 0.3 * ma, 0.8); seg(c, 160, yy - 5, 160, yy + 5, SILVER, 0.5 * ma, 0.8); seg(c, 160, yy, 160 + 46 * v, yy, CYAN, 0.95 * ma, 2.4)
        if tune == 1.0: text(c, '3 : 2', 100, 252, 13, WH, 0.9 * ma * ss(38.4, 39.8, t), 'c')
    if tune != 1.0:
        la = win(t, 58.4, 60.4, 0.4) * a
        arrow(c, xa + 9, ya, xa + 9 + 320 * z[2], ya, WH, 0.95 * la, 1.4, 5); text(c, 'still moving', xa - 4, ya + 24, 9.5, WH, 0.9 * la, 'c', TFI)
        text(c, 'coupling raised by 5%', (PA + PB) / 2, PY - 12, 9, VIOLET, 0.9 * pa, 'c', TFI)
    gx0, gx1, gy = 245.0, 395.0, 262.0
    seg(c, gx0, gy, gx1, gy, SILVER, 0.35 * a, 1.0); seg(c, gx0, gy, gx0 + (gx1 - gx0) * x, gy, CYAN, 0.9 * pa, 2.2)
    for f in (0, 0.5, 1): seg(c, gx0 + (gx1 - gx0) * f, gy - 4, gx0 + (gx1 - gx0) * f, gy + 4, SILVER, 0.5 * a, 1.0)
    text(c, 'one period', (gx0 + gx1) / 2, gy + 18, 9.5, SILVER, 0.7 * a, 'c', TFI)


def grab(t):
    mod = sys.modules[__name__]
    lf = ss(T1 - 0.6, T1 + 0.6, t) * (1 - ss(T2 - 0.6, T2 + 0.6, t))               # how far the picture is LOGOS
    if t < T1 + 0.6: o = 97.0 + 7.2 * min(1.0, t / (T1 - 0.4))                     # first NOUS: the plate's own frames, to the hand-over
    elif t < 67.0: o = 99.0 + 5.0 * min(1.0, max(0.0, (t - T2) / 6.6))             # the image again
    else: o = 104.0 + 1.0 * ss(82.5, 88.5, t)
    c = NP.base_canvas(SURF, o)
    if lf > 0:
        c.saveLayerAlpha(None, int(255 * lf)); ground(c, 0.25); c.restore()
        logos(c, t, lf); captions(c, t, CAPS, lf); text(c, LIMIT, W - 14, 20, 9.5, SILVER, 0.7 * lf, 'r', TFI)
    il = win(t, 67.3, 83.4, 0.9) if t > T2 else 0.0
    if il > 0:                                                                     # illumination: what LOGOS found, lit inside the image, no words
        dim(c, 0.25 * il)
        circ(c, 270, 220, 11, GOLD, 0.9 * il, 1.2); circ(c, 433, 208, 11, GOLD, 0.9 * il, 1.2)        # one at rest, one holding all
        p = skia.Path(); p.moveTo(284, 226); p.quadTo(352, 262, 422, 220); c.drawPath(p, paint(GOLD, 0.8 * il, 1.3)); arrow(c, 414, 226, 423, 219, GOLD, 0.8 * il, 1.3, 5)
        seg(c, 192, 157, 236, 157, SILVER, 0.5 * il, 0.9, (3, 3))                  # beside the image, tied by a dashed link: structural, not identical
        k = ss(67.6, 74.0, t)
        mode_dial(c, 100, 118, 1.0 * k, '', il, GOLD); mode_dial(c, 100, 196, 1.5 * k, '', il, GOLD)
        for yy, v in ((118.0, 0.5 * math.cos(2 * math.pi * k)), (196.0, 0.5 * math.cos(3 * math.pi * k))):
            seg(c, 136, yy, 184, yy, SILVER, 0.3 * il, 0.8); seg(c, 160, yy - 5, 160, yy + 5, SILVER, 0.5 * il, 0.8); seg(c, 160, yy, 160 + 46 * v, yy, GOLD, 0.95 * il, 2.4)
    NP.notate(c, '3 : 2 — after one period each holds the other’s state', win(t, 76.5, 82.8, 0.6), y=318.0)
    dim(c, 1 - ss(0, 1.2, t) * (1 - ss(T_END - 1.4, T_END, t)))
    slugbar(c, mod, t)
    return SURF.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)


if __name__ == '__main__': run(sys.modules[__name__], grab)
