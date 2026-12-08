"""LOGOS for the animatic: question 12 (A12 in twelve beats), question 13, and the frame function."""
import math, sys
import numpy as np
import skia
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import aq
from core import *
from nous_panels import TURNS, sect, vessel, streamlines, square
from logos_a import VIS_A, bar, lamp, dial
import tl

A12 = 0.42
PR = aq.pair_profiles(A12, n=4001)
SH = aq.shape(PR['s'], PR['j'], PR['g'])
_i = np.arange(0, 4001, 20)
S_, J_, G_ = PR['s'][_i] / PR['S'], PR['j'][_i] / PR['j'].max(), PR['g'][_i] / A12
KL = []
for lam in np.linspace(0, 1, 21):
    KL.append(aq.shape(PR['s'], (1 - lam) * PR['j'] + lam * PR['j'].mean(), PR['g'])['K'])
KL = np.array(KL) / KL[0]
_r = np.random.default_rng(3)
PH = _r.random((70, 2)) * 2 * math.pi
SPREAD = 4.25                                             # std of F^3 on the coset (b = rho = 1); its mean is 1.5 cos(psi)

def curve(c, xs, ys, col, a=1.0, w=1.3, frac=1.0):
    n = max(2, int(len(xs) * frac)); line(c, list(zip(xs[:n], ys[:n])), col, a, w)

def psidial(c, x, y, psi_, a=1.0, r=18):
    circ(c, x, y, r, SILVER, 0.6 * a, 1.0); seg(c, x, y, x + (r - 3) * math.sin(psi_), y - (r - 3) * math.cos(psi_), VIOLET, a, 1.6); text(c, 'ψ', x, y + r + 14, 12, VIOLET, a, 'c')

def sheaf(c, psi_, a, cx=250.0, cy=292.0, Rr=200.0, scale=0.05, marks=True):
    arc = [(cx + Rr * math.sin(g), cy - Rr * math.cos(g)) for g in np.linspace(-0.8, 0.8, 60)]
    line(c, arc, CYAN, 0.35 * a, 1.0)
    F = np.cos(PH[:, 0]) + np.cos(PH[:, 1]) + np.cos(PH[:, 0] + PH[:, 1] + psi_)
    g = np.clip(-scale * F ** 3, -0.78, 0.78)
    for q in g: circ(c, cx + Rr * math.sin(q), cy - Rr * math.cos(q), 2.0, GOLD, 0.8 * a, fill=True)
    if marks:
        seg(c, cx, cy - Rr - 14, cx, cy - Rr + 14, SILVER, 0.85 * a, 1.0, dash=(3, 3)); text(c, 'reference', cx, cy - Rr - 20, 10, SILVER, 0.85 * a, 'c')
        m = -scale * 1.5 * math.cos(psi_)
        gx, gy = cx + (Rr - 12) * math.sin(m), cy - (Rr - 12) * math.cos(m)
        line(c, [(gx - 5, gy + 8), (gx + 5, gy + 8), (gx, gy)], (255, 255, 255), a, 1.2, close=True, fill=True)
        text(c, 'centre', gx, gy + 21, 10, (255, 255, 255), a, 'c')

def q12(c, kind, u, tb, tq):
    if kind == 'title': return
    xs = 90 + 460 * S_
    if kind == 'b1':
        f = ss(0.04, 0.55, u)
        seg(c, 90, 150, 550, 150, SILVER, 0.35, 0.9); seg(c, 90, 225, 550, 225, SILVER, 0.35, 0.9)
        curve(c, xs, 150 - 62 * J_, GOLD, 1, 1.5, f); curve(c, xs, 225 - 38 * G_, CYAN, 1, 1.5, f)
        seg(c, 320, 76, 320, 270, VIOLET, 0.7 * ss(0.5, 0.6, u), 1.0, dash=(4, 4)); text(c, 'half turn', 320, 70, 10, VIOLET, ss(0.5, 0.6, u), 'c')
        text(c, 'inertia', 84, 120, 11, GOLD, 1, 'r'); text(c, 'coupling', 84, 229, 11, CYAN, 1, 'r')
        e = ss(0.65, 0.8, u)
        text(c, 'repeats', 435, 84, 11, GOLD, e, 'c'); text(c, 'repeats, reversed', 435, 282, 11, CYAN, e, 'c')
        text(c, 'one turn, unrolled', 320, 296, 10, SILVER, 0.7, 'c'); return
    if kind == 'b2':
        cx, cy, RX = 170.0, 172.0, 98.0; RY = RX * aq.HOME
        vessel(c, 1, cx, cy, RX, RY, ring=False)
        uu, ww, vv, P = TURNS[A12]
        for sd in (1, -1):
            x, y = sect(uu, ww, cx, cy, RX, RY, sd); line(c, list(zip(x, y)), CYAN, 0.45, 1.0)
        th = 2 * math.pi * ((tb / 9.0) % 1.0)
        u1, w1 = aq.paired(A12, th); u2, w2 = aq.exchange(u1, w1, A12)
        p1 = sect(u1, w1, cx, cy, RX, RY); p2 = sect(u2, w2, cx, cy, RX, RY)
        seg(c, p1[0], p1[1], p2[0], p2[1], VIOLET, 0.6, 1.0, dash=(3, 3))
        circ(c, p1[0], p1[1], 3.5, (255, 255, 255), 1, fill=True); circ(c, p2[0], p2[1], 3.5, CYAN, 1, fill=True)
        x2 = 340 + 240 * S_
        seg(c, 340, 190, 580, 190, SILVER, 0.35, 0.9); curve(c, x2, 190 - 70 * J_, GOLD, 0.9, 1.3)
        s1 = float(np.interp(th, PR['th'], PR['s'])) / PR['S']
        for s_, col in ((s1, (255, 255, 255)), ((s1 + 0.5) % 1.0, CYAN)):
            xm = 340 + 240 * s_; seg(c, xm, 110, xm, 196, col, 0.9, 1.2); circ(c, xm, 190 - 70 * float(np.interp(s_, S_, J_)), 3, col, 1, fill=True)
        text(c, 'the same pair on the unrolled turn: always half a turn apart', 460, 222, 9.5, SILVER, 0.8, 'c'); return
    if kind == 'b3':
        psi_ = 0.9
        p0, p1 = 0.8 * tb, 1.3 * tb + 1.0
        for k, (x, ph_, lab) in enumerate(((170, p0, 'first phase'), (320, p1, 'second phase'), (470, p0 + p1 + psi_, 'third = first + second + ψ'))):
            circ(c, x, 140, 32, SILVER, 0.6, 1.0)
            if k == 2:
                g0 = p0 + p1
                seg(c, x, 140, x + 30 * math.sin(g0), 140 - 30 * math.cos(g0), SILVER, 0.7, 1.0, dash=(3, 3))
                line(c, [(x + 18 * math.sin(g0 + q), 140 - 18 * math.cos(g0 + q)) for q in np.linspace(0, psi_, 14)], VIOLET, 1, 1.6)
            seg(c, x, 140, x + 30 * math.sin(ph_), 140 - 30 * math.cos(ph_), CYAN, 1, 1.7); text(c, lab, x, 192, 10.5, SILVER, 0.9, 'c')
        F = math.cos(p0) + math.cos(p1) + math.cos(p0 + p1 + psi_)
        seg(c, 320, 228, 320, 252, SILVER, 0.6, 1.0); rect(c, min(320, 320 + 40 * F), 233, max(320, 320 + 40 * F), 247, CYAN, 0.9, fill=True)
        text(c, 'the force they exert together on the pair', 320, 270, 10.5, SILVER, 0.85, 'c'); return
    if kind == 'b4':
        psi_ = 2 * math.pi * ss(0.22, 0.92, u)
        p2 = (PH[:, 0] + PH[:, 1] + psi_) % (2 * math.pi)
        for k, (xa, ya, lab) in enumerate(((PH[:, 0], PH[:, 1], 'first and second'), (PH[:, 0], p2, 'first and third'), (PH[:, 1], p2, 'second and third'))):
            x0 = 80 + 160 * k
            rect(c, x0, 78, x0 + 112, 190, SILVER, 0.6, 1.0)
            for j in range(70): circ(c, x0 + 4 + 104 * xa[j] / (2 * math.pi), 82 + 104 * ya[j] / (2 * math.pi), 1.5, CYAN, 0.85, fill=True)
            text(c, lab, x0 + 56, 208, 10.5, SILVER, 0.9, 'c')
        psidial(c, 584, 126, psi_)
        text(c, 'ψ is turned through a full circle: each cloud stays evenly spread', 290, 238, 10.5, SILVER, 0.85 * ss(0.3, 0.45, u), 'c'); return
    if kind == 'b5':
        circ(c, CX, 168, 80, CYAN, 0.4, 1.0); seg(c, CX, 168 - 88, CX, 168 - 72, SILVER, 0.6, 1.0)
        g = -math.pi / 2 + 2 * math.pi * ss(0.08, 0.7, u)
        circ(c, CX + 80 * math.cos(g), 168 + 80 * math.sin(g), 3.5, (255, 255, 255), 1, fill=True); circ(c, CX - 80 * math.cos(g), 168 - 80 * math.sin(g), 3, CYAN, 0.8, fill=True)
        e = ss(0.7, 0.85, u); g2 = -math.pi / 2 + 0.12
        seg(c, CX + 70 * math.cos(g2), 168 + 70 * math.sin(g2), CX + 92 * math.cos(g2), 168 + 92 * math.sin(g2), SILVER, e, 1.2, dash=(3, 3))
        text(c, 'reference return', CX + 60, 168 - 92, 10.5, SILVER, e); text(c, 'seam', CX - 8, 168 - 92, 10.5, SILVER, 0.7, 'r'); return
    if kind == 'b6':
        cx, cy, Rr = CX, 318.0, 230.0
        line(c, [(cx + Rr * math.sin(q), cy - Rr * math.cos(q)) for q in np.linspace(-0.6, 0.6, 50)], CYAN, 0.4, 1.0)
        seg(c, cx, cy - Rr - 14, cx, cy - Rr + 14, SILVER, 0.85, 1.0, dash=(3, 3)); text(c, 'reference', cx, cy - Rr - 20, 10, SILVER, 0.85, 'c')
        m = -0.16 * ss(0.1, 0.35, u)
        gx, gy = cx + Rr * math.sin(m), cy - Rr * math.cos(m)
        seg(c, gx, gy - 12, gx, gy + 12, (255, 255, 255), 1, 1.4); text(c, 'true return', gx - 8, gy - 16, 10, (255, 255, 255), ss(0.2, 0.35, u), 'r')
        e = ss(0.4, 0.55, u)
        seg(c, gx, gy + 20, cx, cy - Rr + 20, GOLD, e, 1.3); text(c, 'the difference, magnified', (gx + cx) / 2, gy + 36, 10, GOLD, e, 'c')
        text(c, 'ΔΘ − reference  =  −α⁶ · (K/S) · F² · (μ + S·F/2)  +  smaller terms', CX, 196, 13.5, (255, 255, 255), ss(0.5, 0.65, u), 'c')
        text(c, 'α: the inverse speed of the turn    μ: launch momentum    F: the force of the three modes    S: length of the turn', CX, 220, 9.5, SILVER, 0.85 * ss(0.6, 0.75, u), 'c')
        return
    if kind == 'b7':
        psi_ = 2 * math.pi * 2 * ss(0.18, 0.95, u)
        sheaf(c, psi_, 1.0)
        psidial(c, 590, 96, psi_)
        gx0, gy0, gw, gh = 440.0, 215.0, 150.0, 34.0
        seg(c, gx0, gy0, gx0 + gw, gy0, SILVER, 0.5, 0.9); seg(c, gx0, gy0 - gh - 6, gx0, gy0 + gh + 6, SILVER, 0.5, 0.9)
        n = max(2, int(120 * ss(0.18, 0.95, u)))
        line(c, [(gx0 + gw * k / 120, gy0 + gh * math.cos(2 * math.pi * 2 * k / 120)) for k in range(n)], (255, 255, 255), 1, 1.4)
        text(c, 'the centre, as ψ turns', gx0 + gw / 2, gy0 + gh + 22, 10, SILVER, 0.85, 'c')
        text(c, 'each dot: one return', 96, 150, 10, GOLD, 0.9, 'c')
        text(c, 'scatter and shift in their true proportion: the shift is less than a third of the spread', 250, 304, 9.5, SILVER, 0.75, 'c'); return
    if kind == 'b8':
        R8 = 88.0; H8 = R8 * aq.HOME
        vessel(c, 1, CX, 180, R8, H8, ring=False); streamlines(c, 0.8, tq * 0.6, CX, 180, R8, H8, dots=True, surfaces=(A12,))
        seg(c, CX, 180 - H8 - 12, CX, 180 + H8 + 12, SILVER, 0.4, 0.9, dash=(4, 4))
        e = ss(0.2, 0.5, u)
        pts = [(CX + 46 * math.cos(q), 180 - H8 - 16 + 11 * math.sin(q)) for q in np.linspace(0.3, 0.3 + 5.2 * e, 40)]
        line(c, pts, VIOLET, (e > 0) * 1.0, 1.6)
        if e > 0.05: arrow(c, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], VIOLET, 1, 1.6, 6)
        text(c, 'a small twist about the axis', CX, 180 + H8 + 30, 11, VIOLET, e, 'c'); return
    if kind in ('b9', 'b10'):
        tw = ss(0.3, 0.9, u) if kind == 'b9' else 1.0
        if kind == 'b9':
            for k, x in enumerate((130, 250, 370)):
                circ(c, x, 140, 34, SILVER, 0.5, 1.0); seg(c, x - 38, 140, x + 38, 140, SILVER, 0.25, 0.8); seg(c, x, 102, x, 178, SILVER, 0.25, 0.8)
                for j in range(40):
                    q = PH[j, 0] + k * 2.1 + 0.25 * tw * math.sin(PH[j, 1] + k)
                    r = 22 + 2.5 * math.sin(3 * PH[j, 1] + k)
                    circ(c, x + r * math.cos(q), 140 + r * math.sin(q), 1.4, CYAN, 0.85, fill=True)
                text(c, ('first', 'second', 'third')[k] + ' amplitude', x, 196, 10, SILVER, 0.85, 'c')
            seg(c, 130, 232, 370, 232, SILVER, 0.5, 1.0); circ(c, 130 + 240 * tw, 232, 5, VIOLET, 1, fill=True); text(c, 'twist', 250, 252, 10.5, VIOLET, 0.95, 'c')
            seg(c, 480, 200, 600, 200, SILVER, 0.6, 1.0); bar(c, 540, 200, 70 * tw, GOLD, 0.95, 30)
            text(c, 'triple relation', 540, 222, 10.5, GOLD, 1, 'c'); text(c, 'none without the twist', 540, 238, 9.5, SILVER, 0.8, 'c')
            text(c, '+', 572, 150, 16, GOLD, tw); text(c, 'the read was −', 540, 96, 9.5, SILVER, 0.8, 'c')
        else:
            for k, (x, lab, on) in enumerate(((200, 'shifted coordinates', True), (440, 'unshifted coordinates', False))):
                rect(c, x - 100, 84, x + 100, 250, SILVER, 0.5, 1.0, r=6)
                seg(c, x - 60, 210, x + 60, 210, SILVER, 0.6, 1.0)
                if on: bar(c, x, 210, 80, GOLD, 0.95, 34)
                else: seg(c, x - 17, 210, x + 17, 210, GOLD, 1, 2.2)
                text(c, lab, x, 104, 11, (255, 255, 255), 0.95, 'c'); text(c, 'the relation is present' if on else 'absent at this order', x, 236, 10.5, GOLD if on else SILVER, 0.95, 'c')
        return
    if kind == 'b11':
        def formula(y, parts, a):
            f = skia.Font(TF, 13.5); wd = sum(f.measureText(p_) for p_ in parts); x = CX - wd / 2
            for i, p_ in enumerate(parts):
                wp = f.measureText(p_)
                if p_.strip() == 'K':
                    rect(c, x - 3, y - 15, x + wp + 3, y + 6, GOLD, a, 1.3, r=3); text(c, p_, x, y, 13.5, GOLD, a)
                else: text(c, p_, x, y, 13.5, (255, 255, 255), 0.92 * a)
                x += wp
        text(c, 'the read', CX, 100, 10.5, SILVER, 0.85, 'c'); formula(124, ['−¾ · ', 'K', ' · b₀b₁b₂ · ρ₀ρ₁ρ₂ · α⁶ · cos ψ'], ss(0.05, 0.2, u))
        text(c, 'the write', CX, 176, 10.5, SILVER, 0.85 * ss(0.25, 0.4, u), 'c'); formula(200, ['+ ', 'K', '/(2S) · b₀b₁b₂ · (ρ₀²ρ₁² + ρ₀²ρ₂² + ρ₁²ρ₂²) · α⁵'], ss(0.25, 0.4, u))
        text(c, 'K belongs to the shape of the turn. Every other factor belongs to the measurement.', CX, 252, 10.5, SILVER, 0.9 * ss(0.5, 0.65, u), 'c'); return
    if kind == 'b12':
        lam = ss(0.15, 0.75, u)
        k = float(np.interp(lam, np.linspace(0, 1, 21), KL))
        seg(c, 90, 170, 400, 170, SILVER, 0.35, 0.9)
        jm = J_.mean()
        curve(c, 90 + 310 * S_, 170 - 70 * ((1 - lam) * J_ + lam * jm), GOLD, 1, 1.5)
        text(c, 'inertia along the turn', 245, 192, 10.5, GOLD, 0.95, 'c')
        for i, lab in enumerate(('read', 'write')):
            x = 470 + 70 * i
            seg(c, x - 24, 230, x + 24, 230, SILVER, 0.6, 1.0); bar(c, x, 230, (70 if i == 0 else -0) * k if i == 0 else 70 * k, GOLD, 0.95, 26); text(c, lab, x, 248, 10.5, SILVER, 0.9, 'c')
        text(c, 'K = %.0f%% of its value' % (100 * k), 505, 120, 11.5, (255, 255, 255), 0.95, 'c'); return

def q13(c, kind, u, tb, tq):
    if kind == 'title': return
    glow_point(c)

VIS = dict(VIS_A); VIS[12] = q12; VIS[13] = q13
LIT = {6: 'turn', 7: 'turn', 8: 'turn', 9: 'read', 10: 'all', 11: 'kept', 12: 'read', 13: 'all'}
NOTE = dict(title='the question', case='a concrete case first', hold='the case, held in motion', show='shown', show2='shown, second view', show3='shown, third view', found='the discovery',
            open='what it leaves open', cards='three statements kept apart')

def mini_square(c, x, y, lit):
    for i in range(4):
        on = lit == 'all' or (lit == 'write' and i in (0, 1)) or (lit == 'turn' and i in (1, 2)) or (lit == 'read' and i in (2, 3))
        rect(c, x + 11 * i, y, x + 11 * i + 8, y + 5, CYAN if on else SILVER, 0.95 if on else 0.4, 0.9, fill=on)
    for i in (1, 2):
        on = lit in ('all', 'kept')
        rect(c, x + 11 * i, y + 9, x + 11 * i + 8, y + 14, GOLD, 0.95 if on else 0.4, 0.9, fill=on)

SURF = skia.Surface(W, FH)
_idx = [0]
def frame_logos(t, T):
    L = tl.LOGOS
    i = _idx[0]
    if not (L[i][0] <= t < L[i][0] + L[i][1]):
        i = next((k for k, e in enumerate(L) if e[0] <= t < e[0] + e[1]), len(L) - 1); _idx[0] = i
    t0, dur, kind, q, bi, words = L[i]
    u = min(1.0, max(0.0, (t - t0) / dur)); tb = t - t0
    c = SURF.getCanvas(); ground(c)
    if kind == 'part':
        a = win(u, 0.0, 1.0, 0.18)
        text(c, 'L O G O S', CX, 150, 11, GOLD, a, 'c'); text(c, words, CX, 186, 19, (255, 255, 255), a, 'c')
        slug(c, T, 'LOGOS · understanding', 'Part ' + words, 'part title'); return
    tq = t - next(e[0] for e in L if e[3] is q)
    text(c, tl.PARTS[q['part']], 14, 18, 9.5, SILVER, 0.55); text(c, q['prov'], W - 14, 18, 9.5, SILVER, 0.6, 'r')
    if q['n'] in LIT:
        lit = LIT[q['n']]
        if q['n'] == 12 and kind in ('b8', 'b9', 'b10'): lit = 'write'
        mini_square(c, W - 58, 28, lit)
    if kind == 'title':
        a = win(u, 0.0, 1.0, 0.2)
        text(c, 'Question %d' % q['n'], CX, 150, 11, GOLD, a, 'c'); wrap(c, q['title'], CX, 184, 540, 19, (255, 255, 255), a, 'c')
    else:
        text(c, q['title'], CX, 46, 14, (255, 255, 255), 0.9, 'c')
        VIS[q['n']](c, kind, u, tb, tq)
        a = win(u, 0.0, 1.0, min(0.12, 0.8 / dur))
        if kind == 'found': col, s = GOLD, words
        elif kind == 'open': col, s = SILVER, '→  ' + words
        else: col, s = (255, 255, 255), words
        if s: wrap(c, s, CX, 322, 596, 12.5, col, 0.95 * a, 'c', 1.32, TFI if kind == 'open' else None)
    note = NOTE.get(kind, 'A12, beat %s of 12' % kind[1:] if kind.startswith('b') else kind)
    slug(c, T, 'LOGOS · understanding', 'Q%d · %s' % (q['n'], q['title']), note)

def grab():
    return SURF.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
