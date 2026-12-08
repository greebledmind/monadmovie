"""The sound sketch must be one continuous sound: nothing stretched, nothing missing, no seam and no click.

    cd animatic && python sound.py && python ../tools/test_sound.py

Reads animatic/sketch.wav (and animatic/base.wav, if present, for the last check). Each check names a fault that was
heard in the films up to v6 and measures it:

  steady   the plates' drone holds its level (a stretched recording makes it flutter)
  present  the plates' track sounds in every run of the second NOUS (one run used to be silent)
  joins    no dip and no step in level where the second NOUS passes from a run to a hold or to another run
  ends     a tone that dies away is not cut off while it still sounds (a click)
  closes   the film ends in silence
  port     plate_sound.render on the plates' own clock is the plates' track (plates/audio2.py, kept as base.wav)
"""
import os, sys, wave
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import numpy as np
from scipy.signal import butter, sosfiltfilt, hilbert
import tl

AN = os.path.join(paths.ROOT, 'animatic')

def read(p):
    w = wave.open(p); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(np.float64) / 32768
    return sr, x

SR, X = read(os.path.join(AN, 'sketch.wav'))
T2 = tl.T_N2
FAILED = []

def db(a, b, x=None):
    s = (X if x is None else x)[int(a * SR):int(b * SR)]; return 20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)

def band(x, lo, hi): return sosfiltfilt(butter(4, [lo, hi], 'bp', fs=SR, output='sos'), x)

def flutter(a, b):
    """Fast (above 4 Hz) wobble in the level of the drone's 110 Hz partial between a and b, as a fraction of that level."""
    e = np.abs(hilbert(band(X[int(a * SR):int(b * SR), 0], 100, 120)))[SR // 2:-SR // 2]
    return float(sosfiltfilt(butter(2, 4, 'hp', fs=SR, output='sos'), e).std() / e.mean())

def report(name, worst, where, limit, what):
    ok = worst <= limit; FAILED.extend([] if ok else [name])
    print('%-4s %-8s %s: worst %.3g at %s (limit %.3g)' % ('ok' if ok else 'FAIL', name, what, worst, where, limit))

def steady():
    spans = [('first NOUS, plate %d' % (i + 1), tl.N1_START[i] + 1.5, tl.N1_START[i + 1] - 1.5) for i in range(9)]
    spans += [('second NOUS run at %.1f s' % (T2 + s[2]), T2 + s[2] + 1.0, T2 + s[2] + s[3] - 1.0) for s in tl.N2_SEGS if s[1] == 'run' and s[3] >= 5]
    w = [(flutter(a, b), n) for n, a, b in spans if b <= T2 + tl.N2_LEN - 4]
    report('steady', *max(w), 0.03, 'flutter of the drone, as a fraction of its level')

def present():
    runs = [s for s in tl.N2_SEGS if s[1] == 'run']
    lv = [db(T2 + s[2] + 0.2, T2 + s[2] + s[3] - 0.2, band(X[:, 0], 45, 350)) for s in runs]
    k = int(np.argmin(lv)); report('present', float(np.median(lv) - lv[k]), '%.1f s' % (T2 + runs[k][2]), 9.0, 'dB by which a run falls below the usual run (45 to 350 Hz)')

def joins():
    """Measured on the bed (45 to 350 Hz): a tick struck at a plate boundary is meant to stand out."""
    i0 = int((T2 - 2) * SR); bed = band(X[i0:, 0], 45, 350); lv = lambda u, v: db(u - i0 / SR, v - i0 / SR, bed); dips, steps = [], []
    for s in tl.N2_SEGS[1:]:
        t = T2 + s[2]
        dips.append((min(lv(t - 0.24, t - 0.16), lv(t + 0.16, t + 0.24)) - lv(t - 0.04, t + 0.04), '%.1f s' % t))
        steps.append((abs(lv(t + 0.05, t + 0.35) - lv(t - 0.35, t - 0.05)), '%.1f s' % t))
    report('joins', *max(dips), 3.0, 'dB dip in the 80 ms around a join'); report('joins', *max(steps), 3.0, 'dB step across a join (0.3 s either side)')

def ends():
    """Where a dying tone stops, nothing above 3 kHz may stand out from the half second before it."""
    y = sosfiltfilt(butter(4, 3000, 'hp', fs=SR, output='sos'), X[:, 0]); cuts = []
    for (i, kind, t0, dur, o0, o1, d, z) in tl.N2_SEGS:
        if kind == 'hold' and d != 'END': cuts.append((T2 + t0 + 0.5 * dur + 4, 'notation tone of %s' % d))
    for (t0, dur, kind, q, bi, words) in tl.LOGOS:
        if kind in ('title', 'found', 'open'): cuts.append((tl.T_LOGOS + t0 + 4, '%s tone of scene %d' % (kind, q['n'])))
    w = []
    for t, name in cuts:
        i = int(round(t * SR)); near = np.abs(y[i - 60:i + 60]).max(); before = np.sort(np.abs(y[i - SR // 2:i - 200]))[-20]
        w.append((near / (before + 1e-7), '%s (%.2f s)' % (name, t)))
    report('ends', *max(w), 2.0, 'click where a tone stops, against the loudest of the half second before')

def closes():
    report('closes', db(len(X) / SR - 0.03, len(X) / SR), 'the end', -50.0, 'dB in the last 30 ms')

def port():
    p = os.path.join(AN, 'base.wav')
    if not os.path.exists(p): print('skip port     animatic/base.wav is not here'); return
    import plate_sound as PS
    sr, b = read(p); a = PS.render(np.arange(int(150 * sr)) / sr, sr).astype(np.float64); worst = (1.0, ''); lev = (0.0, '')
    for t0 in (20, 40, 60, 75, 100, 110, 125, 140):
        u = a[int(t0 * sr):int((t0 + 2) * sr), 1]; v = b[int(t0 * sr) - 40:int((t0 + 2) * sr) + 40, 1]
        c = np.correlate(v, u, 'valid'); e = np.sqrt((u ** 2).sum() * np.convolve(v ** 2, np.ones(len(u)), 'valid'))
        worst = min(worst, (float((c / e).max()), '%d s' % t0))
        lev = max(lev, (abs(20 * np.log10(np.sqrt((u ** 2).mean() / (v ** 2).mean()))), '%d s' % t0))
    report('port', 1 - worst[0], worst[1], 0.1, 'one minus correlation with base.wav'); report('port', *lev, 1.5, 'dB away from the level of base.wav')

if __name__ == '__main__':
    print('sketch.wav: %.1f s at %d Hz' % (len(X) / SR, SR))
    for f in (steady, present, joins, ends, closes, port):
        try: f()
        except Exception as e: FAILED.append(f.__name__); print('FAIL %-8s %s: %s' % (f.__name__, type(e).__name__, e))
    assert not FAILED, 'failed: ' + ', '.join(sorted(set(FAILED)))
    print('all sound checks pass')
