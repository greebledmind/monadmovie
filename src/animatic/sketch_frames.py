"""Still sketches of the proposed two-frame pictures (Computational Reorientation). Not part of the animatic build.
Run: python3 sketch_frames.py out.jpg"""
import sys, math
import numpy as np, skia
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import aq
from core import *

WH = (255, 255, 255)
SURF = skia.Surface(W, H + SLUG)


def frames(c, title, unit, kind_note, enc_y=150, dec_y=214, enc_words='encode', dec_words='decode'):
    ground(c)
    text(c, title, CX, 40, 14.5, WH, 0.92, 'c')
    text(c, 'PHYSICAL FRAME', 24, 66, 8.5, SILVER, 0.6); text(c, 'COMPUTATIONAL FRAME', W - 24, 66, 8.5, SILVER, 0.6, 'r')
    seg(c, CX, 76, CX, 292, SILVER, 0.16, 1.0)
    arrow(c, CX + 24, enc_y, CX - 24, enc_y, SILVER, 0.75, 1.2, 5); text(c, enc_words, CX, enc_y - 7, 9.5, SILVER, 0.8, 'c', TFI)
    arrow(c, CX - 24, dec_y, CX + 24, dec_y, SILVER, 0.75, 1.2, 5); text(c, dec_words, CX, dec_y - 7, 9.5, SILVER, 0.8, 'c', TFI)
    slug(c, 0, 'LOGOS · understanding', unit, kind_note)
    c.drawRect(skia.Rect.MakeLTRB(0, H + 1, 62, H + SLUG), paint((0, 0, 0), 1, fill=True)); text(c, 'sketch', 8, H + 24, 11, GOLD, 0.9, tf=TFI)


def table(c, x, y, heads, rows, live, colw=34, rowh=22, gold_last=True):
    for j, h_ in enumerate(heads): text(c, h_, x + j * colw + colw / 2, y, 10.5, SILVER, 0.85, 'c')
    seg(c, x, y + 7, x + len(heads) * colw, y + 7, SILVER, 0.4, 0.9)
    for i, r in enumerate(rows):
        yy = y + 24 + i * rowh; on = i == live
        if on: rect(c, x - 4, yy - 14, x + len(heads) * colw + 4, yy + 6, GOLD, 0.16, fill=True, r=3); rect(c, x - 4, yy - 14, x + len(heads) * colw + 4, yy + 6, GOLD, 0.8, 1.0, r=3)
        for j, v in enumerate(r):
            last = j == len(r) - 1
            text(c, str(v), x + j * colw + colw / 2, yy, 12, GOLD if (last and gold_last) else WH, 0.95 if on else 0.5, 'c')


def cap(c, s):
    wrap(c, s, CX, 324, 596, 12.5, WH, 0.95, 'c', 1.3)


def valve(c, x, y, open_):
    circ(c, x, y, 11, INK, 1, fill=True); circ(c, x, y, 11, SILVER, 0.9, 1.2)
    if open_: seg(c, x - 8, y, x + 8, y, CYAN, 1, 2.4)
    else: seg(c, x, y - 8, x, y + 8, VIOLET, 1, 2.4)


def sketch_prologue(c):
    frames(c, 'What makes a computer a computer?', '0 · What makes a computer a computer?', 'prologue, second beat: the matter changes', 132, 236)
    # the first matter, as a ghost: two switches in a row and a lamp
    gy = 104
    seg(c, 40, gy, 84, gy, SILVER, 0.3, 1.0); seg(c, 84, gy, 104, gy, SILVER, 0.3, 1.0); seg(c, 104, gy, 150, gy, SILVER, 0.3, 1.0); seg(c, 150, gy, 170, gy, SILVER, 0.3, 1.0); seg(c, 170, gy, 222, gy, SILVER, 0.3, 1.0)
    for x in (84, 104, 150, 170): circ(c, x, gy, 2, SILVER, 0.35, fill=True)
    circ(c, 236, gy, 11, SILVER, 0.3, 1.0); seg(c, 229, gy - 7, 243, gy + 7, SILVER, 0.3, 0.9); seg(c, 229, gy + 7, 243, gy - 7, SILVER, 0.3, 0.9)
    text(c, 'two switches and a lamp', 268, gy - 14, 9.5, SILVER, 0.45, 'r', TFI)
    # the second matter: two valves in a row on a pipe, and a stream
    py = 188
    c.drawRect(skia.Rect.MakeLTRB(36, py - 7, 262, py + 7), paint(CYAN, 0.30, fill=True))
    seg(c, 36, py - 7, 262, py - 7, SILVER, 0.8, 1.1); seg(c, 36, py + 7, 262, py + 7, SILVER, 0.8, 1.1)
    valve(c, 104, py, True); valve(c, 188, py, True)
    for k in range(5): seg(c, 262 + 3 * k, py - 5 + 2.2 * k * k, 262 + 3 * (k + 1), py - 5 + 2.2 * (k + 1) * (k + 1), CYAN, 0.9, 2.0)
    text(c, 'open', 104, py + 30, 10, CYAN, 0.9, 'c'); text(c, 'open', 188, py + 30, 10, CYAN, 0.9, 'c'); text(c, 'runs', 276, py + 66, 10, CYAN, 0.9, 'c')
    text(c, 'two valves and a stream', 36, py - 22, 10, SILVER, 0.8)
    # the table, unchanged
    table(c, 404, 118, ['a', 'b', 'out'], [(0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 1)], 3, colw=46, rowh=26)
    text(c, 'the same table as before', 473, 252, 10, GOLD, 0.85, 'c', TFI)
    text(c, 'open means 1', 392, 284, 9.5, SILVER, 0.75); text(c, 'running means 1', 496, 284, 9.5, SILVER, 0.75)
    cap(c, 'The matter changed. The table did not.')


def vessel_state(c, x, y, moving, col=CYAN, r=40):
    circ(c, x, y, r, SILVER, 0.7, 1.1); circ(c, x, y, r - 3, SILVER, 0.22, 0.8)
    if moving:
        c.drawCircle(x, y, r - 4, paint(col, 0.16, fill=True))
        for k in (-1, 1): line(c, [(x + k * 13 + 9 * math.sin(q) * 0.5, y + 18 * math.cos(q)) for q in np.linspace(0, math.pi, 14)], col, 0.9, 1.4)
        circ(c, x, y - 14, 3.2, WH, 1, fill=True)
    else:
        circ(c, x, y, 2.2, SILVER, 0.55, fill=True)


def cell(c, x, y, filled, col=WH, s=13, a=1.0):
    rect(c, x - s, y - s, x + s, y + s, SILVER, 0.6 * a, 1.0, r=3)
    if filled: circ(c, x, y, 5, col, a, fill=True)


def sketch_exchange(c):
    frames(c, 'How is a state moved without loss?', '8a · How is a state moved without loss?', 'one exchange, two readings', 130, 246)
    y = 176
    vessel_state(c, 96, y, False); vessel_state(c, 216, y, True)
    seg(c, 136, y - 4, 176, y - 4, SILVER, 0.7, 1.0); seg(c, 136, y + 4, 176, y + 4, SILVER, 0.7, 1.0); text(c, 'channel open', 156, y - 14, 9.5, VIOLET, 0.9, 'c')
    line(c, [(96 + 120 * q, y - 58 - 14 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 24)], CYAN, 0.35, 1.0); arrow(c, 210, y - 60, 216, y - 56, CYAN, 0.5, 1.0, 4)
    text(c, 'at rest', 96, y + 62, 10, SILVER, 0.8, 'c'); text(c, 'moving', 216, y + 62, 10, CYAN, 0.9, 'c')
    text(c, 'after one period', 156, y + 86, 10, SILVER, 0.7, 'c', TFI)
    # first reading: two states trade places
    x0 = 356
    text(c, 'read as two states', x0, 100, 10, SILVER, 0.85)
    cell(c, x0 + 14, 126, True); cell(c, x0 + 42, 126, False); arrow(c, x0 + 64, 126, x0 + 92, 126, SILVER, 0.7, 1.1, 5); cell(c, x0 + 114, 126, False); cell(c, x0 + 142, 126, True)
    text(c, 'they trade places', x0 + 166, 130, 10.5, WH, 0.9)
    seg(c, x0, 158, 612, 158, SILVER, 0.2, 0.8)
    # second reading: one bit held across the two vessels
    text(c, 'read as one bit across two vessels', x0, 184, 10, SILVER, 0.85)
    text(c, 'left moving is 0, right moving is 1', x0, 200, 9.5, GOLD, 0.8, tf=TFI)
    text(c, '0', x0 + 28, 240, 22, WH, 0.95, 'c'); arrow(c, x0 + 64, 232, x0 + 92, 232, SILVER, 0.7, 1.1, 5); text(c, '1', x0 + 128, 240, 22, GOLD, 0.95, 'c')
    text(c, 'it turns over', x0 + 166, 236, 10.5, WH, 0.9)
    cap(c, 'Nothing in the water changed. The reading changed.')


def sketch_junction(c):
    frames(c, 'How does a continuous quantity make a discrete decision?', '9 · How does a continuous quantity make a discrete decision?', 'the junction, four ways at once', 120, 262)
    jx, jy = 116, 176
    seg(c, 30, jy - 54, jx, jy, CYAN, 0.95, 2.2); seg(c, 30, jy + 54, jx, jy, CYAN, 0.3, 1.2); seg(c, jx, jy, 176, jy, SILVER, 0.6, 1.2)
    circ(c, jx, jy, 6, WH, 0.9, fill=True)
    text(c, 'input: on', 26, jy - 62, 10, CYAN, 0.9); text(c, 'input: off', 26, jy + 72, 10, SILVER, 0.7); text(c, 'reference', 180, jy - 6, 10, SILVER, 0.7)
    gx = 258
    seg(c, gx, jy - 62, gx, jy + 62, SILVER, 0.6, 1.0)
    for k, lab in enumerate(('0', '⅓', '⅔')):
        yy = jy + 52 - 52 * k; seg(c, gx - 5, yy, gx + 5, yy, SILVER, 0.7, 1.0); text(c, lab, gx - 10, yy + 4, 10, SILVER, 0.8, 'r')
    line(c, [(gx + 8, jy), (gx + 17, jy - 5), (gx + 17, jy + 5)], WH, 1, 1, close=True, fill=True)
    text(c, 'level', gx, jy + 80, 9.5, SILVER, 0.7, 'c')
    # sum
    x0 = 360
    text(c, 'the sum', x0, 96, 10, SILVER, 0.85); text(c, '1 + 0 = 1', x0 + 2, 120, 15, WH, 0.95)
    # threshold with the two windows of the bias
    tx = 492
    text(c, 'the threshold', tx - 22, 96, 10, SILVER, 0.85)
    seg(c, tx, 108, tx, 204, SILVER, 0.6, 1.0)
    for k, lab in enumerate(('0', '⅓', '⅔')):
        yy = 196 - 40 * k; seg(c, tx - 4, yy, tx + 4, yy, SILVER, 0.7, 1.0); text(c, lab, tx - 9, yy + 4, 9.5, SILVER, 0.8, 'r')
    rect(c, tx + 8, 116, tx + 16, 156, GOLD, 0.30, fill=True); rect(c, tx + 8, 156, tx + 16, 196, COOL, 0.30, fill=True)
    text(c, 'NAND window', tx + 52, 124, 9.5, GOLD, 0.9); text(c, 'NOR window', tx + 52, 184, 9.5, COOL, 0.9)
    seg(c, tx - 6, 136, tx + 46, 136, WH, 0.95, 1.3, dash=(4, 3)); text(c, 'bias', tx + 52, 140, 9.5, WH, 0.95)
    line(c, [(tx - 24, 156), (tx - 33, 151), (tx - 33, 161)], WH, 1, 1, close=True, fill=True)
    # truth table
    table(c, x0, 228, ['a', 'b', 'sum', 'out'], [(0, 0, 0, 1), (1, 0, 1, 1), (1, 1, 2, 0)], 1, colw=30, rowh=19)
    text(c, 'below the bias reads 1', 496, 262, 9.5, SILVER, 0.75)
    text(c, '(0, 1) as (1, 0)', 496, 278, 9.5, SILVER, 0.55, tf=TFI)
    cap(c, 'One level of water, read as a sum, against a threshold, and as a row of a table.')


def sketch_reversal(c):
    frames(c, 'Can a computation lose nothing?', '11 · Can a computation lose nothing?', 'four things tracked; each wire on two vessels', 204, 122, 'encode', 'decode')
    prog, x = [0, 1, 1, 0], (1, 0)
    now = aq.S_run(prog, x)
    ys = [122 + 40 * i for i in range(4)]
    # physical: four wires, each on two vessels; the moving vessel is the bit
    text(c, 'rail 0', 112, 96, 9.5, SILVER, 0.7, 'c'); text(c, 'rail 1', 176, 96, 9.5, SILVER, 0.7, 'c')
    for i, yy in enumerate(ys):
        for rl, xx in ((0, 112), (1, 176)):
            mv = now[i] == rl
            circ(c, xx, yy, 13, SILVER, 0.75, 1.1)
            if mv: c.drawCircle(xx, yy, 10, paint(CYAN, 0.85, fill=True))
        text(c, 'wire %d' % i, 40, yy + 4, 9.5, SILVER, 0.6)
    for a_, b_ in ((0, 1), (2, 3)):
        for xx in (112, 176): seg(c, xx, ys[a_] + 13, xx, ys[b_] - 13, VIOLET, 0.95, 2.0)
    text(c, 'channels opened by the input, for one period', 40, ys[3] + 38, 9.5, VIOLET, 0.9)
    rect(c, 92, ys[0] - 20, 196, ys[0] + 20, GOLD, 0.85, 1.1, r=10)
    text(c, 'root pair', 204, ys[0] - 8, 9.5, GOLD, 0.9)
    # computational: four registers
    x0 = 344
    rows = (('input', 104), ('program', 152), ('workspace', 208), ('output', 262))
    for lab, yy in rows: text(c, lab, x0, yy + 4, 10, SILVER, 0.8)
    for k, b in enumerate(x): text(c, str(b), x0 + 78 + 22 * k, 108, 13, VIOLET, 0.95, 'c')
    text(c, 'never changes', x0 + 130, 108, 9.5, SILVER, 0.6, tf=TFI)
    for k, b in enumerate(prog): cell(c, x0 + 82 + 30 * k, 152, bool(b), WH, 11, 0.45)
    text(c, 'home places', x0 + 196, 156, 9.5, SILVER, 0.6, tf=TFI)
    for k, b in enumerate(now):
        cell(c, x0 + 82 + 30 * k, 208, bool(b), WH, 11)
    for a_, b_ in ((0, 1), (2, 3)):
        seg(c, x0 + 82 + 30 * a_, 166, x0 + 82 + 30 * b_, 194, SILVER, 0.35, 0.9); seg(c, x0 + 82 + 30 * b_, 166, x0 + 82 + 30 * a_, 194, SILVER, 0.35, 0.9)
    text(c, 'moved, not', x0 + 196, 204, 9.5, WH, 0.8, tf=TFI); text(c, 'overwritten', x0 + 196, 217, 9.5, WH, 0.8, tf=TFI)
    seg(c, x0 + 82, 222, x0 + 82, 248, GOLD, 0.8, 1.0, dash=(3, 3)); cell(c, x0 + 82, 262, True, GOLD, 11)
    text(c, 'a fresh bit takes the copy', x0 + 102, 266, 9.5, GOLD, 0.9)
    cap(c, 'After the forward run. The answer is copied out; then every exchange is undone and the program is home.')


if __name__ == '__main__':
    out = sys.argv[1]
    fr = []
    for f in (sketch_prologue, sketch_exchange, sketch_junction, sketch_reversal):
        f(SURF.getCanvas()); fr.append(SURF.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).copy())
    h, w = fr[0].shape[:2]
    sheet = np.zeros((2 * h, 2 * w, 4), np.uint8); sheet[..., 3] = 255
    for i, f in enumerate(fr): sheet[(i // 2) * h:(i // 2 + 1) * h, (i % 2) * w:(i % 2 + 1) * w] = f
    skia.Image.fromarray(sheet, colorType=skia.kRGBA_8888_ColorType).save(out, skia.kJPEG, 92)
    for i, f in enumerate(fr): skia.Image.fromarray(np.ascontiguousarray(f), colorType=skia.kRGBA_8888_ColorType).save(out.replace('.jpg', '_%d.png' % (i + 1)), skia.kPNG)
    print(out, sheet.shape)
