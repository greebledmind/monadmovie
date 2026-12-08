"""From A12 to Part V: the vessel recedes and what was kept stays in place; then, by a cut, the interior and its wall.

t1  one turn of water in section, and beside it the same turn as a circle with its seam and the constant of its shape, K (gold)
t2  the water and the wall fade; nothing gold moves or dims
t3  a cut, not a morph: the picture of inside, wall and outside arrives where the circle stood. A dashed ghost marks the correspondence for a second.
"""
import math
import numpy as np
from core import *
import nous_panels as NP
import p7_witness as P7

A_S = 0.42                                                          # the surface of the A12 scenes
KX, KY, KR = P7.CXW, P7.CYW, P7.RR                                  # the circle stands where the interior ring of Part V will stand
RDX = P7.BX                                                         # the kept reading stands where the reading at the wall will stand
VX, VY, VR = 452.0, 172.0, 86.0
WH = (255, 255, 255)


def _i(tq): return ((tq * 0.11) % 1.0) * 240


def _chart(i):
    u, w, v, P = NP.TURNS[A_S]
    return KX + KR * (NP.along(u, i) - 0.5) / A_S, KY - KR * NP.along(v, i) / A_S


def kept(c, tq, seam=1.0, num=1.0, dashed=False, a=1.0):
    """What remains of the turn without the water: a circle, the angle on it, a seam, the constant K of its shape. Gold; or, dashed in silver, its ghost."""
    col, d = (SILVER, (3, 3)) if dashed else (GOLD, None)
    circ(c, KX, KY, KR, col, a, 1.3, dash=d)
    if not dashed:
        px, py = _chart(_i(tq)); seg(c, KX, KY, px, py, GOLD, a, 1.6); circ(c, px, py, 3.2, GOLD, a, fill=True); circ(c, KX, KY, 1.8, GOLD, a, fill=True)
    if seam > 0:
        seg(c, KX + KR - 9, KY, KX + KR + 9, KY, col, a * seam, 2.0 if not dashed else 1.0, dash=d)
        circ(c, RDX, KY, 3.6 if not dashed else 6.0, col, a * seam, 1.0, fill=not dashed, dash=d)
    if num > 0:
        rect(c, RDX + 14, KY - 11, RDX + 36, KY + 11, col, a * num, 1.3 if not dashed else 1.0, r=3)
        if not dashed: text(c, 'K', RDX + 25, KY + 5, 13.5, GOLD, a * num, 'c')


def carrier(c, tq, a):
    """The water: wall, one surface in section, a parcel on it, and the thread to its angle on the circle."""
    if a <= 0: return
    u, w, v, P = NP.TURNS[A_S]; i = _i(tq); RY = VR * NP.ETA
    NP.vessel(c, a, VX, VY, VR, RY, ring=False); NP.streamlines(c, a, 0.0, VX, VY, VR, RY, dots=False, surfaces=(0.2, A_S))
    x, y = NP.sect(u, w, VX, VY, VR, RY, 1)
    xi, yi = NP.along(x, i), NP.along(y, i)
    for j in range(1, 26): circ(c, NP.along(x, i - j), NP.along(y, i - j), 1.2, WH, 0.5 * a * (1 - j / 26), fill=True)
    circ(c, xi, yi, 3, WH, a, fill=True)
    px, py = _chart(i); seg(c, xi, yi, px, py, SILVER, 0.22 * a, 0.8, dash=(2, 5))
    text(c, 'one turn of water, in section', VX, VY + VR + 22, 9.5, SILVER, 0.75 * a, 'c', TFI)


def interior(c, tb):
    """The picture Part V begins from (seed E): inside, a wall, outside."""
    P7.content(c, 1.2 + 0.55 * tb, 1.0, True)
    seg(c, 300, 92, 300, 262, SILVER, 0.3, 0.9, (3, 5)); text(c, 'outside', 400, 176, 11, SILVER, 0.85, 'c', TFI)


def transit(c, kind, u, tb, tq):
    if kind == 't3':
        interior(c, tb); g = 1 - ss(0.7, 1.3, tb)
        if g > 0: kept(c, tq, dashed=True, a=0.8 * g)
        return
    if kind == 't1': wa, seam, num = 1.0, ss(0.30, 0.45, u), ss(0.52, 0.66, u)
    else: wa, seam, num = 1 - ss(0.12, 0.55, u), 1.0, 1.0
    layer(c, wa, lambda: carrier(c, tq, 1.0))
    la = (ss(0.1, 0.3, u) if kind == 't1' else 1.0)
    text(c, 'the same turn, as a circle', KX, KY + KR + 34, 9.5, SILVER, 0.75 * la, 'c', TFI)
    text(c, 'seam', KX + KR + 2, KY - 12, 9, SILVER, 0.75 * seam, 'c', TFI)
    kept(c, tq, seam, num)
