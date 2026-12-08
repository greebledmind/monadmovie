"""Gold is what is kept: it must not dim or move while a carrier changes.

    python tools/test_gold.py

For each passage, the kept layer is drawn alone and compared with the whole frame: wherever the kept layer is opaque,
the frame must show exactly that colour, at every stage of the change.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import numpy as np, skia
import core, tl, logos_c as LC, logos_t as LT, logos_x as LX, build

def alone(draw):
    s = skia.Surface(core.W, core.FH); s.getCanvas().clear(skia.ColorTRANSPARENT); draw(s.getCanvas())
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

def beat(n, kind): return next(e for e in tl.LOGOS if e[3]['n'] == n and e[2] == kind)

def check(name, n, kind, us, kept_of):
    t0, dur = beat(n, kind)[:2]; worst = 0; count = 0
    for u in us:
        T = tl.T_LOGOS + t0 + u * dur; full = np.array(build.frame(T)).astype(int)
        k = alone(lambda c: kept_of(c, u, T - tl.T_LOGOS - LC.QSTART[n])).astype(int)
        m = k[:core.H, :, 3] >= 254; count += int(m.sum())
        if m.any(): worst = max(worst, int(np.abs(full[:core.H][m][:, :3] - k[:core.H][m][:, :3]).max()))
    assert count > 200 and worst <= 2, (name, count, worst)
    print('ok  %-34s %5d kept pixels checked, largest difference %d' % (name, count, worst))

def steady(name, n, kind, us, kept_of):
    """For a kept layer that is not fully opaque (bars at nine tenths): wherever it is drawn, the frame must not change
    from one stage of the carrier's change to the next."""
    t0, dur = beat(n, kind)[:2]; frames = [np.array(build.frame(tl.T_LOGOS + t0 + u * dur)).astype(int)[:core.H, :, :3] for u in us]
    m = alone(lambda c: kept_of(c, us[0], 0.0))[:core.H, :, 3] >= 128
    worst = max(int(np.abs(f[m] - frames[0][m]).max()) for f in frames[1:])
    assert m.sum() > 200 and worst <= 2, (name, int(m.sum()), worst)
    print('ok  %-34s %5d kept pixels steady, largest difference %d' % (name, int(m.sum()), worst))

def pro_kept(c, u, tq): LC.acts_kept(c, 1.0)

check('prologue p2: dial, water, lattice', 0, 'p2', (0.2, 0.31, 0.5, 0.64, 0.8), pro_kept)
check('prologue p3: the lattice falls back', 0, 'p3', (0.1, 0.3, 0.6, 0.9), pro_kept)
check('recap: dial, water, lattice', 13, 'recap', (0.2, 0.31, 0.5, 0.64, 0.8), lambda c, u, tq: LC.acts_kept(c, 1.0, 1.0, (1.0, 1.0, 1.0), 170, 150, 86, 86 * LC.NP.ETA, 268))
check('passage t2: the water recedes', 17, 't2', (0.05, 0.2, 0.35, 0.5, 0.8), lambda c, u, tq: LT.kept(c, tq))
# the architecture strand (logos_x): in each expression beat the carrier leaves and the machine arrives; what is kept stays
D = LX.DUR
check('xreg: marks to a register', 2, 'xreg', (0.31, 0.37, 0.43, 0.49, 0.55), lambda c, u, tq: LX._reg_kept(c, tq - LX.START[(2, 'xreg')]))
check('xa0: dial to registers', 5, 'xa0', (0.15, 0.2, 0.24, 0.28, 0.33), lambda c, u, tq: LX._a0_kept(c, u * D[(5, 'xa0')]))
check('xcrt: dials to registers', 5, 'xcrt', (0.1, 0.15, 0.2, 0.25, 0.29), lambda c, u, tq: LX._crt_kept(c, u * D[(5, 'xcrt')]))
check('xex: pendulums to cells', 8, 'xex', (0.12, 0.15, 0.17, 0.19, 0.21, 0.24, 0.26, 0.3),lambda c, u, tq: LX._ex_kept(c, u * D[(8, 'xex')]))
steady('xmodes: vessels to cells', 8, 'xmodes', (0.09, 0.14, 0.19, 0.24, 0.27), lambda c, u, tq: LX._modes_kept(c))
check('xgate: junction to network', 9, 'xgate', (0.1, 0.13, 0.16, 0.19, 0.24, 0.3, 0.36), lambda c, u, tq: LX._g_kept(c, u * D[(9, 'xgate')]))
check('passage ti: the instruments', 17, 'ti', (0.2, 0.5, 0.8), lambda c, u, tq: LT.kept(c, tq))
# architecture as expression (logos_y): the same rule, for the beats in which a carrier leaves or returns
import logos_y as LY
DY = LY.DUR
check('xves: water to an interior', 6, 'xves', (0.12, 0.18, 0.24, 0.3, 0.36), lambda c, u, tq: LY._ves_kept(c, u * DY[(6, 'xves')], tq))
check('xves: the water returns', 6, 'xves', (0.72, 0.78, 0.84, 0.9), lambda c, u, tq: LY._ves_kept(c, u * DY[(6, 'xves')], tq))
check('xmem: wires to cells', 10, 'xmem', (0.12, 0.17, 0.22, 0.27, 0.32), lambda c, u, tq: LY._mem_kept(c))
check('xsim: two machines, one map', 8, 'xsim', (0.2, 0.4, 0.6, 0.8), lambda c, u, tq: LY._sim_kept(c))
steady('xfde: three roads, one kept road', 11, 'xfde', (0.2, 0.35, 0.5, 0.65, 0.8), lambda c, u, tq: LY._fd_kept(c))
