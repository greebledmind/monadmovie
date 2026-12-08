"""The plates' soundtrack (plates/audio2.py), played on any timeline.

audio2.py renders the track on the plates' own clock: engine time, 0 to 150 s. The animatic runs the plates on other
clocks, slower in the first NOUS and with holds in the second. A recording stretched to fit makes the drone flutter and
leaves a seam at every cut, so this module renders the track afresh. `o` gives the engine time of every output sample,
by the same map the picture uses.

  What sounds because of a state (a pan, a pitch, a loudness) reads the state at o: while the plate is held, it is held.
  What is struck (a glass tone, a pluck, a tick) is struck when o reaches its moment, and then rings in real time.
  The drone runs on the output clock and never stops.

With o = t this is audio2.py's track; tools/test_sound.py checks it against base.wav. Keep the two files in step.
"""
import math, os, sys
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt, resample_poly
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths

TS = [0, 12, 30, 50, 70, 90, 105, 120, 135, 150]            # plate boundaries (engine time), as tl.OLD
REF_SR = 48000                                              # audio2.py's rate: its noise and reverberation levels are set there
_tab = None

def _states():
    """The plates' state functions on a grid of engine time (plates/nous2.py), read once."""
    global _tab
    if _tab is None:
        sys.path.insert(0, os.path.join(paths.ROOT, 'plates')); import nous2 as M
        g = np.arange(0, 150.005, 0.01); g2 = np.arange(0, 150.005, 0.005); pd = np.array([M.st_pend(x)[1:] for x in g2])
        _tab = dict(g=g, g2=g2, th=np.array([M.st_dyad(x)[1] for x in g]), tau=np.array([M.ss(95.6, 98.4, x) for x in g]),
                    p=pd[:, 0], m=pd[:, 1], thw=np.array([M.st_water(x) for x in g]), step0=M.T_STEP0, step=M.STEP)
    return _tab

_rev = {}

def _reverb(sr):
    """audio2.py's reverberation: the same two noise bursts, drawn as audio2.py draws them, then brought to this rate.
    The burst is random, so its response differs from pitch to pitch; another draw would change the level of every tone."""
    if sr not in _rev:
        rng = np.random.default_rng(5); rng.random(14); rng.normal(0, 1, int(REF_SR * 150.0))       # the draws audio2.py makes first: drone phases, air,
        for _ in range(8): rng.normal(0, 1, int(0.25 * REF_SR))                                      # and eight ticks
        m = int(3.2 * REF_SR); ir = rng.normal(0, 1, (2, m)) * np.exp(-np.arange(m) / REF_SR / 0.9)
        ir = sosfilt(butter(2, [200, 6000], 'bp', fs=REF_SR, output='sos'), ir, axis=1)
        _rev[sr] = ir if sr == REF_SR else resample_poly(ir, sr, REF_SR, axis=1) * (REF_SR / sr)
    return _rev[sr]

def _raw(o, sr, fade_out=True):
    S = _states(); o = np.asarray(o, np.float64); n = len(o); t = np.arange(n) / sr
    rng = np.random.default_rng(5)
    def env(a, b, fi=3, fo=3): return np.clip((o - a) / fi, 0, 1) * np.clip((b - o) / fo, 0, 1)
    rate0 = max(1e-3, (o[min(n - 1, sr // 4)] - o[0]) * 4)   # engine seconds per second at the start
    def at(oe):
        """The output sample at which engine time oe is reached; before the start, where it would have been."""
        return int(round((oe - o[0]) / rate0 * sr)) if oe < o[0] else int(np.searchsorted(o, oe, 'left'))
    def place(dst, x, i0):
        a, b = max(0, i0), min(n, i0 + len(x))
        if b > a: dst[a:b] += x[a - i0:b - i0]
    L = np.zeros(n); R = np.zeros(n); wet = np.zeros((2, n))
    # drone (return motif: it is all that remains at the end)
    for f, amp, lf in ((55, .5, .05), (82.5, .22, .07), (110, .34, .043), (165, .16, .09), (220, .12, .061), (275, .05, .11), (330, .05, .083)):
        for ch, det in ((L, -0.07), (R, 0.07)):
            ph = rng.random() * 6.28
            ch += amp * (0.72 + 0.28 * np.sin(2 * np.pi * lf * t + ph)) * np.sin(2 * np.pi * (f + det) * t + ph)
    sw = env(105, 121, 4, 4); L += 0.22 * sw * np.sin(2 * np.pi * 73.4 * t); R += 0.22 * sw * np.sin(2 * np.pi * 73.5 * t + 1)
    air = sosfilt(butter(2, [300, 1400], 'bp', fs=sr, output='sos'), rng.normal(0, 1, n)) * math.sqrt(sr / REF_SR)
    L += 0.018 * air; R += 0.018 * np.roll(air, int(0.05 * sr))
    # a held breath where the fingertip stops short
    dip = 1 - 0.6 * env(131.0, 134.0, 1.2, 1.5)
    L *= dip; R *= dip
    def glass(t0, f, amp, att=1.6, dec=7.0, pan=0.5):
        tt = np.arange(int((att + dec * 3) * sr)) / sr
        e = np.clip(tt / att, 0, 1) ** 2 * np.exp(-np.clip(tt - att, 0, None) / dec)
        s = amp * e * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2.005 * tt) + 0.08 * np.sin(2 * np.pi * f * 2.76 * tt))
        i0 = at(t0); place(wet[0], s * (1 - pan), i0); place(wet[1], s * pan, i0)
    def pluck(t0, f, amp, pan=0.5, dec=0.5): glass(t0, f, amp, att=0.012, dec=dec, pan=pan)
    def tick(t0, amp):
        tt = np.arange(int(0.25 * sr)) / sr
        s = amp * (np.sin(2 * np.pi * 1750 * tt) * np.exp(-tt / 0.012) + 0.6 * np.sin(2 * np.pi * 520 * tt) * np.exp(-tt / 0.03)
                   + 0.5 * math.sqrt(sr / REF_SR) * rng.normal(0, 1, len(tt)) * np.exp(-tt / 0.003))
        i0 = at(t0)
        for c in (0, 1): place(wet[c], s * 0.5, i0)
        place(L, s, i0); place(R, s, i0)
    H = 55.0
    chords = [[16], [12, 16], [12, 16, 20], [16, 20, 24], [12, 18, 24], [16, 20, 27], [10, 15, 20], [12, 16, 18, 24], [8, 12, 16]]
    for k, ch in enumerate(chords):
        for j, h in enumerate(ch): glass(TS[k] + 0.3 + j * 1.4, H * h, 0.085, pan=0.3 + 0.4 * ((j + k) % 2))
    for c_ in TS[1:9]: tick(c_, 0.4)
    # DISTINCTION: two sustained tones whose stereo positions follow the two states; they trade sides at each exchange
    e2 = env(14.5, 30.5, 2, 1.5) * 0.07; pan0 = (1 - np.cos(np.interp(o, S['g'], S['th']))) / 2
    for f, p in ((660.0, pan0), (880.0, 1 - pan0)):
        s = np.sin(2 * np.pi * f * t) * e2
        wet[0] += s * (1 - p); wet[1] += s * p
    # DIMENSIONAL EXPANSION: each duplication adds the octave above
    for t0, f in ((31.0, 440), (35.5, 880), (40.0, 1760)): glass(t0, f, 0.09, att=2.6, dec=4)
    # SYMMETRY: each new solid sounds as the old one still rings
    for t0, fs in ((52.4, (660, 990)), (56.4, (660, 880, 1320)), (61.4, (550, 825, 1100)), (65.8, (495, 660, 990))):
        for j, f in enumerate(fs): glass(t0 + j * 0.25, f, 0.06, att=1.0, dec=3.5, pan=0.35 + 0.3 * (j % 2))
    # PERIODICITY: the shared counter plucks one of three tones and one of four; the pair repeats only after twelve
    f3 = (440.0, 550.0, 660.0); f4 = (880.0, 990.0, 1100.0, 1320.0)
    for k in range(1, 13):
        t0 = S['step0'] + S['step'] * k + 0.7
        if t0 < 89.9:
            pluck(t0, f3[(-k) % 3], 0.07, 0.3); pluck(t0 + 0.02, f4[k % 4], 0.05, 0.7)
    # CHANGE OF BASIS: a dense cluster of twelve partials thins to pure tones as the operator becomes diagonal
    tau = np.interp(o, S['g'], S['tau']); ce = env(91.5, 99.5, 2.5, 1.5)
    for k in range(12):
        f = 330 * 2 ** (k / 12.0); ft = 330 * (1 + k / 4.0) if k < 8 else 330 * (k - 5)
        wet[k % 2] += np.sin(2 * np.pi * np.cumsum(f + (ft - f) * tau) / sr) * ce * 0.018 * (1 - 0.75 * tau * (k % 4 != 0))
    # PHYSICAL DYNAMICS: two tones a fifth apart (3:2), each as loud as its pendulum's swing
    p_ = np.interp(o, S['g2'], S['p']); m_ = np.interp(o, S['g2'], S['m']); pe = env(98.5, 104.9, 1.0, 0.8)
    sm = np.ones(int(0.1 * sr)) / int(0.1 * sr)
    xl = np.convolve(np.abs(p_ + m_) / 0.8, sm, 'same'); xr = np.convolve(np.abs(p_ - m_) / 0.8, sm, 'same')
    L += 0.16 * pe * xl * np.sin(2 * np.pi * 220 * t); R += 0.16 * pe * xr * np.sin(2 * np.pi * 330 * t)
    # MATTER: the resultant falls in pitch as the angle opens (2cos(theta/2))
    fw = 220 * 2 * np.cos(np.interp(o, S['g'], S['thw']) / 2)
    s = np.sin(2 * np.pi * np.cumsum(fw) / sr) * env(113.4, 119.8, 1.2, 1.5) * 0.05
    wet[0] += s; wet[1] += s
    # RETURN: the chord contracts to one note, then the drone alone
    for j, (t0, f) in enumerate(((145.6, 1320), (146.1, 990), (146.6, 880), (147.1, 660))): pluck(t0, f, 0.05, 0.3 + 0.13 * j, dec=1.2)
    glass(147.6, 880, 0.07, att=0.6, dec=1.6)
    ir = _reverb(sr); out = np.vstack([L, R])
    for c in (0, 1):
        out[c] += wet[c] * 0.6 + fftconvolve(wet[c], ir[c], mode='full')[:n] * 0.035
    out *= np.clip(o / 4, 0, 1) ** 1.5
    if fade_out: out *= np.clip((150.0 - o) / 3.5, 0, 1) ** 1.5
    return out.T

_gain = {}

def render(o, sr, fade_out=True):
    """The track for engine times o (one per output sample, never decreasing), as float32 stereo at audio2.py's level.
    fade_out=False leaves the drone sounding where the plates' own clock would have closed it."""
    if sr not in _gain:                                     # audio2.py sets its level by the peak of the track on its own clock
        _gain[sr] = 0.7 / float(np.abs(_raw(np.arange(int(150 * sr)) / sr, sr)).max())
    return (_raw(o, sr, fade_out) * _gain[sr]).astype(np.float32)
