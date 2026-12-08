import skia, numpy as np, math, sys, subprocess, os
from scipy import ndimage

W, H = 1920, 1080
CX, CY = W / 2, H / 2
FPS = 24
DUR = 150.0
GOLD = (216, 176, 96)
CYAN = (92, 220, 236)
SILVER = (206, 214, 228)
CHALK = (170, 232, 238)
WHITE = (255, 248, 232)
PHI = (1 + 5 ** 0.5) / 2
rng = np.random.default_rng(7)


def ss(a, b, t):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def win(t, a, b, fi=1.0, fo=1.0):
    return ss(a, a + fi, t) * (1 - ss(b - fo, b, t))


def lerp(a, b, f):
    return a + (b - a) * f


# ---------------------------------------------------------------- paint helpers
def P(col, a, w=1.2, fill=False, plus=True):
    p = skia.Paint(AntiAlias=True)
    a = min(1.0, max(0.0, a))
    p.setColor(skia.Color(int(col[0]), int(col[1]), int(col[2]), int(255 * a)))
    if fill:
        p.setStyle(skia.Paint.kFill_Style)
    else:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if plus:
        p.setBlendMode(skia.BlendMode.kPlus)
    return p


def mkpath(pts, close=False):
    path = skia.Path()
    path.addPoly([skia.Point(float(x), float(y)) for x, y in pts], close)
    return path


def line(c, pts, col, a, w=1.2, close=False):
    if a <= 0.004 or len(pts) < 2:
        return
    c.drawPath(mkpath(pts, close), P(col, a, w))


def seg(c, p, q, col, a, w=1.2):
    if a <= 0.004:
        return
    c.drawLine(float(p[0]), float(p[1]), float(q[0]), float(q[1]), P(col, a, w))


def circ(c, x, y, r, col, a, w=1.2, fill=False):
    if a <= 0.004 or r <= 0:
        return
    c.drawCircle(float(x), float(y), float(r), P(col, a, w, fill))


def tolist(pts):
    return [skia.Point(float(x), float(y)) for x, y in pts]


def dots(c, plist, col, a, size=1.6):
    if a <= 0.004 or not plist:
        return
    c.drawPoints(skia.Canvas.kPoints_PointMode, plist, P(col, a, size))


def partial(pts, f):
    pts = np.asarray(pts, float)
    if f >= 1:
        return pts
    if f <= 0:
        return pts[:1]
    d = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(d)])
    L = cum[-1] * f
    i = int(np.searchsorted(cum, L)) - 1
    i = max(0, min(i, len(pts) - 2))
    r = (L - cum[i]) / max(d[i], 1e-9)
    return np.vstack([pts[:i + 1], pts[i] + (pts[i + 1] - pts[i]) * r])


def arrow(c, p, q, col, a, w=1.3, head=11):
    p = np.asarray(p, float); q = np.asarray(q, float)
    v = q - p
    L = np.hypot(*v)
    if a <= 0.004 or L < 2:
        return
    u = v / L
    n = np.array([-u[1], u[0]])
    seg(c, p, q, col, a, w)
    h = min(head, L * 0.5)
    seg(c, q, q - u * h + n * h * 0.42, col, a, w)
    seg(c, q, q - u * h - n * h * 0.42, col, a, w)


def dashed_circle(c, r, col, a, w=1.0, on=4, off=8):
    if a <= 0.004:
        return
    p = P(col, a, w)
    p.setPathEffect(skia.DashPathEffect.Make([on, off], 0))
    c.drawCircle(0, 0, r, p)


def ticks(c, r, n, ln, col, a, w=1.0, every=0, ln2=0):
    if a <= 0.004:
        return
    path = skia.Path()
    for k in range(n):
        th = 2 * math.pi * k / n
        l = ln2 if (every and k % every == 0) else ln
        path.moveTo(r * math.cos(th), r * math.sin(th))
        path.lineTo((r + l) * math.cos(th), (r + l) * math.sin(th))
    c.drawPath(path, P(col, a, w))


# ---------------------------------------------------------------- type
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
TF_SERIF = skia.Typeface.MakeFromFile(paths.font('CrimsonText-Regular.ttf'))
TF_ITAL = skia.Typeface.MakeFromFile(paths.font('CrimsonText-Italic.ttf'))
TF_MONO = skia.Typeface.MakeFromFile(paths.font('DejaVuSansMono.ttf'))
TF_FB = skia.Typeface.MakeFromFile(paths.font('DejaVuSerif.ttf'))
TF_FB_I = skia.Typeface.MakeFromFile(paths.font('DejaVuSerif-Italic.ttf'))
_fonts = {}


def font(tf, size):
    k = (id(tf), size)
    if k not in _fonts:
        f = skia.Font(tf, size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        _fonts[k] = f
    return _fonts[k]


def twidth(s, f, sp=0.0):
    return sum(f.measureText(ch) for ch in s) + sp * max(0, len(s) - 1)


def text(c, s, x, y, tf, size, col, a, sp=0.0, align='l'):
    if a <= 0.004 or not s:
        return
    f = font(tf, size)
    w = twidth(s, f, sp)
    if align == 'r':
        x -= w
    elif align == 'c':
        x -= w / 2
    p = P(col, a, fill=True)
    if sp == 0:
        c.drawString(s, x, y, f, p)
        return
    for ch in s:
        c.drawString(ch, x, y, f, p)
        x += f.measureText(ch) + sp


def rich(c, parts, x, y, size, col, a, align='r'):
    """parts: list of (string, kind) kind in n(ormal) i(talic) s(uperscript)"""
    if a <= 0.004:
        return
    items = []
    for s, k in parts:
        tf = TF_ITAL if k == 'i' else TF_SERIF
        fb = TF_FB_I if k == 'i' else TF_FB
        sz = size * 0.62 if k in ('s', 'b') else size
        run = ''; cur = None
        for ch in s + '\0':
            use = None if ch == '\0' else (tf if (ch == ' ' or tf.unicharToGlyph(ord(ch)) > 0) else fb)
            if use is not cur and run:
                f = font(cur, sz * (0.9 if cur in (TF_FB, TF_FB_I) else 1.0))
                items.append((run, f, k, f.measureText(run))); run = ''
            cur = use
            if ch != '\0':
                run += ch
    w = sum(i[3] for i in items)
    if align == 'r':
        x -= w
    elif align == 'c':
        x -= w / 2
    p = P(col, a, fill=True)
    for s, f, k, ww in items:
        c.drawString(s, x, y - (size * 0.38 if k == 's' else (-size * 0.16 if k == 'b' else 0)), f, p)
        x += ww


# ---------------------------------------------------------------- 3D
def rotm(ax, ay, az=0.0):
    cx, sx = math.cos(ax), math.sin(ax)
    cy, sy = math.cos(ay), math.sin(ay)
    cz, sz = math.cos(az), math.sin(az)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rx @ Ry @ Rz


def proj(p3, d=1500.0):
    s = d / (d - p3[:, 2])
    return p3[:, :2] * s[:, None], p3[:, 2]


def spin(t):
    g = max(0.0, t - 30.5)
    ay = 0.24 * g * g / (g + 3.0)
    ax = 0.42 * ss(31, 39, t)
    return rotm(ax, ay)


# ---------------------------------------------------------------- static data
def make_stars(n, spread=1.5):
    p = (rng.random((n, 2)) - 0.5) * np.array([W, H]) * spread
    return p


STARS = [tolist(make_stars(520)), tolist(make_stars(300)), tolist(make_stars(140))]
MIDP = make_stars(260, 1.3)
MID = tolist(MIDP)

# hypercube
HV = np.array([[(1 if (i >> k) & 1 else -1) for k in range(4)] for i in range(16)], float)
HE = [(i, j, k) for i in range(16) for k in range(4) for j in [i ^ (1 << k)] if i < j]
S3 = 173.0


def solid(name):
    if name == 'cube':
        v = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
    elif name == 'tetra':
        v = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float)
    elif name == 'octa':
        v = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)
    elif name == 'icosa':
        v = []
        for a in (-1, 1):
            for b in (-PHI, PHI):
                v += [[0, a, b], [a, b, 0], [b, 0, a]]
        v = np.array(v, float)
    else:
        v = [[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for a in (-1 / PHI, 1 / PHI):
            for b in (-PHI, PHI):
                v += [[0, a, b], [a, b, 0], [b, 0, a]]
        v = np.array(v, float)
    v /= np.linalg.norm(v[0])
    D = np.linalg.norm(v[:, None] - v[None], axis=2)
    m = D[D > 1e-6].min()
    e = [(i, j) for i in range(len(v)) for j in range(i + 1, len(v)) if abs(D[i, j] - m) < 1e-4]
    return v * 300.0, e


SOLIDS = [solid(n) for n in ('cube', 'tetra', 'octa', 'icosa', 'dodeca')]
SOLID_VEF = [(8, 12, 6), (4, 6, 4), (6, 12, 8), (12, 30, 20), (20, 30, 12)]
SOLID_T = [50.0, 54.0, 58.0, 62.0, 66.0, 70.4]

# tangle
TB = rng.normal(0, 1, (12, 12))
TPH = rng.random((12, 12)) * 6.28

# spiral
SB = math.log(PHI) / (math.pi / 2)
STH = np.linspace(-1.0, 14.3, 900)
SR = 6.2 * np.exp(SB * STH)
SPIRAL = np.c_[SR * np.cos(STH), SR * np.sin(STH)]
_n = 5200
_th = rng.random(_n) ** 0.7 * 15.3 - 1.0
_r = 6.2 * np.exp(SB * _th)
_j = rng.normal(0, 1, (_n, 2)) * (_r * 0.085 + 2)[:, None]
_arm = (rng.random(_n) < 0.5) * math.pi
SPIRAL_STIP = np.c_[_r * np.cos(_th + _arm), _r * np.sin(_th + _arm)] + _j
SPIRAL_STIP_R = np.hypot(*SPIRAL_STIP.T)
_o = np.argsort(SPIRAL_STIP_R)
SPIRAL_STIP = SPIRAL_STIP[_o]; SPIRAL_STIP_R = SPIRAL_STIP_R[_o]
SPIRAL_STIP_L = tolist(SPIRAL_STIP)
CORE = rng.normal(0, 1, (2600, 2)) * 46
CORE = CORE[np.argsort(np.hypot(*CORE.T))]
CORE_L = tolist(CORE)


# ---- figure (original stipple study of a classical bust reaching toward the point)
def catmull(pts, n=10, close=True):
    pts = np.asarray(pts, float)
    N = len(pts)
    out = []
    rngi = range(N) if close else range(N - 1)
    for i in rngi:
        p0, p1, p2, p3 = pts[(i - 1) % N], pts[i], pts[(i + 1) % N], pts[(i + 2) % N]
        if not close:
            p0 = pts[max(i - 1, 0)]; p3 = pts[min(i + 2, N - 1)]
        for k in range(n):
            u = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    if not close:
        out.append(pts[-1])
    return np.array(out)


FIG_CTRL = [(-96, 10), (-102, -40), (-84, -90), (-38, -119), (18, -117), (58, -94), (76, -62), (73, -40), (86, -18),
            (103, 2), (90, 12), (93, 23), (85, 31), (91, 41), (83, 51), (86, 68), (66, 83), (42, 86), (38, 128),
            (56, 160), (140, 168), (255, 172), (378, 150), (432, 144), (470, 139), (502, 137), (500, 147), (462, 152),
            (444, 160), (440, 176), (412, 182), (380, 177), (256, 212), (160, 226), (120, 250), (122, 300), (112, 338),
            (60, 326), (10, 344), (-50, 328), (-100, 346), (-146, 330), (-156, 250), (-134, 176), (-74, 124), (-78, 62)]
FIG = catmull(FIG_CTRL, 8)
FIG_TIP = np.array([503.0, 141.0])
FIG_INNER = [
    catmull([(52, -40), (62, -45), (72, -40)], 5, False),           # eye lid
    catmull([(54, -37), (62, -34), (70, -37)], 5, False),
    catmull([(46, -54), (62, -60), (78, -56)], 5, False),           # brow
    catmull([(-22, -28), (-34, -10), (-26, 14), (-14, 6), (-16, -14)], 6, False),  # ear
    catmull([(-14, 22), (20, 60), (66, 80)], 6, False),             # jaw
    catmull([(64, -92), (10, -70), (-50, -52), (-100, -28)], 6, False),  # fillet
    catmull([(60, -84), (8, -61), (-52, -43), (-101, -18)], 6, False),
    catmull([(40, 128), (10, 170), (-40, 190), (-110, 186)], 6, False),  # collar / drapery
    catmull([(56, 162), (70, 230), (40, 300), (30, 335)], 6, False),
    catmull([(-20, 196), (-10, 250), (-40, 310), (-50, 330)], 6, False),
    catmull([(-90, 190), (-80, 250), (-104, 310), (-100, 344)], 6, False),
    catmull([(380, 150), (384, 164), (380, 177)], 4, False),        # wrist
    catmull([(444, 160), (462, 158), (476, 152)], 4, False),
]


def build_figure():
    ox, oy = 200, 160
    s = skia.Surface(740, 540)
    c = s.getCanvas(); c.clear(skia.ColorBLACK)
    c.translate(ox, oy)
    p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
    c.drawPath(mkpath(FIG, True), p)
    m = s.toarray()[:, :, 0] > 128
    dist = ndimage.distance_transform_edt(m)
    hgt = np.sqrt(np.clip(dist, 0, 60) / 60.0)
    hgt = ndimage.gaussian_filter(hgt, 3) * 60
    gy, gx = np.gradient(hgt)
    nz = 1.0 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    lam = np.clip((-gx * 0.55 + gy * 0.62) * nz * -1 + 0.52 * nz, 0, None)   # light from upper right
    dens = (0.10 + 0.9 * lam ** 1.5) * m
    # curls in the hair
    yy, xx = np.mgrid[0:540, 0:740]
    X = xx - ox; Y = yy - oy
    hair = (Y < -30 - 0.55 * (X + 20) * 0.6) & (X < 62) & m
    dens = dens * np.where(hair, 0.55 + 0.45 * (np.sin(X * 0.26 + np.sin(Y * 0.2) * 2) * np.sin(Y * 0.24 + X * 0.05) > 0), 1.0)
    dens /= dens.max()
    pts = []
    while len(pts) < 15000:
        x = rng.random(40000) * 740; y = rng.random(40000) * 540
        k = rng.random(40000) < dens[y.astype(int), x.astype(int)]
        pts += list(zip(x[k] - ox, y[k] - oy))
    pts = np.array(pts[:15000])
    return pts


FIG_STIP = build_figure()
FIG_STIP_L = [tolist(FIG_STIP[i::4]) for i in range(4)]
FIG_PATH = mkpath(FIG, True)


def brain_contour(rx, ry, amp=0.035, seed=0, n=260):
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    r = 1 + amp * np.sin(17 * th + seed) + amp * 0.8 * np.sin(29 * th + seed * 2.3) + amp * 0.5 * np.sin(43 * th)
    return np.c_[rx * r * np.cos(th), ry * r * np.sin(th)]


def stip_in(contour, n, bias=2.2, seed=1):
    r = np.random.default_rng(seed)
    k = r.integers(0, len(contour), n)
    f = 1 - r.random(n) ** bias * 0.93
    return contour[k] * f[:, None] + r.normal(0, 2.0, (n, 2))


def build_sections():
    out = []
    # axial
    b = brain_contour(118, 142, 0.04, 0.3)
    lines = [(brain_contour(132, 156, 0.004, 0), True, .5), (b, True, .9),
             (np.array([(0, -140), (0, -40)]), False, .5), (np.array([(0, 46), (0, 140)]), False, .5),
             (catmull([(-8, -34), (-30, -52), (-40, -30), (-22, -6), (-30, 30), (-44, 46), (-22, 44), (-8, 10)], 6), True, .7),
             (catmull([(8, -34), (30, -52), (40, -30), (22, -6), (30, 30), (44, 46), (22, 44), (8, 10)], 6), True, .7)]
    for k in range(7):
        a = 0.5 + k * 0.38
        for sgn in (-1, 1):
            p0 = np.array([sgn * 118 * math.sin(a), -142 * math.cos(a)])
            lines.append((catmull([p0, p0 * 0.86 + (6, 5), p0 * 0.74 + (-5, 3), p0 * 0.66], 5, False), False, .45))
    out.append(dict(lines=lines, stip=tolist(stip_in(b, 2600, 2.4, 3)), paper=(175, 185)))
    # sagittal
    b = brain_contour(150, 112, 0.045, 1.4)
    b[:, 1] -= 18
    cer = brain_contour(46, 34, 0.05, 2.0, 90) + (-84, 92)
    lines = [(catmull([(-150, -40), (-120, -128), (-20, -150), (100, -128), (160, -50), (170, 20), (150, 60), (128, 96),
                       (118, 150)], 8, False), False, .5),
             (b, True, .9), (cer, True, .8),
             (catmull([(-70, -10), (-40, -44), (20, -50), (70, -30), (84, -4)], 6, False), False, .75),
             (catmull([(-60, -2), (-36, -30), (18, -36), (60, -20), (70, -2)], 6, False), False, .55),
             (catmull([(-10, 10), (-24, 60), (-30, 110), (-24, 156)], 6, False), False, .7),
             (catmull([(10, 14), (-4, 60), (-8, 110), (0, 156)], 6, False), False, .7)]
    for k in range(9):
        a = -2.7 + k * 0.36
        p0 = np.array([150 * math.cos(a), 112 * math.sin(a) - 18])
        lines.append((catmull([p0, p0 * 0.85 + (5, 4), p0 * 0.72 + (-6, 2), p0 * 0.62 + (0, -8)], 5, False), False, .45))
    out.append(dict(lines=lines, stip=tolist(np.vstack([stip_in(b + (0, 0), 2400, 2.2, 5), stip_in(cer - (-84, 92), 500, 1.2, 6) + (-84, 92)])), paper=(200, 190)))
    # coronal
    b = brain_contour(138, 122, 0.04, 2.2)
    lines = [(brain_contour(152, 136, 0.004, 0), True, .5), (b, True, .9),
             (np.array([(0, -120), (0, -30)]), False, .5),
             (catmull([(-6, -24), (-40, -40), (-50, -18), (-20, -4)], 6), True, .7),
             (catmull([(6, -24), (40, -40), (50, -18), (20, -4)], 6), True, .7),
             (catmull([(-4, 0), (-6, 30), (0, 44), (6, 30), (4, 0)], 5), True, .6),
             (catmull([(-120, 20), (-70, 30), (-56, 70), (-80, 104)], 6, False), False, .5),
             (catmull([(120, 20), (70, 30), (56, 70), (80, 104)], 6, False), False, .5),
             (catmull([(-22, 60), (-14, 110), (-18, 150)], 5, False), False, .6),
             (catmull([(22, 60), (14, 110), (18, 150)], 5, False), False, .6)]
    out.append(dict(lines=lines, stip=tolist(stip_in(b, 2600, 2.4, 9)), paper=(185, 180)))
    for s in out:
        pw, ph = s['paper']
        r = np.random.default_rng(int(pw))
        s['paper_path'] = mkpath([(-pw + r.normal(0, 6), -ph + r.normal(0, 6)), (pw + r.normal(0, 6), -ph + r.normal(0, 8)),
                                  (pw + r.normal(0, 6), ph + r.normal(0, 6)), (-pw + r.normal(0, 8), ph + r.normal(0, 6))], True)
    return out


SECTIONS = build_sections()


def build_traces():
    r = np.random.default_rng(11)
    tr = []
    for i in range(34):
        y = r.choice([-1, 1]) * r.uniform(150, 470) if i % 3 else r.uniform(-120, 430)
        y = round(y / 18) * 18
        x = -900 + r.uniform(0, 500)
        pts = [(x, y)]
        for k in range(r.integers(3, 7)):
            dx = r.uniform(120, 420)
            x += dx; pts.append((x, y))
            dy = r.choice([-1, 1]) * r.choice([18, 36, 54, 72])
            x += abs(dy); y += dy; pts.append((x, y))
        x += r.uniform(60, 240); pts.append((x, y))
        tr.append(np.array(pts))
    return tr


TRACES = build_traces()


# ---------------------------------------------------------------- textures
def build_textures():
    r = np.random.default_rng(3)
    grains = []
    for i in range(10):
        g = r.normal(0, 1, (H, W))
        g = ndimage.gaussian_filter(g, 0.55) * 1.7
        g = np.clip(128 + g * 30, 0, 255).astype(np.uint8)
        arr = np.dstack([g, g, g, np.full_like(g, 255)])
        grains.append(skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType))
    f = ndimage.gaussian_filter(r.normal(0, 1, (H, W)), (0.8, 46))
    f2 = ndimage.gaussian_filter(r.normal(0, 1, (H, W)), (30, 0.8))
    f3 = ndimage.gaussian_filter(r.normal(0, 1, (H, W)), 60)
    f = 0.6 * f / f.std() + 0.3 * f2 / f2.std() + 1.1 * f3 / f3.std()
    f = np.clip((f - 0.4) * 0.5, 0, 1)
    al = (f * 255).astype(np.uint8)
    arr = np.dstack([(150 * f).astype(np.uint8), (205 * f).astype(np.uint8), (210 * f).astype(np.uint8), al])
    fiber = skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    return grains, fiber


GRAINS, FIBER = build_textures()
LIN = skia.SamplingOptions(skia.FilterMode.kLinear)


# ---------------------------------------------------------------- scene pieces
def draw_hyper(c, t, a, scale=1.0, tt=None):
    """hypercube / lattice, centred coordinates"""
    e2 = ss(31, 35.5, t); e3 = ss(37, 42.5, t); e4 = ss(37.6, 43.5, t) * (1 - ss(48.4, 50.6, t))
    if tt is not None:
        e2 = e3 = e4 = 1.0
        a4 = tt * 0.35; R = rotm(0.5, tt * 0.22)
    else:
        a4 = 2 * math.pi * ss(42.5, 49.2, t); R = spin(t)
    v = HV * np.array([1, e2, e3, e4])
    x, w = v[:, 0].copy(), v[:, 3].copy()
    ca, sa = math.cos(a4), math.sin(a4)
    v[:, 0] = x * ca - w * sa; v[:, 3] = x * sa + w * ca
    s4 = 2.6 / (2.6 - v[:, 3] * (e4 if tt is None else 1))
    p3 = v[:, :3] * s4[:, None] * S3 * scale
    p2, z = proj(p3 @ R.T)
    cols = [GOLD, CYAN, CYAN, SILVER]
    es = [1, e2, e3, e4]
    for i, j, k in HE:
        if es[k] < 0.01:
            continue
        zz = (z[i] + z[j]) / 2
        seg(c, p2[i], p2[j], cols[k], a * (0.42 + 0.5 * np.clip(zz / (360 * scale) + 0.5, 0, 1)), 1.2)
    dots(c, tolist(p2), WHITE, a * 0.9, 4.2)
    return p2


def draw_solid(c, k, R, grow, a, scale=1.0, col=CYAN):
    v, e = SOLIDS[k]
    p2, z = proj((v * scale) @ R.T)
    for i, j in e:
        m = (p2[i] + p2[j]) / 2
        zz = (z[i] + z[j]) / 2
        aa = a * (0.3 + 0.7 * np.clip(zz / (600 * scale) + 0.5, 0, 1))
        seg(c, m + (p2[i] - m) * grow, m + (p2[j] - m) * grow, col, aa, 1.2)
    if grow > 0.9:
        dots(c, tolist(p2), WHITE, a * (grow - 0.9) * 8, 3.6)


def torus_curves(R, r, n, sign, off=0.0, npts=96):
    ph = np.linspace(0, 2 * math.pi, npts + 1)
    out = []
    for k in range(n):
        ps = sign * ph + 2 * math.pi * k / n + off
        out.append(np.c_[(R + r * np.cos(ps)) * np.cos(ph), (R + r * np.cos(ps)) * np.sin(ph), r * np.sin(ps)])
    return out


TOR_G = torus_curves(300, 132, 18, 1)
TOR_S = torus_curves(300, 132, 18, -1)
TOR_I = torus_curves(300, 62, 9, 1, 0.3)
TOR9 = ((torus_curves(290, 44, 16, 1), GOLD, 0.7), (torus_curves(290, 44, 16, -1), SILVER, 0.55))


def draw_torus(c, Rm, a, scale=1.0, zdepth=450.0, sets=None):
    for curves, col, aa in (sets or ((TOR_G, GOLD, 0.62), (TOR_S, SILVER, 0.5), (TOR_I, GOLD, 0.34))):
        for cv in curves:
            p2, z = proj((cv * scale) @ Rm.T)
            for i in range(0, len(p2) - 1, 12):
                zz = z[i + 6]
                line(c, p2[i:i + 13], col, a * aa * (0.28 + 0.72 * np.clip(zz / (zdepth * scale) + 0.5, 0, 1)), 1.1)


def ring12(c, Rm, t, a, R=300.0, inner=True):
    th = np.arange(12) * math.pi / 6 - math.pi / 2
    def P3(ang, rad):
        p = np.c_[rad * np.cos(ang), rad * np.sin(ang), np.zeros_like(ang)]
        return proj(p @ Rm.T)[0]
    cth = np.linspace(0, 2 * math.pi, 121)
    line(c, P3(cth, R), GOLD, a * 0.8, 1.3)
    nodes = P3(th, R)
    if inner:
        ia = a * ss(70.2, 72.5, t)
        z0 = P3(np.array([0.0]), 0.0)[0]
        for p in nodes:
            seg(c, z0, p, SILVER, ia * 0.16, 1.0)
        tri = P3(np.arange(4) * 2 * math.pi / 3 - math.pi / 2 + 0.16 * (t - 70), R)
        sq = P3(np.arange(5) * math.pi / 2 - math.pi / 2 - 0.12 * (t - 70), R)
        line(c, tri, CYAN, ia * 0.8, 1.3)
        line(c, sq, CYAN, ia * 0.6, 1.3)
    return nodes


def draw_spiral(c, f, a, stip=1.0):
    n = max(2, int(len(SPIRAL) * f))
    line(c, SPIRAL[:n], CHALK, a * 0.95, 1.6)
    line(c, -SPIRAL[:n], CHALK, a * 0.4, 1.1)
    rmax = SR[n - 1]
    for k in range(-1, 10):
        thk = k * math.pi / 2
        rk = 6.2 * math.exp(SB * thk)
        if rk > rmax:
            break
        aa = a * 0.3 * ss(0, 1, (rmax - rk) / (rk * 0.4 + 1))
        arc = np.linspace(thk - 0.5, thk + math.pi / 2 + 0.5, 40)
        line(c, np.c_[rk * np.cos(arc), rk * np.sin(arc)], CHALK, aa, 1.0)
        e = np.array([math.cos(thk), math.sin(thk)])
        seg(c, e * rk * 0.2, e * rk * 1.25, CHALK, aa * 0.8, 1.0)
        seg(c, e * rk + (-e[1] * 7, e[0] * 7), e * rk - (-e[1] * 7, e[0] * 7), CHALK, aa * 1.6, 1.0)
    k = int(np.searchsorted(SPIRAL_STIP_R, rmax))
    dots(c, SPIRAL_STIP_L[:k], CHALK, a * 0.5 * stip, 1.5)


def draw_water(c, t, a):
    th = math.radians(104.5) * ss(113.4, 116.6, t)
    L = 215.0
    hl = np.array([-L * math.sin(th / 2), L * math.cos(th / 2)])
    hr = np.array([L * math.sin(th / 2), L * math.cos(th / 2)])
    O = np.zeros(2)
    seg(c, O, hl, SILVER, a * 0.8, 1.3); seg(c, O, hr, SILVER, a * 0.8, 1.3)
    circ(c, 0, 0, 20, SILVER, a * 0.8, 1.2)
    for h, lab in ((hl, 'H'), (hr, 'H')):
        circ(c, h[0], h[1], 11, SILVER, a * 0.8, 1.2)
    text(c, 'O', -30, -22, TF_MONO, 13, SILVER, a * 0.7, align='r')
    text(c, 'H', hl[0] - 20, hl[1] + 24, TF_MONO, 13, SILVER, a * 0.7 * ss(0.2, 0.6, th), align='r')
    text(c, 'H', hr[0] + 20, hr[1] + 24, TF_MONO, 13, SILVER, a * 0.7 * ss(0.2, 0.6, th))
    if th > 0.05:
        arc = np.linspace(math.pi / 2 - th / 2, math.pi / 2 + th / 2, 30)
        line(c, np.c_[62 * np.cos(arc), 62 * np.sin(arc)], CHALK, a * 0.6, 1.0)
        text(c, '%.1f°' % math.degrees(th), 0, 96, TF_MONO, 14, CHALK, a * 0.75, align='c')
    # polarity arrows along the arms, then their components
    dec = ss(116.4, 117.4, t)        # decomposition appears
    can = ss(117.3, 118.8, t)        # sideways cancel, vertical merge
    pa = a * (1 - 0.75 * dec)
    for h in (hl, hr):
        arrow(c, h * 0.78, h * 0.34, CYAN, pa * ss(113.6, 114.6, t), 1.4)
    comp = 110.0
    sx = comp * math.sin(th / 2); sy = comp * math.cos(th / 2)
    for sgn, h in ((-1, hl), (1, hr)):
        base = h * 0.66
        bx = lerp(base[0], 0, can)
        # sideways (cyan, transforms -> cancels)
        arrow(c, (bx, base[1]), (bx - sgn * sx * (1 - can), base[1]), CYAN, a * dec * (1 - can) * 0.95, 1.4)
        # vertical
        arrow(c, (bx, base[1]), (bx, base[1] - sy), GOLD, a * dec * (1 - can) * 0.9, 1.4)
    if can > 0:
        y0 = L * math.cos(th / 2) * 0.66
        arrow(c, (0, y0), (0, y0 - 2 * sy * (0.5 + 0.5 * can) - 60 * can), GOLD, a * can, 1.9, 14)


def draw_section(cB, cL, k, a, lw=1.0, paper=True):
    s = SECTIONS[k]
    if paper:
        sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(190 * a)))
        sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
        cB.save(); cB.translate(12, 16); cB.drawPath(s['paper_path'], sh); cB.restore()
        cB.drawPath(s['paper_path'], skia.Paint(AntiAlias=True, Color=skia.Color(13, 40, 46, int(255 * a))))
        cL.drawPath(s['paper_path'], skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(235 * a))))
        cL.drawPath(s['paper_path'], P(CHALK, a * 0.22, 1.0 * lw))
    dots(cL, s['stip'], CHALK, a * 0.62, 1.7 * lw)
    for pts, cl, al in s['lines']:
        line(cL, pts, CHALK, a * al * 0.8, 1.1 * lw, cl)


def draw_figure(cB, cL, a, reveal=1.0, lw=1.0, paper=True, sub=4):
    if a <= 0.004:
        return
    if paper:
        sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(200 * a)))
        sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))
        cB.save(); cB.translate(12, 18); cB.drawPath(FIG_PATH, sh); cB.restore()
        cB.drawPath(FIG_PATH, skia.Paint(AntiAlias=True, Color=skia.Color(20, 27, 32, int(255 * a))))
        cL.drawPath(FIG_PATH, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(240 * a))))
    for i in range(sub):
        dots(cL, FIG_STIP_L[i], (232, 232, 226), a * 0.5 * ss(i * 0.2, i * 0.2 + 0.4, reveal), 1.7 * lw)
    cL.drawPath(FIG_PATH, P((226, 230, 232), a * 0.7, 1.15 * lw))
    for pts in FIG_INNER:
        line(cL, pts, (226, 230, 232), a * 0.5, 1.0 * lw)


IRI = [(255, 40, 150), (255, 150, 30), (240, 235, 60), (50, 230, 120), (40, 210, 255), (120, 80, 255), (255, 40, 150)]


def draw_interference(c, t, a):
    if a <= 0.004:
        return
    r2 = np.random.default_rng(55)
    for i in range(16):
        y = -300 + i * 38 + r2.uniform(-8, 8)
        h = r2.uniform(8, 34)
        p1, p2, p3 = r2.uniform(0, 6.28, 3)
        x0 = -620 + r2.uniform(-80, 80) + 34 * math.sin(t * 0.55 + p1)
        wd = r2.uniform(500, 1100) * (1 - abs(i - 8) / 14)
        ph = r2.uniform(0, 1) + t * 0.11
        lev = 0.5 + 0.28 * math.sin(t * 1.3 + p2) + 0.07 * math.sin(t * 4.1 + p3)
        cols = []
        for k in range(7):
            f = (k / 6 * 1.4 + ph) % 1 * 6
            c0 = IRI[int(f)]; c1 = IRI[int(f) + 1]; u = f - int(f)
            cols.append(skia.Color(int(lerp(c0[0], c1[0], u)), int(lerp(c0[1], c1[1], u)), int(lerp(c0[2], c1[2], u)),
                                   int(255 * a * max(0.0, lev) * math.sin(math.pi * k / 6) ** 0.7)))
        p = skia.Paint(AntiAlias=False)
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x0 + wd, 0)], cols))
        p.setBlendMode(skia.BlendMode.kPlus)
        c.drawRect(skia.Rect.MakeXYWH(x0, y, wd, h), p)


def draw_traces(c, f, a, lw=1.0):
    if a <= 0.004:
        return
    for i, tr in enumerate(TRACES):
        ff = min(1.0, max(0.0, f * 1.5 - (i % 7) * 0.07))
        if ff <= 0:
            continue
        pp = partial(tr, ff)
        line(c, pp, GOLD, a * 0.42, 1.1 * lw)
        circ(c, tr[0][0], tr[0][1], 3.4, GOLD, a * 0.5, 1.0 * lw)
        if ff >= 1:
            circ(c, tr[-1][0], tr[-1][1], 3.4, GOLD, a * 0.6, 1.0 * lw)


# ---------------------------------------------------------------- captions
PLATES = [('I', 'THE ONE'), ('II', 'THE DYAD'), ('III', 'NUMBER'), ('IV', 'FORM'), ('V', 'COSMOS'),
          ('VI', 'CHANGE OF BASIS'), ('VII', 'MATTER'), ('VIII', 'THE OBSERVER'), ('IX', 'RETURN')]
TS = [0, 12, 30, 50, 70, 90, 105, 120, 135, 150]


def captions(c, t):
    # plate border
    c.drawRect(skia.Rect.MakeLTRB(44, 44, W - 44, H - 44), P(SILVER, 0.07, 1.0))
    for k, (num, name) in enumerate(PLATES):
        a = win(t, TS[k] + (1.5 if k == 0 else 0.6), TS[k + 1] - 0.2, 1.4, 1.0)
        if k == 8:
            a = win(t, 135.6, 147.5, 1.4, 1.5)
        if a <= 0:
            continue
        text(c, 'FIGURA ' + num, 84, H - 104, TF_SERIF, 24, SILVER, a * 0.8, sp=8)
        text(c, name, 85, H - 76, TF_SERIF, 15, GOLD, a * 0.78, sp=6)
        ex, ey = W - 84, H - 82
        mx, my = W - 84, 96
        def mono(lines, cols=None):
            for i, s in enumerate(lines):
                text(c, s, mx, my + i * 25, TF_MONO, 15, (cols[i] if cols else SILVER), a * 0.62, align='r')
        if k == 0:
            text(c, 'NOUS', CX, 104, TF_SERIF, 24, SILVER, win(t, 3, 11, 2, 2) * 0.8, sp=16, align='c')
            text(c, 'A COMPUTATIONAL COSMOGONY', CX, 132, TF_SERIF, 12, GOLD, win(t, 4, 11, 2, 2) * 0.7, sp=6, align='c')
            mono(['n = 1'])
        elif k == 1:
            rich(c, [('HRH', 'i'), (' −1', 's'), (' = diag(1, −1)', 'n')], ex, ey, 30, WHITE, a * ss(16, 18, t) * 0.85)
            mono(['Σ  +1', 'Δ  −1', 'R² = I'], [GOLD, CYAN, SILVER])
        elif k == 2:
            n = 2 if t < 33 else 4 if t < 39.5 else 16
            mono(['n = %d' % n, 'dim %d' % (1 if n == 2 else 2 if n == 4 else 4), '{0,1}ⁿ'])
        elif k == 3:
            i = max(0, min(4, int(np.searchsorted(SOLID_T, t)) - 1))
            V, E, F = SOLID_VEF[i]
            rich(c, [('V', 'i'), (' − ', 'n'), ('E', 'i'), (' + ', 'n'), ('F', 'i'), (' = 2', 'n')], ex, ey, 30, WHITE, a * 0.85)
            mono(['V %2d' % V, 'E %2d' % E, 'F %2d' % F, '%d − %d + %d = 2' % (V, E, F)])
        elif k == 4:
            rich(c, [('12 = 3 × 4', 'n')], ex, ey, 30, WHITE, a * 0.85)
            mono(['k mod 3', 'k mod 4', 'k = 0 … 11'], [CYAN, CYAN, SILVER])
        elif k == 5:
            mono(['n² = 144' if t < 96.8 else 'n  = 12', 'ω₁ : ω₂ = 3 : 2'], [CYAN if t < 96.8 else GOLD, SILVER])
        elif k == 6:
            th = 104.5 * ss(113.4, 116.6, t)
            mono(['r = a·e^(bθ)', 'θ = %5.1f°' % th, '2cos(θ/2) = %.3f' % (2 * math.cos(math.radians(th) / 2))],
                 [CHALK, SILVER, GOLD])
        elif k == 7:
            mono(['ax · sag · cor', 's(t+1) = F(s(t))'])
        elif k == 8:
            mono(['1 ⊂ 2 ⊂ 16 ⊂ 5 ⊂ 12 ⊂ 1'])


# ---------------------------------------------------------------- frame
surfL = skia.Surface(W, H)
surfB = skia.Surface(W, H)
surfS = skia.Surface(W // 4, H // 4)


def teal_amount(t):
    return 0.22 + 0.78 * ss(105, 109, t) * (1 - 0.62 * ss(119.5, 123, t)) * (1 - ss(135, 140, t))


def render(t):
    cL = surfL.getCanvas(); cB = surfB.getCanvas()
    cL.resetMatrix(); cB.resetMatrix()
    cL.clear(skia.ColorBLACK)
    # ---- background
    te = teal_amount(t)
    c0 = (lerp(7, 9, te), lerp(13, 62, te), lerp(15, 72, te))
    c1 = (lerp(2, 3, te), lerp(4, 24, te), lerp(5, 30, te))
    bp = skia.Paint()
    bp.setShader(skia.GradientShader.MakeRadial(skia.Point(CX, CY), 1150,
                 [skia.Color(int(c0[0]), int(c0[1]), int(c0[2])), skia.Color(int(c1[0]), int(c1[1]), int(c1[2]))]))
    cB.drawPaint(bp)
    fp = skia.Paint(); fp.setAlphaf((0.03 + 0.03 * te) * ss(4, 14, t)); fp.setBlendMode(skia.BlendMode.kPlus)
    cB.drawImage(FIBER, 0, 0, LIN, fp)

    cL.translate(CX, CY); cB.translate(CX, CY)
    c = cL
    glob = ss(0.5, 4, t) * (1 - ss(148.8, 150, t))

    # ---- far planes (star-dust, stipple) with parallax drift
    sa = ss(6, 14, t) * (1 - ss(146.5, 149, t))
    zoom = 1 + 0.0009 * t
    push = ss(105, 109, t) * (1 - ss(109, 112, t))
    for i, (pl, par, al, sz) in enumerate(zip(STARS, (0.25, 0.5, 1.0), (0.22, 0.3, 0.4), (1.2, 1.5, 1.9))):
        c.save()
        s_ = (1 + (zoom - 1) * (1 + 3 * par)) * (1 + push * par * 1.4)
        c.scale(s_, s_)
        c.rotate(t * 0.05 * par)
        c.translate(-t * 0.9 * par, math.sin(t * 0.05) * 14 * par)
        dots(c, pl, SILVER, sa * al * (1 - 0.5 * te), sz / s_)
        c.restore()

    # ---- I the one / II the dyad
    a2 = win(t, 12.3, 30.6, 1.0, 0.7)
    if a2 > 0:
        d = S3 * ss(12.6, 16.5, t)
        th = math.pi * (ss(17.5, 20.5, t) + ss(22, 25, t) + ss(26.3, 29.2, t))
        p0 = np.array([-d * math.cos(th), -d * math.sin(th)]); p1 = -p0
        ml = P(SILVER, a2 * 0.3, 1.0); ml.setPathEffect(skia.DashPathEffect.Make([3, 9], 0))
        c.drawLine(0, -430, 0, 430, ml)
        orb = P(SILVER, a2 * 0.12 * ss(15, 17, t), 1.0)
        c.drawCircle(0, 0, d, orb)
        la = a2 * ss(14.5, 16.5, t)
        # difference (cyan): the arrow that flips; sum (gold): the fixed midpoint
        arrow(c, p0 * 0.88, p1 * 0.88, CYAN, la * 0.8, 1.3, 13)
        circ(c, 0, 0, 22 + 3 * math.sin(t * 1.3), GOLD, la * 0.9, 1.4)
        circ(c, 0, 0, 34, GOLD, la * 0.25, 1.0)
        seg(c, (0, -64), (0, -34), GOLD, la * 0.7, 1.2); seg(c, (0, 34), (0, 64), GOLD, la * 0.7, 1.2)
        for p, lab in ((p0, '0'), (p1, '1')):
            circ(c, p[0], p[1], 5.2, WHITE, a2, fill=True)
            circ(c, p[0], p[1], 13, SILVER, la * 0.5, 1.0)
            text(c, lab, p[0], p[1] + 46, TF_MONO, 15, SILVER, la * 0.85, align='c')
        text(c, '0 + 1', 46, -40, TF_MONO, 12, GOLD, la * 0.7)
        text(c, '0 − 1', p1[0] * 0.5, p1[1] * 0.5 - 14 if abs(p1[1]) < 60 else p1[1] * 0.5, TF_MONO, 12, CYAN,
             la * 0.7 * (1 - min(1, abs(math.sin(th)) * 3)), align='c')

    # ---- III number: hypercube
    a3 = win(t, 29.8, 51.0, 0.8, 0.8)
    if a3 > 0:
        c.save()
        z3 = 1 + 0.10 * ss(30, 50, t)
        # lattice parallax stipple
        la3 = a3 * ss(34, 40, t)
        if la3 > 0:
            for layer, (sc, al) in enumerate(((0.7, 0.2), (1.25, 0.3), (2.1, 0.22))):
                c.save()
                s_ = sc * (1 + 0.5 * ss(30, 50, t) * (layer + 1) * 0.35)
                c.scale(s_, s_); c.rotate(8 * layer + t * 0.25 * (layer + 1))
                g = [skia.Point(float(i * 120), float(j * 120)) for i in range(-9, 10) for j in range(-6, 7)]
                dots(c, g, CYAN, la3 * al, 2.0 / s_)
                c.restore()
        c.scale(z3, z3)
        draw_hyper(c, t, a3 if t < 50 else a3)
        c.restore()

    # ---- IV form: solids
    a4 = win(t, 49.6, 71.2, 1.0, 0.9)
    if a4 > 0:
        R = spin(t)
        zc = (1 + 0.10) * (1 - 0.0 * t)
        c.save(); c.scale(1.10, 1.10)
        for k in range(5):
            t0, t1 = SOLID_T[k], SOLID_T[k + 1]
            gin = ss(t0 - 0.9, t0 + 0.7, t) if k > 0 else ss(50.0, 51.0, t)
            gout = 1 - ss(t1 - 0.9, t1 + 0.7, t)
            g = gin * gout
            if g > 0.003:
                draw_solid(c, k, R, 0.08 + 0.92 * g, a4 * g ** 0.6, col=CYAN)
        c.restore()
    # circumscribing circle -> ring of twelve (gold: preserved)
    ac = ss(50.5, 53, t) * (1 - ss(89.5, 92.0, t))
    tilt = 1.08 * ss(76.5, 84, t) * (1 - ss(87.6, 90.6, t))
    Rt = rotm(tilt, 0, 0.06 * max(0, t - 76))
    rr = 300 * lerp(1.10, 1.0, ss(69.5, 71.5, t))
    if ac > 0 and t < 70:
        circ(c, 0, 0, rr, GOLD, ac * 0.7, 1.3)
        ticks(c, rr, 60, 5, GOLD, ac * 0.3, 1.0, 5, 10)
    nodes = None
    if t >= 69.5:
        a5 = ss(69.5, 71, t) * (1 - ss(89.8, 92.2, t))
        if t < 70:
            pass
        elif a5 > 0:
            nodes = ring12(c, Rt, t, a5, 300.0)
        ta = ss(75.5, 82, t) * (1 - ss(87.4, 90.2, t))
        if ta > 0:
            draw_torus(c, Rt, ta)
    # 12 nodes: ring -> two columns
    if 69.8 <= t < 106:
        an = ss(69.8, 71.5, t) * (1 - ss(104.3, 105.6, t))
        th = np.arange(12) * math.pi / 6 - math.pi / 2
        ringp = proj(np.c_[300 * np.cos(th), 300 * np.sin(th), np.zeros(12)] @ Rt.T)[0]
        mv = ss(90.2, 92.6, t)
        yy = (np.arange(12) - 5.5) * 50.0
        Lp = np.c_[np.full(12, -390.0), yy]; Rp = np.c_[np.full(12, 390.0), yy]
        nl = ringp + (Lp - ringp) * mv; nr = ringp + (Rp - ringp) * mv
        dim = 1 - 0.65 * ss(98, 99.5, t)
        dots(c, tolist(nl), WHITE, an * dim, 6.0)
        if mv > 0:
            dots(c, tolist(nr), WHITE, an * dim, 6.0)
        # ---- VI tangle -> strands
        ta = ss(91.2, 93.8, t) * an
        if ta > 0:
            rel = ss(95.6, 98.2, t)
            draw_on = ss(91.2, 94.2, t)
            for i in range(12):
                for j in range(12):
                    if i != j and rel >= 0.999:
                        continue
                    yj = lerp(yy[j], yy[i], rel)
                    wob = (1 - rel) * (TB[i, j] * 70 + 22 * math.sin(t * 0.9 + TPH[i, j]))
                    path = skia.Path()
                    path.moveTo(-390, yy[i])
                    path.cubicTo(-130, yy[i] + wob, 130, yj - wob * 0.7, 390, yj)
                    if i == j:
                        col = (lerp(CYAN[0], GOLD[0], rel), lerp(CYAN[1], GOLD[1], rel), lerp(CYAN[2], GOLD[2], rel))
                        al = lerp(0.2, 0.85, rel) * dim
                    else:
                        col = CYAN; al = 0.2 * (1 - rel) ** 1.5
                    p = P(col, ta * al, 1.1)
                    if draw_on < 1:
                        p.setPathEffect(skia.DashPathEffect.Make([900 * draw_on + 0.1, 2000], 0))
                    c.drawPath(path, p)
        # pendular modes, 3:2
        pa = win(t, 98.3, 105.4, 1.2, 0.9)
        if pa > 0:
            def angs(tt):
                u = min(1.0, max(0.0, (tt - 99.2) / 5.2))
                p = 0.5 * math.cos(2 * math.pi * u); m = 0.3 * math.cos(3 * math.pi * u)
                return (p + m) * 0.62, (p - m) * 0.62
            Lr = 400.0; py = -265.0
            seg(c, (-330, py), (330, py), SILVER, pa * 0.5, 1.1)
            a_, b_ = angs(t)
            for sx, ang, col in ((-150, a_, CYAN), (150, b_, GOLD)):
                bob = np.array([sx + Lr * math.sin(ang), py + Lr * math.cos(ang)])
                seg(c, (sx, py), bob, SILVER, pa * 0.7, 1.1)
                seg(c, (sx, py), (sx, py + Lr + 30), SILVER, pa * 0.12, 1.0)
                circ(c, bob[0], bob[1], 11, WHITE, pa * 0.9, 1.3)
                circ(c, bob[0], bob[1], 3.4, WHITE, pa, fill=True)
                circ(c, sx, py, 3.2, SILVER, pa * 0.8, fill=True)
                tr = []
                for q in range(70):
                    tau = q * 0.045
                    aa, bb = angs(t - tau)
                    g = aa if sx < 0 else bb
                    if t - tau < 99.2 and q > 1:
                        break
                    tr.append((sx + Lr * math.sin(g), py + Lr * math.cos(g) + 26 + tau * 46))
                tr = np.array(tr)
                for q in range(0, max(0, len(tr) - 2), 6):
                    line(c, tr[q:q + 7], col, pa * 0.75 * (1 - q / 70), 1.3)

    # ---- VII matter
    a7 = win(t, 105.0, 121.0, 0.8, 1.0)
    if a7 > 0:
        # passage through the core: rings rushing outward
        pu = (t - 105.0)
        for k in range(9):
            r_ = 14 * math.exp(1.25 * (pu - 0.1) - k * 0.42 + 1.2)
            if 4 < r_ < 1500:
                al = a7 * 0.6 * (1 - ss(300, 1400, r_)) * (1 - ss(108.0, 110.5, t))
                circ(c, 0, 0, r_, GOLD if k % 2 == 0 else SILVER, al, 1.2)
                if k % 2 == 0:
                    ticks(c, r_, 12, r_ * 0.06, GOLD, al * 0.7)
        f = ss(107.6, 114.2, t) ** 1.0
        dimw = 1 - 0.55 * ss(113, 115, t)
        fo = 1 - ss(119.6, 121, t)
        c.save()
        c.scale(1 + 0.05 * ss(107, 120, t), 1 + 0.05 * ss(107, 120, t))
        c.rotate(-(t - 107) * 0.5)
        sa7 = a7 * ss(107.4, 108.6, t)
        # engraved construction
        ca_ = sa7 * 0.22 * dimw * ss(109, 113, t)
        for k in range(12):
            e = (math.cos(k * math.pi / 6), math.sin(k * math.pi / 6))
            seg(c, (e[0] * 60, e[1] * 60), (e[0] * 492, e[1] * 492), CHALK, ca_ * 0.6, 1.0)
        circ(c, 0, 0, 478, CHALK, ca_ * 1.6, 1.1)
        ticks(c, 478, 144, 7, CHALK, ca_ * 1.5, 1.0, 12, 16)
        dashed_circle(c, 296, CHALK, ca_ * 1.2)
        draw_spiral(c, max(0.02, f), sa7 * dimw * fo)
        c.restore()
        ka = ss(107.2, 109.5, t) * a7 * (0.9 - 0.45 * ss(113, 115, t))
        dots(c, CORE_L[:int(len(CORE_L) * ss(107.2, 110.5, t))], CHALK, ka * 0.75, 1.6)
        wa = win(t, 112.8, 120.4, 1.0, 0.9)
        if wa > 0:
            draw_water(c, t, wa)

    # ---- VIII the observer
    a8 = win(t, 119.6, 137.6, 1.2, 2.0)
    pull = ss(135, 142, t)
    if a8 > 0:
        c.save(); cB.save()
        s8 = (1 + 0.035 * ss(120, 135, t)) * lerp(1.0, 0.5, pull)
        c.scale(s8, s8); cB.scale(s8, s8)
        ia = a8 * win(t, 125.5, 135.2, 1.0, 1.2)
        draw_interference(c, t, ia * 0.62)
        draw_traces(c, ss(121.5, 128.5, t), a8)
        sep = ss(121.6, 125.4, t)
        tgt = [(470, -250), (640, 150), (330, 330)]
        par = [1.0, 1.7, 0.6]
        order = [1, 0, 2]
        for k in order:
            dr = np.array([math.sin(t * 0.21 + k * 2) * 16, math.cos(t * 0.17 + k) * 10]) * par[k] + np.array([-(t - 128) * 3.0 * par[k], 0])
            pos = np.array(tgt[k]) * sep + dr * sep
            sc = lerp(1.0, [0.8, 0.92, 0.72][k], sep)
            ak = a8 * (ss(119.8, 121.6, t) if k == 0 else ss(121.6, 123.4, t))
            for cc in (c, cB):
                cc.save(); cc.translate(float(pos[0]), float(pos[1])); cc.rotate([-4, 5, -7][k] * sep); cc.scale(sc, sc)
            pa_ = ss(121.2, 122.6, t)
            if pa_ > 0:
                draw_section(cB, c, k, ak * 1.0, paper=True) if pa_ >= 1 else (draw_section(cB, c, k, ak * pa_, paper=True))
            else:
                draw_section(cB, c, k, ak, paper=False)
            c.restore(); cB.restore()
        fa = a8 * ss(123.2, 126.4, t)
        if fa > 0:
            reach = ss(124.5, 131.5, t)
            off = np.array([-34.0 - 70 * (1 - reach), 0.0]) - FIG_TIP
            for cc in (c, cB):
                cc.save(); cc.translate(float(off[0]), float(off[1]))
            draw_figure(cB, c, fa, reveal=ss(123.2, 127.6, t) * 1.2)
            c.restore(); cB.restore()
        c.restore(); cB.restore()

    # ---- IX return: nested rings
    a9 = ss(136.2, 140.5, t) * (1 - ss(146.6, 149.0, t))
    if a9 > 0:
        c.save()
        s9 = lerp(2.3, 1.0, ss(135.2, 143, t))
        c.scale(s9, s9)
        lw = 1.0 / s9 ** 0.5
        tt = t - 135
        for r_, al in ((112, .55), (232, .5), (348, .5), (468, .55)):
            circ(c, 0, 0, r_, GOLD, a9 * al, 1.2 * lw)
        ticks(c, 112, 16, 5, GOLD, a9 * 0.4, lw)
        ticks(c, 232, 60, 4, GOLD, a9 * 0.3, lw, 12, 9)
        ticks(c, 348, 12, 8, GOLD, a9 * 0.5, lw)
        ticks(c, 468, 144, 5, GOLD, a9 * 0.3, lw, 12, 11)
        # lattice
        c.save(); draw_hyper(c, t, a9 * 0.9, scale=0.27, tt=tt + 3); c.restore()
        # solids
        for k in range(5):
            ang = -math.pi / 2 + k * 2 * math.pi / 5 + tt * 0.035
            c.save(); c.translate(172 * math.cos(ang), 172 * math.sin(ang))
            draw_solid(c, [1, 0, 2, 4, 3][k], rotm(0.4, tt * 0.3 + k), 1.0, a9 * 0.85, scale=0.135)
            c.restore()
        # torus seen along its axis
        draw_torus(c, rotm(0, 0, tt * 0.05), a9 * 0.9, zdepth=90.0, sets=TOR9)
        th = np.arange(12) * math.pi / 6 - math.pi / 2 + tt * 0.05
        dots(c, tolist(np.c_[290 * np.cos(th), 290 * np.sin(th)]), WHITE, a9, 4.5)
        # outer ring: the observer
        c.save(); c.translate(-(FIG_TIP[0] * 0.2) - 356, -FIG_TIP[1] * 0.2); c.scale(0.2, 0.2)
        draw_figure(cB, c, a9 * 0.6, 1.2, lw=2.6, paper=False, sub=1)
        c.restore()
        for k, ang in enumerate((-math.pi / 2, 0.0, math.pi / 2)):
            c.save(); c.translate(408 * math.cos(ang), 408 * math.sin(ang)); c.scale(0.25, 0.25)
            draw_section(cB, c, k, a9 * 0.5, lw=2.6, paper=False)
            c.restore()
        for k in range(48):
            ang = k * 2 * math.pi / 48 + 0.065
            if min(abs(((ang - q + math.pi) % (2 * math.pi)) - math.pi) for q in (0, math.pi / 2, math.pi, -math.pi / 2)) < 0.3:
                continue
            r0, r1 = (360, 400) if k % 2 else (372, 456)
            seg(c, (r0 * math.cos(ang), r0 * math.sin(ang)), (r1 * math.cos(ang), r1 * math.sin(ang)), GOLD, a9 * 0.35, lw)
            circ(c, r1 * math.cos(ang), r1 * math.sin(ang), 2.2, GOLD, a9 * 0.5, lw)
        c.restore()

    # ---- the constant: central axis + the luminous point
    ax_a = 0.10 * ss(8, 14, t) * (1 - ss(146.5, 149, t))
    seg(c, (0, -500), (0, -40), SILVER, ax_a, 1.0); seg(c, (0, 40), (0, 500), SILVER, ax_a, 1.0)
    br = 1.0 + 0.08 * math.sin(t * 0.8)
    pr = (3.2 + 2.2 * ss(0, 12, t)) * br
    circ(c, 0, 0, pr * 3.2, WHITE, glob * 0.22, fill=True)
    circ(c, 0, 0, pr, WHITE, glob, fill=True)

    # ---- captions (in L so they share the glow)
    c.resetMatrix()
    captions(c, t)

    # ---- composite
    imgL = surfL.makeImageSnapshot()
    cs = surfS.getCanvas(); cs.resetMatrix(); cs.clear(skia.ColorBLACK); cs.scale(0.25, 0.25)
    cs.drawImage(imgL, 0, 0, LIN)
    imgS = surfS.makeImageSnapshot()
    cB.resetMatrix()
    pp = skia.Paint(); pp.setBlendMode(skia.BlendMode.kPlus)
    cB.drawImage(imgL, 0, 0, LIN, pp)
    cB.save(); cB.scale(4, 4)
    for sig, al in ((1.6, 0.55), (7.0, 0.42)):
        bpn = skia.Paint(); bpn.setBlendMode(skia.BlendMode.kPlus); bpn.setAlphaf(al)
        bpn.setImageFilter(skia.ImageFilters.Blur(sig, sig))
        cB.drawImage(imgS, 0, 0, LIN, bpn)
    cB.restore()
    vp = skia.Paint()
    vp.setShader(skia.GradientShader.MakeRadial(skia.Point(CX, CY), 1120, [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 185)], [0, 0.5, 1]))
    cB.drawPaint(vp)
    fr = int(round(t * FPS))
    gp = skia.Paint(); gp.setBlendMode(skia.BlendMode.kOverlay)
    gp.setAlphaf(0.34 + 0.08 * math.sin(t * 0.7))
    gi = GRAINS[(fr * 7 + (fr // 3)) % len(GRAINS)]
    cB.save()
    if fr % 2:
        cB.translate(W, 0); cB.scale(-1, 1)
    cB.drawImage(gi, 0, 0, skia.SamplingOptions(), gp)
    cB.restore()
    if t > 148.6 or t < 0.6:
        f_ = (1 - ss(0, 0.6, t)) + ss(148.8, 150, t) * 0.0
        cB.drawColor(skia.Color(0, 0, 0, int(255 * min(1, f_))))
    return surfB.toarray(colorType=skia.kRGBA_8888_ColorType)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        from PIL import Image
        for ts in sys.argv[3:]:
            arr = render(float(ts))
            Image.fromarray(arr[:, :, :3]).save(os.path.join(sys.argv[2], 'f_%07.2f.jpg' % float(ts)), quality=90)
    else:
        f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        tmp = out.replace('.mp4', '.part.mp4')
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H),
                               '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '21', '-maxrate', '7M',
                               '-bufsize', '14M', '-pix_fmt', 'yuv420p', '-g', '48', tmp], stdin=subprocess.PIPE)
        for f in range(f0, f1):
            ff.stdin.write(render(f / FPS).tobytes())
        ff.stdin.close()
        if ff.wait() == 0:
            os.rename(tmp, out)
