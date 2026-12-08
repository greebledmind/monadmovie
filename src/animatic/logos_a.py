"""LOGOS for the animatic, questions 1 to 11: simple drawings from the shared models."""
import math, sys
import numpy as np
import skia
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import aq, tl
from core import *
from nous_panels import TURNS, sect, vessel, streamlines, square
_r = np.random.default_rng(11)

def lamp(c, x, y, on, a=1.0, r=7):
    circ(c, x, y, r, (255, 255, 255), a * 0.95 * float(on), fill=True); circ(c, x, y, r, SILVER, 0.8 * a, 1.1)      # on may be a fraction: a mark turning on or off

def bar(c, x, y0, h, col, a=1.0, w=18):
    rect(c, x - w / 2, min(y0, y0 - h), x + w / 2, max(y0, y0 - h), col, a, fill=True)

def dial(c, x, y, r, n, k, a=1.0, col=CYAN, frac=None):
    circ(c, x, y, r, SILVER, 0.6 * a, 1.0)
    for j in range(n):
        g = -math.pi / 2 + 2 * math.pi * j / n
        seg(c, x + (r - 5) * math.cos(g), y + (r - 5) * math.sin(g), x + r * math.cos(g), y + r * math.sin(g), SILVER, 0.85 * a, 1.2)
    g = -math.pi / 2 + 2 * math.pi * ((k % n) if frac is None else frac) / n
    seg(c, x, y, x + (r - 8) * math.cos(g), y + (r - 8) * math.sin(g), col, a, 1.6)

def q1(c, kind, u, tb, tq):
    if kind in ('title',): return
    if kind == 'case':
        lamp(c, CX, 170, int(tb / 1.4) % 2 == 1, 1.0, 16); return
    pts = [(-52, -40), (-18, -52), (-8, -10), (-40, 8), (-22, 44), (-60, 30)]
    if kind == 'hold':
        seg(c, CX, 90, CX, 250, VIOLET, 0.8, 1.0, dash=(4, 4))
        line(c, [(CX + x, 170 + y) for x, y in pts], CYAN, 1.0, 1.4, close=True)
        line(c, [(CX - x, 170 + y) for x, y in pts], CYAN, 0.55 * ss(0.15, 0.5, u), 1.4, close=True); return
    f = ss(0.45, 0.6, u) if kind == 'show' else 1.0
    a_, b_ = 0.9 + (0.3 - 0.9) * f, 0.3 + (0.9 - 0.3) * f
    base_y = 215
    bar(c, 200, base_y, 90 * a_, CYAN); bar(c, 236, base_y, 90 * b_, CYAN)
    text(c, 'left', 200, base_y + 16, 10.5, SILVER, 0.9, 'c'); text(c, 'right', 236, base_y + 16, 10.5, SILVER, 0.9, 'c')
    seg(c, 218, 100, 218, 250, VIOLET, 0.7, 1.0, dash=(4, 4)); text(c, 'mirror', 218, 94, 10, VIOLET, 0.9, 'c')
    arrow(c, 270, 170, 330, 170, SILVER, 0.6, 1.1)
    bar(c, 392, base_y, 90 * (a_ + b_) / 2, GOLD); bar(c, 446, base_y, 90 * (a_ - b_) / 2, CYAN)
    seg(c, 360, base_y, 480, base_y, SILVER, 0.5, 1.0)
    text(c, 'alike', 392, base_y + 50, 11, GOLD, 1, 'c'); text(c, 'opposite', 446, base_y + 50, 11, CYAN, 1, 'c')

def q2(c, kind, u, tb, tq):
    if kind == 'title': return
    if kind == 'case':
        n = 1 + min(3, int(u * 4))
        for i in range(n):
            x = CX - 22.5 * (n - 1) + 45 * i
            rect(c, x - 14, 88, x + 14, 102, SILVER, 0.8, 1.1, r=7); circ(c, x + (7 if (int(tb * 1.5) >> i) & 1 else -7), 95, 5, CYAN, 1, fill=True)
        m = 2 ** n
        for j in range(m):
            x = CX - 12 * (m - 1) + 24 * j
            circ(c, x, 180, 5, CYAN, 0.35, fill=True)
        j = int(tb * 1.5) % m
        circ(c, CX - 12 * (m - 1) + 24 * j, 180, 6, CYAN, 1, fill=True)
        text(c, '%d switch%s: %d states' % (n, '' if n == 1 else 'es', m), CX, 230, 13, SILVER, 0.95, 'c'); return
    kf = step(tb / 0.8) if kind == 'hold' else (min(12.0, step(u * 13.2)) if kind == 'show' else 12.0); k = int(kf + 1e-9)      # the hands turn by eased steps
    dial(c, 130, 150, 40, 3, k, frac=kf); dial(c, 130, 240, 30, 4, k, frac=kf); text(c, 'three', 70, 154, 10.5, SILVER, 0.8, 'r'); text(c, 'four', 70, 244, 10.5, SILVER, 0.8, 'r')
    for n in range(12):
        x, y = 280 + 44 * (n % 4), 130 + 44 * (n % 3)
        rect(c, x - 16, y - 16, x + 16, y + 16, SILVER, 0.35, 0.9, r=3)
        if kind != 'hold':
            cu, dn = max(0.0, 1 - abs(kf - n)), min(1.0, max(0.0, kf - n))          # the pair now counted (cyan), and counted already (gold)
            circ(c, x, y, 5, CYAN, cu, fill=True); circ(c, x, y, 5, GOLD, dn, fill=True); text(c, str(n), x + 7, y - 6, 9, SILVER, 0.8 * max(cu, dn))
    dial(c, 530, 180, 48, 12, k, col=GOLD, frac=kf)
    text(c, 'count: %d' % (k % 12 if kind == 'hold' else min(k, 12)), 530, 250, 11, SILVER, 0.9, 'c')

def q3(c, kind, u, tb, tq):
    if kind == 'title': return
    cont = {'case': 1 + u * 3.99, 'hold': 4.0}.get(kind, 4 + ss(0, 1, u) * 6.99 if kind == 'show' else 10.0)
    for n in range(1, int(cont) + 1):
        y = 70 + 20 * n
        g = 1.0 if kind != 'show' else (ss(0.0, 0.1, u) if n <= 4 else ss(0.0, 0.6, cont - n))      # a row is drawn out from the left, not switched on
        L = min(470.0, 0.46 * 2 ** n) * g
        rect(c, 120, y - 6, 120 + L, y + 6, CYAN, 0.75 * g, fill=True)
        text(c, 'n = %d' % n, 110, y + 4, 10.5, SILVER, 0.9 * g, 'r'); text(c, str(2 ** n), 126 + L, y + 4, 10.5, (255, 255, 255), 0.95 * g)
        if 0.46 * 2 ** n > 470: arrow(c, 590, y, 606, y, CYAN, 0.9 * ss(0.8, 1.0, g), 1.2, 5)

def q4(c, kind, u, tb, tq):
    if kind == 'title': return
    m = {'case': 0.0, 'hold': 0.0, 'show': ss(0.15, 0.65, u)}.get(kind, 1.0)
    cols = [CYAN, GOLD, VIOLET, SILVER]
    for r_ in range(4):
        for k in range(6):
            x0, y0 = CX - 250 + 44 * k, 96 + 40 * r_
            x1, y1 = CX - 250 + 110 + (k - 2.5) * 9, 96 + 40 * r_
            x, y = x0 + (x1 - x0) * m, y0 + (y1 - y0) * m
            circ(c, x, y, 4.5, cols[r_] if kind != 'case' else CYAN, 0.95, fill=True)
        if m > 0.6: rect(c, CX - 250 + 110 - 34, 96 + 40 * r_ - 12, CX - 250 + 110 + 34, 96 + 40 * r_ + 12, cols[r_], 0.7 * ss(0.6, 1, m), 1.0, r=5)
    if kind == 'show': text(c, 'four classes', 470, 170, 13, (255, 255, 255), ss(0.6, 0.8, u), 'c')
    if kind in ('found', 'open'):
        for i, (n, lab, good) in enumerate(((3, 'three entries: too few', False), (4, 'four: exact', True), (6, 'six: enough, not exact', True))):
            y = 110 + 48 * i
            for j in range(n): rect(c, 400 + 20 * j, y - 8, 416 + 20 * j, y + 8, GOLD if good else SILVER, 0.9 if good else 0.5, 1.1, r=2)
            text(c, lab, 400, y + 24, 10.5, SILVER, 0.9)
            if not good: seg(c, 396, y + 10, 462, y - 10, WARM, 0.9, 1.4)

def q5(c, kind, u, tb, tq):
    if kind == 'title': return
    if kind in ('show2', 'found', 'open'):
        a = 1.0 if kind == 'show2' else (1.0 - 0.4 * ss(0.0, 0.25, u) if kind == 'found' else 0.6)
        square(c, a, CX, 170.0, 1.0)
        da = 1.0 if kind == 'show2' else (1 - ss(0.0, 0.25, u) if kind == 'found' else 0.0)      # the two travellers leave with the beat, not at a cut
        if da > 0:
            p = (tb % 6.0) / 6.0
            xt = CX - 150 + 300 * min(1.0, p / 0.8)
            circ(c, xt, 170 - 34 - 20, 3, CYAN, da, fill=True)
            if p < 0.27: xb, yb = CX - 150 + 100 * (p / 0.27), 136 + 68 * (p / 0.27)
            elif p < 0.53: xb, yb = CX - 50 + 100 * ((p - 0.27) / 0.26), 204.0
            else: xb, yb = CX + 50 + 100 * min(1.0, (p - 0.53) / 0.27), 204 - 68 * min(1.0, (p - 0.53) / 0.27)
            circ(c, xb, yb + 20 * (1 if 0.27 <= p < 0.53 else 0), 3, GOLD, da, fill=True)
        return
    k = int(tq / 0.9)
    x, y, r = 170.0, 175.0, 62.0
    dial(c, x, y, r, 12, k)
    text(c, 'first shadow: every third', 400, 96, 10.5, SILVER, 0.85, 'c'); dial(c, 400, 138, 26, 3, k, col=GOLD)
    text(c, 'second shadow: upper or lower half', 400, 200, 10.5, SILVER, 0.85, 'c')
    up = (k % 12) < 6
    lamp(c, 384, 232, up, 1, 8); lamp(c, 416, 232, not up, 1, 8)
    if kind == 'show':
        first = u < 0.5; v = (u / 0.5) if first else (u - 0.5) / 0.5
        st = ss(0.35, 0.6, v)
        pair = (1, 4) if first else (4, 5)
        for n in pair:
            g = -math.pi / 2 + 2 * math.pi * (n + st) / 12
            circ(c, x + (r + 12) * math.cos(g), y + (r + 12) * math.sin(g), 4.5, GOLD if first else WARM, 1, fill=True)
        msg = 'same shadow before, same shadow after' if first else 'same shadow before, different after: no rule'
        text(c, msg, 400, 280, 11.5, GOLD if first else WARM, ss(0.6, 0.75, v), 'c')
        rect(c, 330, 84, 470, 170, GOLD, 0.6 * first, 1.0, r=5); rect(c, 300, 186, 500, 250, WARM, 0.6 * (not first), 1.0, r=5)

VX, VY, VRX = 190.0, 172.0, 92.0; VRY = VRX * aq.HOME      # the vessel in section: the sphere
def _parcel(tq, a=0.35, rate=0.16):
    uu, ww, vv, P = TURNS[a]
    return uu, ww, vv, int((tq * rate % 1.0) * 240)

def q6(c, kind, u, tb, tq):
    if kind == 'title': return
    uu, ww, vv, i = _parcel(tq)
    left = kind in ('show2', 'found', 'open')
    cx = 170.0 if left else VX
    vessel(c, 1.0, cx, VY, VRX, VRY, ring=False); streamlines(c, 1.0, tq * 0.7, cx, VY, VRX, VRY, dots=(kind == 'case'))
    x, y = sect(uu, ww, cx, VY, VRX, VRY, 1)
    for j in range(1, 26): circ(c, x[(i - j) % 240], y[(i - j) % 240], 1.2, (255, 255, 255), 0.5 * (1 - j / 26), fill=True)
    circ(c, x[i], y[i], 3, (255, 255, 255), 1, fill=True)
    seg(c, cx - VRX, VY, cx + VRX, VY, VIOLET, 0.35, 0.9, dash=(3, 4))
    if kind in ('show', 'show2', 'found', 'open'):
        s_ = ss(0.05, 0.2, u) if kind == 'show' else 1.0
        for sd in (1, -1): circ(c, cx + sd * VRX / math.sqrt(2), VY, 3.2, GOLD, s_, fill=True)
    if kind == 'show':
        tx, ty, R_ = 470.0, 172.0, 74.0
        s_ = ss(0.2, 0.45, u)
        circ(c, tx, ty, R_, SILVER, 0.7 * s_, 1.0); circ(c, tx, ty, R_ / math.sqrt(2), GOLD, s_, 1.3)
        circ(c, tx, ty, R_ / math.sqrt(2), CYAN, 0.16 * s_, fill=True)
        text(c, 'from above', tx, ty - R_ - 10, 10.5, SILVER, 0.8 * s_, 'c')
        text(c, 'rising', tx, ty + 4, 10.5, CYAN, s_, 'c'); text(c, 'falling', tx + 62, ty + 4, 9.5, SILVER, s_, 'c')
        text(c, 'equal areas', tx, ty + R_ + 18, 11, GOLD, ss(0.5, 0.7, u), 'c')
    if left:
        tx, ty, k = 470.0, 172.0, 148.0
        circ(c, tx, ty, 0.5 * k, SILVER, 0.7, 1.0, dash=(3, 4))
        for a_ in (0.2, 0.35, 0.45): circ(c, tx, ty, a_ * k, CYAN, 0.45, 0.9)
        circ(c, tx, ty, 2.8, GOLD, 1, fill=True)
        circ(c, tx + (uu[i] - 0.5) * k, ty - vv[i] * k, 3, (255, 255, 255), 1, fill=True)
        text(c, 'the vessel in section', cx, VY + VRY + 14, 10.5, SILVER, 0.8, 'c'); text(c, 'the chart: every turn a circle', tx, ty + 0.5 * k + 20, 10.5, SILVER, 0.8, 'c')

def q7(c, kind, u, tb, tq):
    if kind == 'title': return
    warm = kind in ('show2', 'found', 'open')
    if warm:
        f = ss(0.0, 0.25, u) if kind == 'show2' else 1.0
        sh = skia.GradientShader.MakeLinear([skia.Point(0, VY - VRY), skia.Point(0, VY + VRY)], [skia.Color(COOL[0], COOL[1], COOL[2], int(60 * f)), skia.Color(WARM[0], WARM[1], WARM[2], int(90 * f))])
        c.drawOval(skia.Rect.MakeLTRB(CX - VRX, VY - VRY, CX + VRX, VY + VRY), skia.Paint(Shader=sh, AntiAlias=True))
    else:
        p = 0.3 + (0.2 + 0.5 * math.sin(tq * 1.6)) * (ss(0.0, 0.3, u) if kind == 'hold' else (1.0 if kind == 'show' else 0.0))      # the pressure begins to pulse; it does not jump
        c.drawOval(skia.Rect.MakeLTRB(CX - VRX, VY - VRY, CX + VRX, VY + VRY), paint(COOL, 0.10 + 0.14 * p, fill=True))
    vessel(c, 1.0, CX, VY, VRX, VRY, ring=False)
    for sd in (1, -1): arrow(c, CX + sd * 0.26 * VRX, VY + 0.5 * VRY, CX + sd * 0.78 * VRX, VY + 0.5 * VRY, COOL, 0.9, 1.3, 5)
    text(c, 'field grows outward', CX, VY + VRY + 16, 10.5, COOL, 0.9, 'c')
    if not warm:
        for k in range(10): circ(c, CX + (k - 4.5) * 0.163 * VRX, VY - 0.13 * VRY + 0.24 * VRY * ((k * 7) % 3 - 1), 2, CYAN, 0.8, fill=True)
        if kind == 'show': text(c, 'pressure only', CX, VY - VRY - 10, 12, (255, 255, 255), 0.95 * ss(0.0, 0.1, u), 'c')
    else:
        g = ss(0.3, 0.55, u) if kind == 'show2' else 1.0
        arrow(c, CX, VY + 40, CX, VY - 40, WARM, g, 1.5); text(c, 'warmth', CX + 8, VY - 30, 10.5, WARM, g)
        tw = ss(0.55, 0.85, u) if kind == 'show2' else 1.0
        for sd in (1, -1):
            xc = CX + sd * VRX / math.sqrt(2)
            for d in (0, 3):
                pts = [(xc + (20 + d) * math.cos(q), VY + (20 + d) * math.sin(q) * sd) for q in np.linspace(0.5, 0.5 + 4.6 * tw, 36)]
                line(c, pts, SILVER, 0.8 * (tw > 0), 0.9)
        streamlines(c, 0.5 * tw, (tq * 0.25), CX, VY, VRX, VRY, dots=True, surfaces=(0.35,))
        text(c, 'a twist: a tendency', CX, VY - VRY - 10, 11, SILVER, 0.9 * tw, 'c')

def _wind(c, x0, y0, sz, slope, n, col, a):
    pts = []; px = py = 0.0
    for k in list(range(int(n) + 1)) + ([n] if n > int(n) else []):  # n may be fractional: the head moves evenly
        t = k / 60.0
        X, Y = (t) % 1.0, (t * slope) % 1.0
        if pts and (abs(X - px) > 0.5 or abs(Y - py) > 0.5):
            line(c, pts, col, a, 1.0); pts = []
        pts.append((x0 + sz * X, y0 + sz - sz * Y)); px, py = X, Y
    line(c, pts, col, a, 1.0)
    return pts[-1] if pts else (x0, y0 + sz)

_D8 = {k: d for d, k, _ in next(q for q in tl.Q if q['n'] == 8)['beats']}
def q8(c, kind, u, tb, tq):
    if kind == 'title': return
    if kind in ('case', 'hold', 'show'):
        tau = {'case': 0.0, 'hold': _D8['case'], 'show': _D8['case'] + _D8['hold']}[kind] + tb      # seconds since the winding began: one pace through the three beats
        T1 = _D8['case'] + _D8['hold'] + 0.8 * _D8['show']; prog, prog2 = ss(0.0, T1, tau), ss(_D8['case'], T1, tau)
        for x0 in (110, 350): rect(c, x0, 80, x0 + 180, 260, SILVER, 0.6, 1.0)
        cl = ss(T1, T1 + 0.08 * _D8['show'], tau)                     # closed: gold is drawn over the path
        e = _wind(c, 110, 80, 180, 0.75, prog * 4 * 60, CYAN, 1.0)
        if cl > 0: _wind(c, 110, 80, 180, 0.75, 240, GOLD, cl)
        circ(c, e[0], e[1], 2.5, (255, 255, 255), 1, fill=True)
        text(c, 'ratio 3 to 4', 200, 276, 10.5, SILVER, 0.9, 'c')
        if kind != 'case':
            e = _wind(c, 350, 80, 180, 0.6180339887, prog2 * 9 * 60, CYAN, 0.8); circ(c, e[0], e[1], 2.5, (255, 255, 255), 1, fill=True)
            text(c, 'no whole-number ratio', 440, 276, 10.5, SILVER, 0.9 * (ss(0.0, 0.25, u) if kind == 'hold' else 1.0), 'c')
        text(c, 'closed', 200, 74, 11, GOLD, cl, 'c')
        return
    if kind == 'show2':
        for n in range(12):
            g = -math.pi / 2 + n * math.pi / 6
            r = 70 + 9 * math.cos(2 * g) * math.sin(tq * 2.2)
            circ(c, 180 + r * math.cos(g), 172 + r * math.sin(g), 5, CYAN, 0.95, 1.2)
            g2 = g + math.pi / 6; seg(c, 180 + 70 * math.cos(g), 172 + 70 * math.sin(g), 180 + 70 * math.cos(g2), 172 + 70 * math.sin(g2), SILVER, 0.3, 0.9)
        m = ss(0.45, 0.75, u)
        for k in range(7):
            h0 = 18 * (1 + 4 * 0.7 * math.sin(math.pi * k / 12) ** 2); h1 = 9.0 * (2 * k + 1); h = h0 + (h1 - h0) * m
            bar(c, 360 + 30 * k, 250, h, GOLD, 0.9, 16)
            text(c, str(2 * k + 1), 360 + 30 * k, 266, 10, SILVER, 0.9 * m, 'c')
        text(c, 'seven levels', 450, 90, 11, SILVER, 0.9 * (1 - ss(0.3, 0.5, m)), 'c'); text(c, 'levels of stiffness: 1, 3, 5 … 13', 450, 90, 11, SILVER, 0.9 * ss(0.5, 0.7, m), 'c')
        return
    x = u if kind == 'show3' else 1.0
    q_1, q_2 = aq.exchange_motion(x)
    for k, (px, q_) in enumerate(((250, q_1), (390, q_2))):
        ang = 0.55 * q_
        bx, by = px + 110 * math.sin(ang), 86 + 110 * math.cos(ang)
        seg(c, px, 86, bx, by, SILVER, 0.8, 1.1); circ(c, bx, by, 9, CYAN, 1, fill=True)
        bar(c, px, 262, 0, CYAN)
    seg(c, 250, 110, 390, 110, SILVER, 0.5, 1.0, dash=(3, 3))
    en1 = 0.5 * (1 + math.cos(math.pi * x)) if kind == 'show3' else 0.0
    rect(c, 110, 270, 110 + 120 * en1, 280, GOLD, 0.9, fill=True); rect(c, 410, 270, 410 + 120 * (1 - en1), 280, GOLD, 0.9, fill=True)
    text(c, 'state held', CX, 279, 10, SILVER, 0.8, 'c'); text(c, 'period: %d%%' % int(100 * x), CX, 70, 11, SILVER, 0.9, 'c')

def q9(c, kind, u, tb, tq):
    if kind == 'title': return
    seq = [(0, 0), (1, 0), (1, 1), (0, 1)]
    if kind == 'case': x1, x2 = seq[int(tb / 3.0) % 4]
    elif kind == 'hold': x1, x2 = 1, 0
    else: x1, x2 = seq[int(tq / 2.6) % 4]
    jx, jy = 250.0, 172.0
    seg(c, jx - 120, jy - 60, jx, jy, CYAN, 0.95 if x1 else 0.3, 2.0 if x1 else 1.2); seg(c, jx - 120, jy + 60, jx, jy, CYAN, 0.95 if x2 else 0.3, 2.0 if x2 else 1.2)
    seg(c, jx, jy, jx + 90, jy, SILVER, 0.6, 1.2); text(c, 'reference', jx + 94, jy + 4, 10.5, SILVER, 0.8)
    text(c, 'input %d' % x1, jx - 126, jy - 60, 11, SILVER, 0.9, 'r'); text(c, 'input %d' % x2, jx - 126, jy + 64, 11, SILVER, 0.9, 'r')
    L = aq.level(x1, x2)
    circ(c, jx, jy, 4 + 9 * L, (255, 255, 255), 0.25 + 0.6 * L, fill=True); circ(c, jx, jy, 3, (255, 255, 255), 1, fill=True)
    bx, y0, hh = 470.0, 250.0, 150.0
    seg(c, bx, y0, bx, y0 - hh, SILVER, 0.7, 1.2)
    for k, lab in enumerate(('0', '⅓', '⅔')):
        seg(c, bx - 6, y0 - hh * k / 3 * 1.0, bx + 6, y0 - hh * k / 3, SILVER, 0.9, 1.2); text(c, lab, bx - 12, y0 - hh * k / 3 + 4, 11, SILVER, 0.9, 'r')
    line(c, [(bx + 10, y0 - hh * L), (bx + 22, y0 - hh * L - 6), (bx + 22, y0 - hh * L + 6)], (255, 255, 255), 1, 1, close=True, fill=True)
    text(c, 'level', bx, y0 + 16, 10.5, SILVER, 0.8, 'c')
    if kind in ('show2', 'found', 'open'):
        beta = 1 / 6 + (0.5 - 1 / 6) * (ss(0.45, 0.6, u) if kind == 'show2' else 1.0)
        yb = y0 - hh * beta
        seg(c, bx - 30, yb, bx + 70, yb, GOLD, 1, 1.3, dash=(4, 3)); text(c, 'bias', bx + 74, yb + 4, 10.5, GOLD, 1)
        name = 'NOR' if beta < 1 / 3 else 'NAND'
        out = aq.gate(x1, x2, beta)
        text(c, name, 572, 110, 14, GOLD, 1, 'c'); lamp(c, 572, 140, out, 1, 9); text(c, 'output', 572, 166, 10, SILVER, 0.8, 'c')

def q10(c, kind, u, tb, tq):
    if kind == 'title': return
    if kind == 'cards':
        cards = [('Energy is conserved', 'The summed energy of the vessels is the same before and after.', False),
                 ('Nothing is erased', 'The map on states can be run backward.', False),
                 ('Zero switching work, in the ideal', 'At the instant of zero displacement, where the vessel is at full speed.', False)]
        for i, (h, body, open_) in enumerate(cards):
            a = ss(i * 0.3, i * 0.3 + 0.08, u)
            x0, y0 = 28 + 197 * i, 112
            p = paint(SILVER if open_ else GOLD, 0.9 * a, 1.2)
            if open_: p.setPathEffect(skia.DashPathEffect.Make([5, 4], 0))
            c.drawRoundRect(skia.Rect.MakeLTRB(x0, y0, x0 + 190, y0 + 118), 6, 6, p)
            wrap(c, h, x0 + 12, y0 + 26, 168, 12.5, (255, 255, 255), a, 'l'); wrap(c, body, x0 + 12, y0 + 66, 168, 10.5, SILVER, 0.9 * a, 'l')
        return
    prog = [0, 1, 1, 0]
    ys = [100, 135, 170, 205]
    X0, X1, XA, XB = 110.0, 530.0, 240.0, 380.0
    if kind == 'show':
        fwd = ss(0.03, 0.30, u); cp = ss(0.32, 0.45, u); back = ss(0.5, 0.88, u)
        p = fwd * (1 - back)
    elif kind in ('found', 'open'): p, cp = 0.0, 1.0
    else: p, cp = 0.0, 0.0
    for y in ys: seg(c, X0, y, X1, y, SILVER, 0.4, 1.0)
    for (xa, ia, ib, on) in ((XA, 0, 1, True), (XA, 2, 3, True), (XB, 0, 2, False)):
        seg(c, xa, ys[ia], xa, ys[ib], GOLD if on else SILVER, 0.9 if on else 0.4, 1.3, dash=None if on else (3, 3))
        circ(c, xa, ys[ia], 3, GOLD if on else SILVER, 0.9, fill=on); circ(c, xa, ys[ib], 3, GOLD if on else SILVER, 0.9, fill=on)
    text(c, 'exchange open', XA, 84, 9.5, GOLD, 0.9, 'c'); text(c, 'closed', XB, 84, 9.5, SILVER, 0.8, 'c')
    xt = X0 + 20 + (X1 - X0 - 40) * p
    perm = [1, 0, 3, 2]                                            # after the open stage the pairs have exchanged
    for i in range(4):
        cross = ss(XA - 30, XA + 30, xt)
        y = ys[i] + (ys[perm[i]] - ys[i]) * cross
        lamp(c, xt, y, prog[i], 1, 6)
    text(c, 'program', X0 - 8, 156, 10.5, SILVER, 0.8, 'r'); text(c, 'answer', X1 + 8, ys[0] + 4, 10.5, SILVER, 0.8)
    if cp > 0:
        yb = 245.0
        seg(c, X1 - 20, ys[0] + 8, X1 - 20, yb - 10, GOLD, 0.8 * cp, 1.0, dash=(2, 3))
        circ(c, X1 - 20, yb, 7, GOLD, cp, fill=bool(prog[1])); circ(c, X1 - 20, yb, 7, GOLD, cp, 1.3)
        text(c, 'the copy: a fresh bit', X1 - 34, yb + 4, 10.5, GOLD, cp, 'r')
    if kind == 'show':
        for lab, ua, ub in (('run', 0.0, 0.31), ('copy', 0.31, 0.5), ('run back', 0.5, 0.9), ('as it was, plus the answer', 0.9, 1.2)):
            text(c, lab, CX, 282, 12, (255, 255, 255), 0.95 * win(u, ua, ub, 0.025), 'c')

def q11(c, kind, u, tb, tq):
    if kind == 'title': return
    k = int(tq / 0.8)
    rect(c, 70, 80, 270, 180, SILVER, 0.7, 1.1, r=6); rect(c, 370, 80, 570, 180, SILVER, 0.7, 1.1, r=6)
    q_1, q_2 = aq.exchange_motion((tq / 6.0) % 2.0)
    for px, q_ in ((130, q_1), (210, q_2)): oval(c, px, 130, 26, 16, CYAN, 0.9, 1.1); circ(c, px + 16 * q_, 130, 3, CYAN, 1, fill=True)
    for i in range(5):
        for j in range(3): circ(c, 410 + 30 * i, 106 + 24 * j, 3.2, CYAN, 0.95 if (i * 3 + j + k) % 4 == 0 else 0.3, fill=True)
    text(c, 'vessels of water', 170, 72, 10.5, SILVER, 0.85, 'c'); text(c, 'a lattice of states', 470, 72, 10.5, SILVER, 0.85, 'c')
    rect(c, 250, 214, 390, 244, GOLD, 0.95, 1.2, r=5); rect(c, 250, 214, 390, 244, GOLD, 0.12, fill=True, r=5); text(c, 'the same kept state', CX, 233, 11, (255, 255, 255), 1, 'c')
    arrow(c, 170, 182, 262, 212, GOLD, 0.8, 1.1, 5); arrow(c, 470, 182, 378, 212, GOLD, 0.8, 1.1, 5)
    if kind in ('show', 'found', 'open'):
        n = min(10, int(u * 12)) if kind == 'show' else 10
        for i in range(n):
            b = (i * 5 + 3) % 3 != 0
            for row, y in enumerate((264, 278)): rect(c, 222 + 20 * i, y - 4, 236 + 20 * i, y + 4, GOLD, 0.9, 1.0 if not b else 0, fill=b) if b else rect(c, 222 + 20 * i, y - 4, 236 + 20 * i, y + 4, GOLD, 0.9, 1.0)
        text(c, 'step 1 … 10: the two outputs agree', CX, 298, 10, SILVER, 0.8, 'c')

VIS_A = {1: q1, 2: q2, 3: q3, 4: q4, 5: q5, 6: q6, 7: q7, 8: q8, 9: q9, 10: q10, 11: q11}
