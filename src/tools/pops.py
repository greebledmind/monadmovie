"""Single-frame pops in a stretch of LOGOS, by the measure of the motion audit (docs/production_report.md): the number of pixels
that change by more than 48 levels from one frame to the next. A count that stands alone above its neighbours is a pop.

    NOUS_AUDIENCE=1 python tools/pops.py N:KIND N:KIND [N:KIND N:KIND ...]

Each pair names the first and last beat of a stretch (scene number and beat kind, as in tools/sheet_build.py); the stretch
is measured from one second before the first beat to one second after the last.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import numpy as np
import build, core, tl

LIMIT = 500


def beat(spec):
    n, kind = spec.split(':'); return next(e for e in tl.LOGOS if e[3]['n'] == int(n) and e[2] == kind)


def name(t):
    e = next((e for e in tl.LOGOS if e[0] <= t < e[0] + e[1]), tl.LOGOS[-1]); return '%d:%s +%.2f s' % (e[3]['n'], e[2], t - e[0])


total = 0
for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
    t0, t1 = max(0.0, beat(a)[0] - 1.0), min(tl.LOGOS_LEN, beat(b)[0] + beat(b)[1] + 1.0)
    f0, f1 = int(round(t0 * core.FPS)), int(round(t1 * core.FPS)); prev = None; counts = []
    for f in range(f0, f1):
        fr = np.array(build.frame(tl.T_LOGOS + f / core.FPS))[:core.H, :, :3].astype(np.int16)
        if prev is not None: counts.append(int((np.abs(fr - prev).max(axis=2) > 48).sum()))
        prev = fr
    counts = np.array(counts); pops = []
    for i, n_ in enumerate(counts):
        near = np.concatenate([counts[max(0, i - 3):i], counts[i + 1:i + 4]])
        if n_ > LIMIT and n_ > 3 * max(1.0, float(np.median(near))): pops.append((i, n_))
    print('%s to %s: %d frames, largest change %d pixels, %d pops' % (a, b, f1 - f0, int(counts.max()), len(pops)))
    for i, n_ in pops: print('   pop of %5d pixels entering %s' % (n_, name((f0 + i + 1) / core.FPS)))
    total += len(pops)
print('pops in all:', total)
sys.exit(1 if total else 0)
