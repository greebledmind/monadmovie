"""Motion study 1 (prototype, not part of the animatic): A0(a), a kept state that runs by itself, and one that cannot.
Every position drawn is computed from the model: twelve states, the step g -> g + 5, two readings.
Run: python3 p1_contraction.py render out.mp4   |   python3 p1_contraction.py stills out.jpg"""
import sys, math, os
import numpy as np, skia
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import aq
from core import *

N, STEP = 12, 5
F = lambda g: (g + STEP) % N
pi3 = lambda g: g % 3                         # reading one: which of three squares
half = lambda g: int(g >= 6)                  # reading two: upper (0..5) or lower (6..11)
Fbar = {pi3(g): pi3(F(g)) for g in range(N)}  # the reduced rule, read off the model
assert aq.has_reduced_rule(range(N), F, pi3) and not aq.has_reduced_rule(range(N), F, half)
assert all(Fbar[r] == (r + 2) % 3 for r in range(3))

T_END = 58.0
DX, DY, R = 226.0, 158.0, 96.0
SX, SY, SR = 506.0, 150.0, 30.0
WH = (255, 255, 255)
DASH = (None, (7, 4), (1.5, 4))
SURF = skia.Surface(W, FH)

# every step of the dial: (start, duration). Four seen on one state, one on all, three hidden, one under the second reading
STEPS = [(3.0, 0.9), (4.5, 0.9), (6.0, 0.9), (7.5, 0.9), (24.5, 2.5), (30.2, 0.8), (31.3, 0.8), (32.4, 0.8), (43.5, 2.5)]
P = lambda t: sum(ss(a, a + d, t) for a, d in STEPS)
# the small dial is advanced by its own rule at the same instants from the realization on
P_small = lambda t: sum(ss(a, a + d, t) for a, d in STEPS[5:8])

CAPS = [(1.5, 8.6, 'A dial of twelve states. One step carries the state five places on.'),
        (9.2, 14.6, 'A reading keeps less: only which of three squares the state lies on.'),
        (15.2, 19.8, 'What the reading keeps: three places, one for each square.'),
        (20.4, 24.2, 'Every state takes the step at once, and each square is carried with it.'),
        (27.2, 30.6, 'Each square lands whole on a square. The three have a rule of their own.'),
        (31.0, 36.4, 'Run alone while the dial is hidden, the rule still agrees with it.'),
        (36.9, 40.2, 'Another reading: upper half or lower.'),
        (40.6, 43.3, 'The same step again, on the upper half.'),
        (47.0, 51.2, 'It breaks. Two states that read alike now read differently: no rule exists.'),
        (51.7, 57.2, 'What a reading keeps can run by itself exactly when each class is carried into one class.')]
STAGES = [(0, 'Encounter'), (15.0, 'Inquiry'), (20.4, 'Every state at once'), (24.5, 'Realization'), (29.6, 'Verification'), (36.6, 'A second reading: failure'), (51.4, 'Formalization')]


def ang(k): return math.radians(-165.0 + 30.0 * k)
def pos(k, r=R): return DX + r * math.cos(ang(k)), DY + r * math.sin(ang(k))
def spos(q): a = math.radians(-90.0 + 120.0 * q); return SX + SR * math.cos(a), SY + SR * math.sin(a)


def poly(c, pts, col, a, w, dash=None):
    for i in range(len(pts)):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        seg(c, x0, y0, x1, y1, col, a, w, dash)


def squares(c, shift, a, col=GOLD, w=1.7, lit=None):
    for j in range(3):
        al = a * (1.0 if lit is None or lit == j else 0.55)
        poly(c, [pos(j + 3 * m + shift, R - 9) for m in range(4)], col, al, w if col == GOLD else 0.8, DASH[j] if col == GOLD else None)


def arc(c, k0, k1, r, col, a, w, dy_up=0.0, dy_dn=0.0, which=None, dash=None):
    """Arc from position k0 to k1 (in dial steps). Points above the dividing line can be shifted apart from those below."""
    ks = np.linspace(k0, k1, 140); up, dn = [], []
    for k in ks:
        x, y = pos(k, r)
        (up if y < DY else dn).append((x, y))
    for pts, dy, name in ((up, dy_up, 'up'), (dn, dy_dn, 'dn')):
        if len(pts) > 1 and which in (None, name):
            if dash:
                for i in range(0, len(pts) - 1, 6): line(c, [(x, y + dy) for x, y in pts[i:i + 4]], col, a, w)
            else: line(c, [(x, y + dy) for x, y in pts], col, a, w)


def small3(c, a, rule, lit_q=None, lit_a=1.0):
    if a <= 0: return
    text(c, 'what the reading keeps', SX, SY - SR - 30, 9.5, SILVER, 0.75 * a, 'c', TFI)
    circ(c, SX, SY, SR, SILVER, 0.22 * a, 0.9)
    for j in range(3):
        x, y = spos(j); circ(c, x, y, 3.2, GOLD, 0.9 * a, 1.2)
        gx, gy = SX + (SR + 19) * math.cos(math.radians(-90 + 120 * j)), SY + (SR + 19) * math.sin(math.radians(-90 + 120 * j))
        poly(c, [(gx - 5, gy), (gx, gy - 5), (gx + 5, gy), (gx, gy + 5)], GOLD, 0.95 * a, 1.4, DASH[j])
        if rule > 0:
            x1, y1 = spos(Fbar[j]); ux, uy = x1 - x, y1 - y; L = math.hypot(ux, uy); ux /= L; uy /= L; nx, ny = -uy * 5, ux * 5
            arrow(c, x + ux * 8 + nx, y + uy * 8 + ny, x + ux * (8 + (L - 16) * rule) + nx, y + uy * (8 + (L - 16) * rule) + ny, GOLD, 0.6 * a * rule, 1.0, 4)
    if lit_q is not None:
        x, y = spos(lit_q); circ(c, x, y, 9, GOLD, 0.22 * a * lit_a, fill=True); circ(c, x, y, 4.6, GOLD, a * lit_a, fill=True)


def small2(c, a, arrows):
    if a <= 0: return
    text(c, 'what the reading keeps', SX, SY - SR - 30, 9.5, SILVER, 0.75 * a, 'c', TFI)
    yu, yl = SY - 22, SY + 34
    circ(c, SX, yu, 4.6, GOLD, a, fill=True); text(c, 'upper', SX - 14, yu + 3.5, 9.5, SILVER, 0.8 * a, 'r')
    circ(c, SX, yl, 3.2, GOLD, 0.9 * a, 1.2); text(c, 'lower', SX - 14, yl + 3.5, 9.5, SILVER, 0.8 * a, 'r')
    if arrows > 0:
        arrow(c, SX, yu + 9, SX, yu + 9 + (yl - yu - 18) * arrows, SILVER, 0.9 * a * arrows, 1.2, 5)                 # upper -> lower
        p = skia.Path(); p.moveTo(SX + 7, yu - 4); p.cubicTo(SX + 40, yu - 26, SX + 40, yu + 22, SX + 9, yu + 5)     # upper -> upper
        c.drawPath(p, paint(SILVER, 0.9 * a * arrows, 1.2)); arrow(c, SX + 15, yu + 8.6, SX + 9, yu + 5, SILVER, 0.9 * a * arrows, 1.2, 5)
        text(c, 'two ways out of one state', SX, yl + 30, 9.5, WH, 0.85 * a * arrows, 'c', TFI)


def content(c, t, fade, emb):
    p = P(t); cy_k = STEP * p                                         # the followed state, in dial steps
    # the fold retained from the realization before, as a small engraving in the margin
    fx, fy = 44, 62
    poly(c, [(fx - 14, fy - 14), (fx + 14, fy - 14), (fx + 14, fy + 14), (fx - 14, fy + 14)], GOLD, 0.45 * fade, 1.0); seg(c, fx - 14, fy + 14, fx + 14, fy - 14, GOLD, 0.45 * fade, 1.0, (3, 3))
    text(c, 'the fold', fx, fy + 28, 8.5, SILVER, 0.5 * fade, 'c', TFI)

    r1 = ss(9.2, 10.8, t) * (1 - ss(36.6, 37.6, t))                   # reading one visible
    r2 = ss(37.2, 38.6, t)                                            # reading two visible
    allv = ss(20.4, 21.4, t)                                          # every state visible
    veil = ss(29.6, 30.0, t) * (1 - ss(33.5, 34.0, t))

    circ(c, DX, DY, R, SILVER, 0.30 * fade, 0.9)
    for k in range(N): x, y = pos(k); circ(c, x, y, 1.4, SILVER, 0.45 * fade, fill=True)
    text(c, 'the dial', DX, DY + R + 34, 9.5, SILVER, 0.6 * fade, 'c', TFI)

    # reading one: three squares. During the step on every state the gold squares are carried; hairline ghosts stay behind
    if r1 > 0:
        carried = ss(24.5, 27.0, t) * STEP if t < 27.6 else 0.0        # after landing the three squares are the same three squares
        if 24.5 <= t < 27.6: squares(c, 0.0, 0.5 * r1 * fade, SILVER)
        land = win(t, 26.9, 28.2, 0.3)
        squares(c, carried, (0.85 + 0.15 * land) * r1 * fade * (1 - 0.6 * veil), GOLD, 1.7 + 0.8 * land, lit=None if t >= 20.4 else pi3(round(cy_k) % N))
    # reading two: the dividing line and the two halves
    if r2 > 0:
        seg(c, DX - R - 26, DY, DX + R + 26, DY, SILVER, 0.4 * r2 * fade, 0.9, (4, 4))
        text(c, 'upper', DX - R - 30, DY - 6, 9, SILVER, 0.7 * r2 * fade, 'r'); text(c, 'lower', DX - R - 30, DY + 13, 9, SILVER, 0.7 * r2 * fade, 'r')
        rot = ss(43.5, 46.0, t) * STEP; brk = ss(46.0, 46.8, t)
        arc(c, -0.33, 5.33, R + 12, SILVER, 0.30 * r2 * fade * ss(43.5, 44.2, t), 0.8)               # where the upper half was
        arc(c, 5.67, 11.33, R + 12, GOLD, 0.35 * r2 * fade * (1 - ss(43.5, 44.5, t)), 1.2, dash=True)  # the lower half, at rest only
        arc(c, -0.33 + rot, 5.33 + rot, R + 12, GOLD, r2 * fade, 2.0, dy_up=-10 * brk, dy_dn=10 * brk)  # the upper half, carried by the step
        if brk > 0:                                                    # the break, where the carried class meets the line
            bx, by = pos(5.5, R + 12)
            for s in (-1, 1): seg(c, bx - 5, by + s * 3, bx + 5, by + s * 9 * brk, WH, 0.9 * brk * fade, 1.3)
            circ(c, bx, by, 16 * win(t, 46.0, 47.0, 0.4), WH, 0.5 * win(t, 46.0, 47.0, 0.4) * fade, 1.0)

    # the states
    for i in range(N):
        k = i + STEP * p
        x, y = pos(k)
        if i == 0:
            circ(c, x, y, 10, CYAN, 0.18 * fade * (1 - veil), fill=True); circ(c, x, y, 4.6, CYAN, fade * (1 - 0.92 * veil), fill=True)
        elif allv > 0:
            second = (i == 8) and r2 > 0                               # a second state that reads 'upper' with the followed one
            circ(c, x, y, 3.0, WH if second else SILVER, (0.95 if second else 0.8) * allv * fade * (1 - 0.92 * veil), fill=True)
            if second: circ(c, x, y, 7.5, WH, 0.7 * r2 * fade, 1.0)
    if r2 > 0:
        x, y = pos(STEP * p); circ(c, x, y, 7.5, CYAN, 0.7 * r2 * fade, 1.0)
    if veil > 0:
        rect(c, DX - R - 20, DY - R - 20, DX + R + 20, DY + R + 20, INK, 0.55 * veil, fill=True)
        text(c, 'the dial runs on, unseen', DX, DY + 4, 10.5, SILVER, 0.8 * veil, 'c', TFI)

    # what the reading keeps
    s3 = ss(15.2, 16.6, t) * (1 - ss(36.6, 37.6, t))
    if s3 > 0:
        rule = ss(27.4, 29.2, t)
        q0 = pi3(round(STEP * P(29.0)) % N)                            # the class of the followed state when the small dial is started
        q = q0 + 2 * P_small(t)                                        # advanced by its own rule only
        small3(c, s3 * fade, rule, q if t > 27.6 else None, ss(27.6, 28.6, t))
        th = win(t, 34.2, 36.5, 0.5)                                   # the comparison: the followed state's class against the small dial
        if th > 0:
            assert pi3(round(STEP * P(t)) % N) == round(q) % 3
            x0, y0 = pos(STEP * P(t)); x1, y1 = spos(q)
            seg(c, x0, y0, x1, y1, GOLD, 0.8 * th * fade, 1.2)
            sq = [pos(pi3(round(STEP * P(t)) % N) + 3 * m, R - 9) for m in range(4)]
            poly(c, sq, GOLD, 0.9 * th * fade, 2.6, DASH[round(q) % 3])
    small2(c, r2 * fade, ss(47.2, 48.6, t))


def draw(c, t):
    ground(c, 0.25)
    fade = ss(0, 1.2, t) * (1 - ss(T_END - 1.2, T_END, t))
    content(c, t, fade, False)
    if AUDIENCE:
        for a, b, s in CAPS:
            al = win(t, a, b, 0.45)
            if al > 0: wrap(c, s, CX, 326, 590, 13, WH, 0.95 * al * fade, 'c', 1.3)
        return
    if t > 51.4: text(c, 'Proved in the paper: A0(a). Drawn here from the model.', W - 14, 20, 9.5, SILVER, 0.7 * ss(51.6, 52.6, t) * fade, 'r', TFI)
    for a, b, s in CAPS:
        al = win(t, a, b, 0.45)
        if al > 0: wrap(c, s, CX, 326, 590, 13, WH, 0.95 * al * fade, 'c', 1.3)

    c.drawRect(skia.Rect.MakeLTRB(0, H, W, H + SLUG), paint((0, 0, 0), 1, fill=True)); seg(c, 0, H + 0.5, W, H + 0.5, SILVER, 0.25, 1)
    text(c, tc(t), 8, H + 17, 14, WH, 0.95, tf=TFM)
    text(c, 'MOTION STUDY 1 · a kept state may run by itself', 66, H + 16, 11, GOLD, 0.95)
    text(c, [n for a, n in STAGES if t >= a][-1], 66, H + 32, 11, SILVER, 0.9)
    text(c, 'prototype · not part of the animatic · silent', W - 8, H + 16, 9.5, SILVER, 0.5, 'r')
    text(c, 'A0(a): proved', W - 8, H + 32, 10.5, SILVER, 0.7, 'r', TFI)


def grab(t):
    draw(SURF.getCanvas(), t)
    return SURF.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)


if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]
    if mode == 'render':
        tmp = out + '.part.mp4'; enc = encoder(tmp)
        for f in range(int(T_END * FPS)): enc.stdin.write(grab(f / FPS).tobytes())
        enc.stdin.close(); assert enc.wait() == 0; os.replace(tmp, out)
    else:
        from PIL import Image
        ts = [float(x) for x in sys.argv[3:]]; cols = 2; rows = (len(ts) + 1) // 2
        sheet = Image.new('RGB', (cols * W, rows * (H + SLUG)))
        for i, t in enumerate(ts): sheet.paste(Image.fromarray(grab(t)[:, :, :3]), ((i % cols) * W, (i // cols) * (H + SLUG)))
        sheet.save(out, quality=90)
