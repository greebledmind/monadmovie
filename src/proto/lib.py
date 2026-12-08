"""Shared harness and semantic operations for the motion studies. Each study is a module with T_END, NUM, TITLE, LIMIT, STAND,
CAPS, STAGES and content(c, t, fade, emb). emb=True when the same scene is drawn inside the animatic (top strip left clear)."""
import sys, os, math
import numpy as np, skia
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import aq
from core import *

WH = (255, 255, 255)
SURF = skia.Surface(W, FH)


def poly(c, pts, col, a, w=1.2, dash=None, close=True):
    n = len(pts)
    for i in range(n if close else n - 1):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]; seg(c, x0, y0, x1, y1, col, a, w, dash)


def token(c, x, y, col=CYAN, a=1.0, r=4.6):                      # an active state
    circ(c, x, y, r * 2.2, col, 0.18 * a, fill=True); circ(c, x, y, r, col, a, fill=True)


def thread(c, x0, y0, x1, y1, a, taut=1.0, col=GOLD, w=1.1):     # a tie between matching states; it sags when they are out of touch
    if a <= 0: return
    p = skia.Path(); p.moveTo(x0, y0); p.quadTo((x0 + x1) / 2, (y0 + y1) / 2 + (1 - taut) * 30, x1, y1); c.drawPath(p, paint(col, a, w))


def counter(c, x, y, label, value, col=WH, a=1.0, align='l'):    # one clock or one resource, on its own gauge
    text(c, label, x, y, 9, SILVER, 0.75 * a, align, TFI); text(c, str(value), x, y + 16, 14, col, a, align, TFM)


def replay(c, a, x0=10, y0=56, x1=W - 10, y1=304):               # the replay register: the same event again inside a hairline frame
    if a > 0: rect(c, x0, y0, x1, y1, SILVER, 0.45 * a, 0.8, r=5); text(c, 'replay', x0 + 9, y0 + 14, 9.5, SILVER, 0.85 * a, tf=TFI)


def pend(c, px, py, L, disp, col, a, r=7, w=1.3):                # a pendulum whose angle is the modelled displacement
    th = 0.52 * disp; x, y = px + L * math.sin(th), py + L * math.cos(th)
    seg(c, px, py, x, y, col, 0.8 * a, w); circ(c, x, y, r, col, a, fill=True); circ(c, px, py, 1.6, SILVER, 0.8 * a, fill=True)
    return x, y


def captions(c, t, caps, a=1.0, y=324, col=WH):
    for t0, t1, s in caps:
        al = win(t, t0, t1, 0.45)
        if al > 0: wrap(c, s, CX, y, 600, 12.5, col, 0.95 * al * a, 'c', 1.3)


def stage(mod, t): return [n for a, n in mod.STAGES if t >= a][-1]


def frame(mod, t):
    c = SURF.getCanvas(); ground(c, 0.25)
    fade = ss(0, 1.2, t) * (1 - ss(mod.T_END - 1.2, mod.T_END, t))
    mod.content(c, t, fade, False)
    captions(c, t, mod.CAPS, fade)
    if not AUDIENCE: text(c, mod.LIMIT, W - 14, 20, 9.5, SILVER, 0.7 * fade, 'r', TFI)
    slugbar(c, mod, t)
    return SURF.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)


def slugbar(c, mod, t):
    if AUDIENCE: return
    c.drawRect(skia.Rect.MakeLTRB(0, H, W, H + SLUG), paint((0, 0, 0), 1, fill=True)); seg(c, 0, H + 0.5, W, H + 0.5, SILVER, 0.25, 1)
    text(c, tc(t), 8, H + 17, 14, WH, 0.95, tf=TFM)
    text(c, 'MOTION STUDY %d · %s' % (mod.NUM, mod.TITLE), 66, H + 16, 11, GOLD, 0.95)
    text(c, stage(mod, t), 66, H + 32, 11, SILVER, 0.9)
    text(c, 'prototype · silent', W - 8, H + 16, 9.5, SILVER, 0.5, 'r')
    text(c, mod.STAND, W - 8, H + 32, 10.5, SILVER, 0.7, 'r', TFI)


def run(mod, grab=None):
    grab = grab or (lambda t: frame(mod, t))
    mode, out = sys.argv[1], sys.argv[2]
    if mode == 'render':
        tmp = out + '.part.mp4'; enc = encoder(tmp)
        for f in range(int(mod.T_END * FPS)): enc.stdin.write(grab(f / FPS).tobytes())
        enc.stdin.close(); assert enc.wait() == 0; os.replace(tmp, out)
    else:
        from PIL import Image
        ts = [float(x) for x in sys.argv[3:]]; cols = 2; rows = (len(ts) + 1) // 2
        sheet = Image.new('RGB', (cols * W, rows * FH))
        for i, t in enumerate(ts): sheet.paste(Image.fromarray(np.array(grab(t))[:, :, :3]), ((i % cols) * W, (i // cols) * FH))
        sheet.save(out, quality=88)
