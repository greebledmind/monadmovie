"""Sketch of the sound for the animatic: the plates' track played on the film's clocks (plate_sound), plus the ten motifs as simple tones."""
import sys, math
import numpy as np
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import tl
import nous_panels as NP
import logos_v as LV
import logos_x as LX
import logos_y as LY
import logos_z as LZ
import plate_sound as PS
SR = 22050
N = int(tl.TOTAL * SR) + SR
mix = np.zeros((N, 2), np.float32)

def put(x, t0, gain=1.0):
    i = int(t0 * SR); n = min(len(x), N - i)
    if n > 0: mix[i:i + n] += gain * x[:n]

def ease(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

def tone(f, t0, dur, amp, pan=0.0, attack=0.02, decay=None, release=0.4, fm=None):
    n = int(dur * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * f * t if fm is None else 2 * np.pi * np.cumsum(f * (1 + fm(t))) / SR
    env = np.minimum(1.0, t / attack) * np.minimum(1.0, (dur - t) / release)         # every tone closes to nothing: one cut off while it sounds is a click
    if decay: env *= np.exp(-t / decay)
    x = (amp * env * np.sin(ph)).astype(np.float32)
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    put(np.stack([x * l, x * r], 1), t0)

def drone(t0, t1, amp, fade=1.5):
    for f, a in ((55, 1.0), (110, 0.55), (165, 0.3)):
        tone(f, t0, t1 - t0, amp * a, attack=fade, release=fade)

def tick(t0, amp):
    n = int(0.03 * SR); x = (np.random.default_rng(1).normal(size=n) * np.exp(-np.arange(n) / (0.004 * SR)) * amp).astype(np.float32)
    put(np.stack([x, x], 1), t0)

# One sound for one operation, whatever carries it. The carrier changes only the colour of the tone, never its pitch.
TIMBRE = dict(marks=(), dial=(), water=((2, 0.35),), pendulums=((3, 0.3),), lattice=((2, 0.2), (3, 0.2), (5, 0.1)))

def voiced(f, t0, dur, amp, carrier, **kw):
    tone(f, t0, dur, amp, **kw)
    for h, g in TIMBRE[carrier]: tone(f * h, t0, dur, amp * g, **kw)

def exchange(t0, dur, carrier='marks', back=False, amp=0.4):
    """The exchange: one tone hands its strength to another over one period (the model's energy on each side)."""
    m = int(dur * SR); x = np.arange(m) / m; tt = np.arange(m) / SR
    e1 = 0.5 * (1 + np.cos(np.pi * x)); fade = np.minimum(1, np.minimum(tt / min(0.5, dur / 4), (dur - tt) / min(0.8, dur / 3)))
    if back: e1 = 1 - e1
    def v(f): return sum(g * np.sin(2 * np.pi * f * h * tt) for h, g in ((1, 1.0),) + TIMBRE[carrier])
    a = (amp * A * fade * e1 * v(220)).astype(np.float32); b = (amp * A * fade * (1 - e1) * v(330)).astype(np.float32)
    put(np.stack([a * 0.9 + b * 0.2, a * 0.2 + b * 0.9], 1), t0)

def acts(t0, dur, carriers):
    """A turn and a reading on each carrier in succession (core.swap_phase): the same two pitches, a different colour."""
    n = len(carriers)
    for k, cr in enumerate(carriers):
        voiced(440, t0 + (k + 0.08) * dur / n, 3, 0.4 * A, cr, decay=1.6); voiced(660, t0 + (k + 0.58) * dur / n, 3, 0.4 * A, cr, decay=1.6)

def recolour(t0, t1, old, new='lattice', f=330.0, amp=0.16):
    """A change of carrier under one held tone (logos_x.stage): the old carrier's colour leaves, for a moment the tone is
    bare, then the new colour arrives. The pitch does not move."""
    a0, a1 = t0 - 0.6, t1 + 2.0; m = int((a1 - a0) * SR); tt = a0 + np.arange(m) / SR; tm = 0.5 * (t0 + t1)
    sm = lambda a, b: np.clip((tt - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((tt - a) / (b - a), 0, 1))
    env = sm(a0, a0 + 0.6) * (1 - sm(a1 - 1.6, a1)); x = np.sin(2 * np.pi * f * (tt - a0))
    for h, g in TIMBRE[old]: x = x + g * (1 - sm(t0, tm)) * np.sin(2 * np.pi * f * h * (tt - a0))
    for h, g in TIMBRE[new]: x = x + g * sm(tm, t1) * np.sin(2 * np.pi * f * h * (tt - a0))
    x = (amp * A * env * x).astype(np.float32); put(np.stack([x, x], 1) * 0.7, a0)

# ---- first NOUS: the plates' track on the first NOUS's clock (the picture's map, tl.n1_old), rendered, not stretched
put(PS.render(np.interp(np.arange(int(tl.N1_LEN * SR)) / SR, tl.N1_START, tl.OLD), SR), 0.0)
rms = float(np.sqrt((mix[:int(tl.N1_LEN * SR)] ** 2).mean()))
A = rms * 1.1                                                # reference amplitude for synthesized material
ev = {k: tl.old_n1(v) for k, v in tl.EVENT_OLD.items()}
for f in (220, 330, 550): tone(f, ev['TRIAD_ON'], ev['SEAM_RETURN'] - ev['TRIAD_ON'] + 2, 0.22 * A, attack=1.0, release=1.5)
tone(1100 * 1.006, ev['SEAM_RETURN'], 4, 0.18 * A, decay=1.4)
# ---- bridges
drone(tl.T_B1 - 1.0, tl.T_LOGOS + 2.0, 0.9 * A); drone(tl.T_B2 - 2.0, tl.T_N2 + 2.0, 0.9 * A)       # the second bridge's drone stays until the second NOUS has come in
# ---- LOGOS
T0 = tl.T_LOGOS
drone(T0, tl.T_B2, 1.05 * A, 2.5)
GL = dict(title=((440,), 2.5, 0.5), found=((660, 880), 2.5, 0.4), open=((330,), 2.0, 0.4))
for (t0, dur, kind, q, bi, words) in tl.LOGOS:
    t = T0 + t0
    if kind == 'part':
        for f in (110, 165, 220): tone(f, t, dur, 0.35 * A, attack=1.2, release=1.5)
        continue
    if kind in GL:
        for f in GL[kind][0]: tone(f, t, 4, GL[kind][2] * A, decay=GL[kind][1])
    else:
        tone(523.25, t, 2, 0.14 * A, decay=0.9)
    n = q['n']
    if n == 2 and kind == 'case':
        for k, f in enumerate((110, 220)): tone(f, t + 1.3 * k, 3, 0.4 * A, decay=1.3)
    if n == 2 and kind == 'show':
        for f, uu in ((440, 0.08), (880, 0.5)): tone(f, t + uu * dur, 3, 0.4 * A, decay=1.3)
    if n == 0 and kind == 'p1':                                      # written, turned, read: once, on the dial
        for f, uu in ((330, 0.434), (440, 0.512), (660, 0.803)): tone(f, t + uu * dur, 4, 0.45 * A, decay=1.8)
    if n == 0 and kind == 'p2': acts(t, dur, ('dial', 'water', 'lattice'))
    if kind == 'recap': acts(t, dur, ('dial', 'water', 'lattice'))
    if n == 5 and kind == 'case': exchange(t + 0.05 * dur, 3.0, 'marks')
    if n == 5 and kind == 'show3':
        for k in range(12):
            tone([330, 415.3, 494][k % 3], t + (k + 1) * dur / 13.2, 1.5, 0.3 * A, pan=-0.5, decay=0.5); tone([165, 196, 220, 262][k % 4], t + (k + 1) * dur / 13.2, 1.5, 0.3 * A, pan=0.5, decay=0.5)
    if n == 8 and kind == 'show':
        for k in range(1, 4): tone(330, t + k * dur * 0.8 / 3, 1.5, 0.35 * A, pan=-0.4, decay=0.5)
        for k in range(1, 5): tone(247, t + k * dur * 0.8 / 4, 1.5, 0.35 * A, pan=0.4, decay=0.5)
    if n == 8 and kind == 'show3':                                   # study 3: the same exchange, run three times under different readings
        for tb_ in (1.5, 16.5, 27.9): exchange(t + tb_, 7.0, 'pendulums')
    if n == 11 and kind == 'case':                                   # one exchange every three seconds; the carrier changes beneath it (logos_c.q11)
        t_end = T0 + next(e[0] for e in tl.LOGOS if e[3] is q and e[2] == 'xfde')        # until the three roads are drawn, which sound their own
        tq0 = t0 - next(e[0] for e in tl.LOGOS if e[3] is q)          # the picture's carriers change on scene time, not beat time
        for k in range(int((t_end - t) / 3.0)):
            cr = ('water', 'pendulums', 'lattice')[min(2, max(0, int((tq0 + 3.0 * k + 1.5 - 2.0) / 7.0)))]
            exchange(t + 3.0 * k, 3.0, cr, back=bool((k + 1) % 2), amp=0.32)
    if n == 9 and kind == 'show':                                    # study 4: one tone for each setting of the inputs, pitched by the level
        for tk, x1, x2 in LV.P4.KEYS[1:-1]:
            tb_ = tk - 0.4 if tk < 9.0 else 8.6 + (tk - 15.4)
            if 0 <= tb_ < dur: tone((262, 330, 392)[x1 + x2], t + tb_, 2, 0.3 * A, decay=0.8)
    # the architecture strand (logos_x): a carrier leaves under one held tone; each operation keeps the sound it already had
    if kind == 'xreg': recolour(t + 3.0, t + 5.6, 'marks')
    if kind == 'xa0':
        recolour(t + 2.2, t + 5.4, 'dial')
        for k, ts in enumerate(LX.A0_T): tone([330, 415.3, 494][(2 * (k + 1)) % 3], t + ts + 0.45, 1.5, 0.22 * A, pan=0.4, decay=0.5)       # the small register's step, as the three-dial sounded
    if kind == 'xcrt':
        recolour(t + 1.2, t + 4.2, 'dial')
        for k, ts in enumerate(LX.CRT_3): tone([330, 415.3, 494][LX.R3_SEQ[k + 1]], t + ts + 0.45, 1.5, 0.3 * A, pan=-0.5, decay=0.5)
        for k, ts in enumerate(LX.CRT_4): tone([165, 196, 220, 262][LX.R4_SEQ[k + 1]], t + ts + 0.45, 1.5, 0.3 * A, pan=0.5, decay=0.5)
    if kind == 'xex':                                                # the exchange, and the exchange again: the same cue, in the register's colour
        recolour(t + 2.0, t + 5.6, 'pendulums'); exchange(t + 7.0, 1.8, 'lattice', amp=0.32); exchange(t + 12.0, 1.8, 'lattice', back=True, amp=0.32)
    if kind == 'xmodes': recolour(t + 1.5, t + 5.0, 'water')
    if kind == 'xgate':                                              # each setting of the inputs sounds its level, as in study 4
        recolour(t + LX.G_OUT[0], t + LX.G_IN[1], 'water')
        for ts, (x1, x2) in zip(LX.G_T, LX.G_ROWS[1:]): tone((262, 330, 392)[x1 + x2], t + ts + 0.45, 2, 0.3 * A, decay=0.8)
    if kind == 'xo14':                                               # Part V opens from the instruments: each step sounds as the dials did, then the scene's numbers arrive
        for ts in LX.X14_T: tone(330, t + ts + 0.45, 1.5, 0.22 * A, decay=0.5)
        tone(392, t + 8.3, 2, 0.2 * A, decay=0.8); tone(523.25, t + 10.3, 2, 0.14 * A, decay=0.9)
    if kind == 'xo15':
        tone(415.3, t + LX.X15_3[0] + 0.45, 1.5, 0.24 * A, pan=-0.5, decay=0.5); tone(196, t + LX.X15_4[0] + 0.45, 1.5, 0.24 * A, pan=0.5, decay=0.5); tone(392, t + 8.4, 2, 0.2 * A, decay=0.8)
    if kind == 'xo16':
        for k, ts in enumerate(LX.X16_T): tone((330, 392, 330)[k], t + ts + 0.4, 1.5, 0.2 * A, decay=0.5)
        tone(392, t + 5.6, 2, 0.2 * A, decay=0.8)
    if kind == 'ti':
        for k in range(6): tone(523.25, t + 1.0 + 1.6 * k + 0.6, 2, 0.12 * A, decay=0.9)
    # architecture as expression (logos_y): the sounds the operations already have, in the order the pictures give them
    if kind == 'xa0f':
        for k, ts in enumerate(LY.A0F_T):
            tone(330, t + ts + 0.45, 1.5, 0.2 * A, pan=-0.4, decay=0.5)
            if k >= 2: tone(494, t + ts + 0.9, 1.5, 0.2 * A, pan=0.4, decay=0.5)                 # the small register answers only after the large one
        for f in (196, 207.65): tone(f, t + 5.9, 2.5, 0.16 * A, decay=1.0)                      # the class is torn
    if kind == 'xkinds':
        for k, ts in enumerate(LY.K_AT): tone((330, 440, 550, 660)[k], t + ts + 0.3, 2.5, 0.16 * A, decay=1.1)
    if kind == 'xves':
        recolour(t + LY.V_OUT[0], t + LY.V_OUT[1], 'water'); recolour(t + LY.V_BACK[0], t + LY.V_BACK[1], 'lattice', 'water')
        tq0 = LY.START[(6, 'xves')]; grid = np.arange(LY.V_OUT[1], LY.V_BACK[0], 0.02); fl = [math.floor(LY._ves_turns(tq0 + g)) for g in grid]
        for g, a_, b_ in zip(grid[1:], fl, fl[1:]):
            if b_ != a_: tone(660, t + g, 3, 0.3 * A, decay=1.4)                                 # the reading, once for each return
    if kind == 'xsim':
        for k in range(LY.SIM_N): tick(t + LY.SIM_SWEEP[0] + (k + 0.5) * (LY.SIM_SWEEP[1] - LY.SIM_SWEEP[0]) / LY.SIM_N, 0.22 * A)
        exchange(t + 12.2, 1.6, 'lattice', amp=0.32)
        for f in (660, 880): tone(f, t + 14.4, 3, 0.16 * A, decay=1.5)
    if kind == 'xctl':                                               # P and Q have a pitch each: the two orders are two melodies
        for ts, f in ((2.45, 330), (3.55, 415.3), (7.25, 415.3), (8.35, 330), (14.1, 330)): tone(f, t + ts, 1.8, 0.28 * A, decay=0.7)
        tick(t + 12.6, 0.5 * A)
    if kind == 'xmem':
        recolour(t + 1.4, t + 4.6, 'marks')
        for k, ts in enumerate(LY.MEM_T): tone((392, 330)[k % 2], t + ts + 0.45, 1.5, 0.24 * A, pan=-0.4, decay=0.6)
        for ts in LY.MEM_READ: tone(660, t + ts + 0.6, 3, 0.3 * A, pan=0.4, decay=1.4)
    if kind == 'xrev':
        for ts, f in zip(LY.REV_F + LY.REV_B, (330, 415.3, 415.3, 330)): tone(f, t + ts + 0.4, 1.8, 0.28 * A, decay=0.7)
        for f in (196, 207.65): tone(f, t + 9.8, 2.5, 0.14 * A, decay=1.0)                      # two states go to one
    if kind == 'xfde':
        for k, cr in enumerate(('lattice', 'pendulums', 'water')):
            exchange(t + LY.FD_P1 + 1.0, 1.6, cr, amp=0.14); exchange(t + LY.FD_P2[k] + 1.0, 1.6, cr, amp=0.3)
        for ts in (LY.FD_P1,) + LY.FD_P2: tone(660, t + ts + 3.5, 3, 0.2 * A, decay=1.2)
    if kind == 'cons':
        for k in range(len(LY.CB)):
            tone(440, t + LY.C_T0 + LY.C_DT * k, 2.5, 0.22 * A, decay=1.0)
            for f in (660, 880): tone(f, t + LY.C_T0 + LY.C_DT * k + 2.4, 2.5, 0.14 * A, decay=1.0)
        tone(196, t + LY.C_T0 + LY.C_DT * len(LY.CB) + 0.6, 2.5, 0.16 * A, decay=1.0)
    if kind == 'cyc':
        for ts, f in zip(LY.G_PICK_T, (330, 392, 440, 494)): tone(f, t + ts, 2.5, 0.24 * A, decay=1.0)
        tone(825, t + LY.G_GOLD, dur - LY.G_GOLD + 3, 0.16 * A, attack=0.8, release=2.5)
    if kind == 'arch':                                               # four beginnings, held together
        for k, f in enumerate((220, 330, 440, 550)): tone(f, t + LY.A_T(k) + 1.6, dur - LY.A_T(k) - 1.6 + 1.0, 0.13 * A, attack=0.8, release=1.8)
    if n == 10 and kind == 'show':
        tick(t + 0.40 * dur, 0.8 * A); tone(825, t + 0.40 * dur, dur * 0.6 + 6, 0.2 * A, attack=0.3, release=4.0)
    if n == 12 and kind == 'b3':
        t_end = T0 + next(e[0] + e[1] for e in tl.LOGOS if e[3] is q and e[2] == 'b7')
        for f in (220, 330, 550): tone(f, t, t_end - t, 0.2 * A, attack=1.5, release=2.0)
    if n == 12 and kind == 'b7':                                     # study 5: the centre's pitch follows minus the cosine of the offset; opposite offsets sound alike
        for (s0, s1), psi in zip(((1.0, 26.0), (26.0, 32.6), (32.6, 40.6), (40.6, dur)), (0.0, math.pi / 3, -math.pi / 3, math.pi / 2)):
            tone(1100 * (1 - 0.012 * math.cos(psi)), t + s0, s1 - s0, 0.17 * A, attack=0.8, release=0.8)
    if kind == 't1':                                                 # the water falls away under a tone that does not change
        t3 = T0 + next(e[0] + e[1] for e in tl.LOGOS if e[2] == 't3')
        tone(825, t + 0.3 * dur, t3 - t - 0.3 * dur, 0.18 * A, attack=1.0, release=2.0); drone(t, t + dur + 5.5, 0.5 * A, 3.0)
    if kind in ('v7', 'v8', 'v9'):                                   # the finding, at the study's last caption
        for f in GL['found'][0]: tone(f, t + {'v7': LV.P7, 'v8': LV.P8, 'v9': LV.P9}[kind].CAPS[-1][0], 4, GL['found'][2] * A, decay=GL['found'][1])
    if n == 12 and kind == 'b9':
        tone(1100, t + 0.3 * dur, 0.6 * dur, 0.17 * A, attack=1.0, release=1.5, fm=lambda tt, d=dur: 0.012 * np.minimum(1, tt / (0.6 * d)))
    if n == 12 and kind == 'b12':
        m = int(dur * SR); tt = np.arange(m) / SR; k = np.interp(tt / dur, [0, 0.15, 0.75, 1], [1, 1, 0, 0])
        x = (0.17 * A * k * np.sin(2 * np.pi * 1100 * tt)).astype(np.float32); put(np.stack([x, x], 1) * 0.7, t)
# ---- the final culmination (logos_z). Every sound is placed by the computation the picture shows: a reading is the reading's pitch (660),
# a row of an automaton sounds a note chosen by how many of its cells are on, placed left or right by where they lie. As the rows come
# faster the notes run together into a texture; taken back, the same rows sound in the opposite order, down to the one cell.
SCALE = (220.0, 247.0, 262.0, 294.0, 330.0, 392.0, 440.0, 494.0, 523.25, 587.0, 660.0)
def row_note(F, r, t, amp, dur=0.6, decay=0.22):
    row = F[r]; n = int(row.sum()); c_ = len(row) // 2; l, rr = int(row[:c_].sum()), int(row[c_ + 1:].sum())
    if n: tone(SCALE[n % len(SCALE)], t, dur, amp, pan=0.7 * (rr - l) / max(1, l + rr), decay=decay, release=min(0.4, dur / 2))
def crossings(fn, t1, n0, n1, dt=0.01):
    """The times at which the rising count fn(t) passes each whole number from n0 to n1."""
    g = np.arange(0.0, t1, dt); v = np.maximum.accumulate(np.array([fn(x) for x in g])); return {k: float(g[min(len(g) - 1, int(np.searchsorted(v, k)))]) for k in range(n0, n1 + 1)}
for (t0, dur, kind, q, bi, words) in tl.LOGOS:
    t = T0 + t0; n = q['n']
    if n < 21: continue
    if kind == 'tm1':
        for k_, f in (('marks', 220), ('tape', 330), ('read', 660), ('state', 440), ('table', 523.25)): tone(f, t + LZ.TM1[k_] + 0.3, 2.5, 0.22 * A, decay=1.0)
    if kind == 'tm2':                                                # each step: read, write, move
        for k in range(8):
            tk = t + LZ.TM2_T0 + LZ.TM2_D * k
            tone(660, tk + 0.05, 1.2, 0.22 * A, decay=0.4); tone(330, tk + 0.38 * LZ.TM2_D, 1.2, 0.2 * A, decay=0.4); tick(tk + 0.6 * LZ.TM2_D, 0.25 * A)
        for f in (660, 880): tone(f, t + LZ.TM2_T0 + 8 * LZ.TM2_D + 0.2, 3, 0.16 * A, decay=1.4)
    if kind == 'tm3':
        for j in range(9): tone(523.25, t + 2.3 + 0.6 * j, 1.2, 0.12 * A, decay=0.5)
        tone(825, t + 9.4, dur - 9.4 + 4, 0.14 * A, attack=0.8, release=2.5)
    if kind == 'uni1':
        tone(440, t + LZ.U1['once'], 1.5, 0.2 * A, decay=0.6); tone(330, t + LZ.U1['once'] + 1.3, 1.5, 0.2 * A, decay=0.6)
        tone(220, t + LZ.U1['loop'], dur - LZ.U1['loop'] + 1.0, 0.14 * A, attack=1.0, release=1.5)                       # a state that persists
        for k in range(int((dur - LZ.U1['rep']) / 2.6)): tick(t + LZ.U1['rep'] + 2.6 * k + 1.3, 0.25 * A)                 # a step that repeats
        for j, f in enumerate((330, 392, 440)): tone(f, t + LZ.U1['row'] + 0.6 + 1.1 * j, 1.5, 0.18 * A, decay=0.6)       # a row made longer
    if kind == 'uni2':
        for k in range(8):
            tk = t + LZ.U2_T0 + LZ.U2_D * k; tone(660, tk + 0.05, 0.9, 0.2 * A, decay=0.3); tone(330, tk + 0.4 * LZ.U2_D, 0.9, 0.2 * A, decay=0.3); tick(tk + 0.75 * LZ.U2_D, 0.22 * A)
        for k in range(8): tone(330, t + LZ.U2_B0 + LZ.U2_BD * k + 0.15, 0.6, 0.14 * A, decay=0.2)                       # retraced: what was set aside goes back
        tone(660, t + LZ.U2_B0 + 8 * LZ.U2_BD + 0.1, 2.5, 0.16 * A, decay=1.0)
    if kind == 'uni3':
        for f in (660, 880): tone(f, t + 5.5, 3, 0.16 * A, decay=1.4)                                                    # the square closes
        for k in range(4): tone((330, 392, 440, 494)[k], t + LZ.U3_LAD + 0.2 * k, 1.5, 0.14 * A, decay=0.6)
        tone(880, t + LZ.U3_D + 0.3, 2.5, 0.14 * A, decay=1.0)
        for ts in LZ.U3_ANY: tick(t + ts + 0.4, 0.3 * A)                                                                 # the table is changed
    if kind == 'ca1':
        tone(330, t + LZ.CA1['ring'] + 1.0, 2.5, 0.2 * A, decay=1.0); tone(220, t + LZ.CA1['before'] + 0.3, 2.5, 0.2 * A, decay=1.0)
        for k, f in enumerate((220, 330, 392)): tone(f, t + LZ.CA1['sel'] + 0.8 + 1.4 * k, 1.8, 0.22 * A, decay=0.7)      # its own state before; one neighbour; the other
        tone(660, t + LZ.CA1['sel'] + 4.8, 2.5, 0.22 * A, decay=1.0)
        for r, ts in ((2, LZ.CA1['all'] + 1.5), (3, LZ.CA1['g2'] + 1.0)): row_note(LZ.np.array(LZ.HIST), r, t + ts, 0.26 * A, 2.0, 0.8)
    if kind in ('ca2', 'ca4'):                                       # the travelling reading: its readings and writings sound; a completed generation sounds its row
        tr, ct, ends, first = (LZ.CA2_TR, LZ.CA2_CT, LZ.CA2_END, 4) if kind == 'ca2' else (LZ.CA4_TR, LZ.CA4_CT, LZ.CA4_END, 7)
        for k, (st, h, T) in enumerate(tr[:-1]):
            if st[0] != 'at': continue
            slow = ct[k + 1] - ct[k] > 0.2
            if st[3] < 3: tone((220, 330, 392)[st[3]], t + ct[k] + (0.1 if slow else 0.0), 1.2 if slow else 0.3, (0.2 if slow else 0.07) * A, pan=-0.3, decay=0.4 if slow else 0.1, release=0.15)
            else: tone(660, t + ct[k] + (0.25 if slow else 0.0), 1.5 if slow else 0.4, (0.22 if slow else 0.12) * A, pan=-0.3, decay=0.5 if slow else 0.15, release=0.15)
        for g, e in enumerate(ends): row_note(LZ.np.array(LZ.HIST), first + g, t + e + 0.1, 0.24 * A, 2.0, 0.8)
    if kind == 'ca3': row_note(LZ.np.array(LZ.HIST), 6, t + LZ.CA3['gen'] + 1.5, 0.28 * A, 2.5, 1.0)                      # five results together: one sound
    if kind == 'ca5':                                                # taken back: the rows sound again, last to first
        for j, (ts, d) in enumerate(zip(LZ.CA5_T, LZ.CA5_D)): row_note(LZ.np.array(LZ.HIST), 5 - j, t + ts + 0.62 * d, 0.24 * A, 2.0, 0.8)
        for f in (660, 880): tone(f, t + LZ.CA5_END + 0.3, 3, 0.16 * A, decay=1.4)
    if kind == 'r1':
        for k in range(8): tone(SCALE[k + 2], t + LZ.R1['fly'] + 0.32 * k + 1.0, 0.8, 0.12 * A, decay=0.3)
        for k, (nb, o) in enumerate(LZ.RULE): tone(440 if o else 220, t + LZ.R1['outs'] + LZ.R1_CASE * (k + 0.4), 1.2, 0.2 * A, decay=0.45)
        tone(220, t + LZ.R1['name'] + 0.5, 3.0, 0.2 * A, decay=1.2)                                                       # the state before, added in
    if kind == 'r2':                                                 # the rule at work: each result sounds, on or off, where it falls
        for T_, D_, J_, r in ((LZ.G1_T0, LZ.G1_D, LZ.G1_J, 1), (LZ.G2_T0, LZ.G2_D, LZ.G2_J, 2)):
            for k, j in enumerate(J_): tone(440 if LZ.FIELD[r, LZ.R_C + j] else 220, t + T_ + D_ * k + 0.4 * D_, 1.0, (0.2 if D_ > 1 else 0.14) * A, pan=0.2 * j, decay=0.35)
        for r, ts in LZ.G3_T.items(): row_note(LZ.FIELD, r, t + ts + 0.4, 0.24 * A, 1.6, 0.6)
    if kind == 'r3':
        for g, e in enumerate(LZ.R3_END):
            row_note(LZ.FIELD, 8 + g, t + e + 0.05, 0.22 * A, 1.6, 0.6); tone(660, t + e + 0.3, 1.5, 0.1 * A, decay=0.6)
        for k, (st, h, T) in enumerate(LZ.R3_TR[:-1]):               # the reading's writings, faint and fast
            if st[0] == 'at' and st[3] == 4: tone(660, t + float(LZ.R3_CT[k]), 0.25, 0.05 * A, pan=-0.5, decay=0.08, release=0.1)
    if kind == 'r4':
        for r, ts in crossings(lambda x: LZ._r4_cam(x)[0], dur, 11, 120).items(): row_note(LZ.FIELD, r, t + ts, 0.15 * A, 0.5, 0.16)
    if kind == 'r5':
        for r, ts in crossings(lambda x: 120.0 + 120.0 * LZ.ss(0.0, 15.5, x) ** 0.9 if x > 0 else 120.0, dur, 121, 240).items(): row_note(LZ.FIELD, r, t + ts, 0.11 * A, 0.5, 0.16)
        for ts, j in LZ.R5_WIN: tone(440 if LZ.FIELD[70, LZ.R_C + j] else 220, t + ts + 0.25, 1.0, 0.16 * A, decay=0.35)
        tone(825, t + 15.5, dur - 15.5 + 2.0, 0.12 * A, attack=1.5, release=2.0)                                           # the whole figure, held
    if kind == 'r6':
        tone(220, t + 1.6, dur - 1.6 + 1.0, 0.13 * A, attack=1.2, release=1.5)                                             # the two rows, held
        for k, ts in enumerate(LZ.R6_CT): tone(440 if LZ.FIELD[LZ.R_N - 2, LZ.R_C + LZ.R6_J + k] else 220, t + ts + 0.3, 1.0, 0.18 * A, decay=0.35)      # the row before, found cell by cell
        for k, (a_, b_) in enumerate(LZ.R6_STEP): row_note(LZ.FIELD, LZ.R_N - 2 - k, t + b_ - 0.2, 0.24 * A, 1.6, 0.6)   # then row by row
    if kind == 'ret':
        n_ = LZ.R_N - LZ.N6
        for r, ts in crossings(lambda x: n_ * LZ.ss(*LZ.RET_RUN, x), dur, 1, n_).items(): row_note(LZ.FIELD, n_ - r, t + ts, (0.1 + 0.1 * r / n_) * A, 0.5, 0.16)
        tone(220, t + LZ.RET_RUN[1] + 0.2, dur - LZ.RET_RUN[1] + 2.5, 0.2 * A, attack=0.3, release=3.0)                    # the one cell

# ---- second NOUS: the same track on the second NOUS's clock (tl.N2_SEGS, as nous_panels.frame_n2 reads it). In a hold the
# plate's sound is held with the plate: the drone goes on, what was struck rings out, and the whole steps back as the picture dims.
T2 = tl.T_N2
HOLD = 0.7                                                   # level of the plates' track under a hold
t2 = np.arange(int(tl.N2_LEN * SR)) / SR
tg = np.arange(0, tl.N2_LEN, 0.01)                           # the picture's own map: a run gathers speed after a hold and loses it into one (tl.n2_run)
og = np.maximum.accumulate(np.array([tl.n2_run(s, x) if s[1] == 'run' else s[4] for x in tg for s in [tl.n2_seg(x)]]))
x2 = PS.render(np.interp(t2, tg, og), SR, fade_out=False)
g2 = ease(t2, 0.0, 1.5)                                      # in from the bridge's drone
for (i, kind, t0, dur, o0, o1, dname, zoom) in tl.N2_SEGS:
    if kind == 'hold': g2 = g2 * (1 - (1 - HOLD) * ease(t2, t0 - 0.75, t0 + 0.75) * (1 - ease(t2, t0 + dur - 0.75, t0 + dur + 0.75)))
put(x2 * g2[:, None].astype(np.float32), T2)
for (i, kind, t0, dur, o0, o1, dname, zoom) in tl.N2_SEGS:
    if kind == 'hold':
        if dname != 'END': tone(440, T2 + t0 + 0.5 * dur, 4, 0.4 * A, decay=2.0)          # the one line of notation arrives half-way through a hold
        if dname == 'D6': exchange(T2 + t0 + 0.081 * dur, 0.393 * dur, 'pendulums')
for k, (ta, tb_) in NP.APPEAR.items():
    tone(55 * (2 * k + 3), T2 + ta, NP.FOLD0 + 2.5 - ta, 0.09 * A, attack=1.0, release=2.5)
tone(825, T2 + NP.FOLD0, tl.N2_LEN - NP.FOLD0 + 0.5, 0.26 * A, attack=1.0, release=0.5)
mix = mix[:int(tl.TOTAL * SR)]
mix[-int(3.0 * SR):] *= (np.linspace(1, 0, int(3.0 * SR), dtype=np.float32) ** 2)[:, None]       # the film closes to silence
peak = float(np.abs(mix).max())
mix *= 0.6 / peak
import wave
w = wave.open('sketch.wav.part', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
os.replace('sketch.wav.part', 'sketch.wav')                  # whole or not at all: a film may be joined to it while this runs
print('base rms %.4f  peak before norm %.3f  seconds %.1f' % (rms, peak, len(mix) / SR))
