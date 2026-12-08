"""NOUS, second engine. Layers: STATE (mathematics) -> GEOMETRY -> SCHEDULE -> DRAW -> ANNOTATE (off for the first NOUS)."""
from nous import *          # helpers, palette, type, shared static data
import nous as N
from scipy.linalg import logm, expm

ANNOTATE = os.environ.get('NOUS_ANNOTATE') == '1'   # analytical disclosure layer: off = first NOUS, on = second NOUS
RING = 330.0
r2 = np.random.default_rng(21)

# ============================================================ STATE (mathematics only)
T_STEP0, STEP = 71.6, 1.25


def st_dyad(t):
    d = S3 * ss(12.6, 16.5, t)
    th = math.pi * (ss(17.5, 20.5, t) + ss(22, 25, t) + ss(26.3, 29.2, t))
    return d, th


def st_hyper(t):
    e2 = ss(31, 34.5, t); e3 = ss(35.5, 39, t); e4 = ss(40, 43.5, t) * (1 - ss(48.4, 50.6, t))
    a4 = 2 * math.pi * ss(43.8, 49.2, t)
    return e2, e3, e4, a4


def st_counter(t):
    """shared modular state: integer n, eased continuous s, settled flag, fraction of the current step"""
    x = (t - T_STEP0) / STEP
    if x <= 0:
        return 0, 0.0, True, 1.0
    n = int(x); fr = x - n
    if n >= 12:
        return 12, 12.0, True, 1.0
    return n, n + ss(0, 0.6, fr), fr > 0.6, fr


def crt(n):
    """node shared by the triangle (class n mod 4) and the square (class -n mod 3)"""
    for k in range(12):
        if k % 4 == n % 4 and k % 3 == (-n) % 3:
            return k


def st_pend(t):
    u = min(1.0, max(0.0, (t - 99.0) / 5.0))
    p = 0.4 * math.cos(2 * math.pi * u); m = 0.4 * math.cos(3 * math.pi * u)
    return u, p, m


def st_water(t):
    return math.radians(104.5) * ss(113.4, 116.6, t)


# coupling operator on twelve sites: circulant, couplings at distances 1, 3, 5
_c = {0: 1.0, 1: 0.8, 3: 0.5, 5: 0.3}
A_OP = np.array([[_c.get(min((i - j) % 12, (j - i) % 12), 0.0) for j in range(12)] for i in range(12)])
_k = np.arange(12)
_cols = [np.ones(12) / math.sqrt(12)]
for f in range(1, 6):
    _cols.append(np.cos(2 * math.pi * f * _k / 12) / math.sqrt(6)); _cols.append(np.sin(2 * math.pi * f * _k / 12) / math.sqrt(6))
_cols.append(np.cos(math.pi * _k) / math.sqrt(12))
Q_F = np.array(_cols).T
from scipy.optimize import linear_sum_assignment
_ri, _ci = linear_sum_assignment(-np.abs(Q_F))
Q_F = Q_F[:, _ci]
Q_F = Q_F * np.sign(np.diag(Q_F))[None, :]
if np.linalg.det(Q_F) < 0:
    Q_F[:, -1] *= -1
A_PATH = []
_smin = 9.0
for i in range(81):
    tq = i / 80
    U_, S_, Vt_ = np.linalg.svd((1 - tq) * np.eye(12) + tq * Q_F)
    _smin = min(_smin, S_.min())
    Qt = U_ @ Vt_
    A_PATH.append(Qt.T @ A_OP @ Qt)
assert _smin > 1e-3, 'basis path degenerate'
assert np.abs(A_PATH[-1] - np.diag(np.diag(A_PATH[-1]))).max() < 1e-6, 'operator not diagonalised'
A_MAX = np.abs(A_PATH[-1]).max()

# ============================================================ GEOMETRY
def _edges(v):
    D = np.linalg.norm(v[:, None] - v[None], axis=2)
    m = D[D > 1e-6].min()
    return [(i, j) for i in range(len(v)) for j in range(i + 1, len(v)) if abs(D[i, j] - m) < 1e-4]


def _unit(v):
    return v / np.linalg.norm(v, axis=1)[:, None]


_cube = _unit(SOLIDS[0][0]); _tet = _unit(SOLIDS[1][0]); _oct = _unit(SOLIDS[2][0]); _ico = _unit(SOLIDS[3][0])
_ie = _edges(_ico)
_adj = {i: set() for i in range(12)}
for i, j in _ie:
    _adj[i].add(j); _adj[j].add(i)
_faces = [(i, j, k) for i in range(12) for j in _adj[i] if j > i for k in _adj[i] & _adj[j] if k > j]
_cent = np.array([(_ico[i] + _ico[j] + _ico[k]) / 3 for i, j, k in _faces])
IN_DOD = float(np.linalg.norm(_cent[0])); _dod = _unit(_cent)
IN_OCT = 1 / math.sqrt(3)                                   # midpoints of the tetrahedron's edges
IN_ICO = float(1 / np.abs(_ico[0]).sum())                   # golden-section points on the octahedron's edges
assert len(_faces) == 20 and len(_edges(_dod)) == 30
# each solid: vertices (unit), edges, inscribed scale, (in0,in1), (grow0,grow1), (out0,out1)
SOL = [(_cube, _edges(_cube), 1.0, (49.0, 50.0), None, (54.0, 55.2)),
       (_tet, _edges(_tet), 1.0, (52.4, 53.8), None, (58.0, 59.0)),
       (_oct, _edges(_oct), IN_OCT, (56.4, 57.8), (59.0, 60.6), (63.0, 64.0)),
       (_ico, _ie, IN_ICO, (61.4, 62.8), (64.0, 65.4), (67.4, 68.4)),
       (_dod, _edges(_dod), IN_DOD, (65.8, 67.2), (68.4, 69.6), (69.8, 71.0))]


def torus_geo(R, r):
    ph = np.linspace(0, 2 * math.pi, 73)
    mer = []
    for a in np.arange(12) * math.pi / 6 - math.pi / 2:
        for q in (1.0, 0.68, 0.38):
            mer.append(np.c_[(R + q * r * np.cos(ph)) * math.cos(a), (R + q * r * np.cos(ph)) * math.sin(a), q * r * np.sin(ph)])
    par = [np.c_[rad * np.cos(ph), rad * np.sin(ph), np.full(73, zz)] for rad, zz in ((R + r, 0.0), (R, r), (R, -r), (R - r, 0.0))]
    u = np.linspace(0, 6 * math.pi, 433)
    knots = []
    for off in (0.0, math.pi / 2, math.pi):
        ps = 4 / 3 * u + off
        knots.append(np.c_[(R + r * np.cos(ps)) * np.cos(u - math.pi / 2), (R + r * np.cos(ps)) * np.sin(u - math.pi / 2), r * np.sin(ps)])
    return mer, par, knots


TORUS = torus_geo(RING, 138)
TORUS9 = torus_geo(290, 44)
LAT = np.array([[i, j, k] for i in range(-3, 4) for j in range(-3, 4) for k in range(-3, 4) if (i, j, k) != (0, 0, 0)], float) * 2 * S3
STARS2 = []
for n_, sp in ((1500, 2.8), (850, 2.6), (400, 2.4)):
    STARS2.append(tolist((r2.random((n_, 2)) - 0.5) * np.array([W, H]) * sp))


# ---- the figure: an original back-view torso built from tapered volumes, lit, then stippled
def _cap(X, Y, a, b, ra, rb):
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    tt = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    d = np.hypot(X - (ax + tt * dx), Y - (ay + tt * dy))
    rr = ra + (rb - ra) * tt
    return np.sqrt(np.clip(rr * rr - d * d, 0, None))


FIG2_TIP = np.array([418.0, -258.0])
FIG2_DIR = np.array([0.876, -0.482])


def build_figure2():
    ox, oy, w, h = 320, 320, 800, 660
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    X -= ox; Y -= oy
    P_ = [((-36, 162), (36, 162), 54, 54), ((0, 150), (10, 62), 52, 50), ((10, 62), (26, -28), 62, 72),
          ((-58, -46), (108, -68), 40, 40), ((-62, -46), (-62, -46), 36, 36), ((112, -70), (112, -70), 36, 36),
          ((32, -78), (42, -118), 24, 21), ((48, -152), (48, -152), 43, 43),
          ((112, -70), (225, -150), 31, 24), ((225, -150), (340, -215), 23, 15), ((340, -215), (380, -237), 15, 12),
          ((380, -237), (418, -258), 7, 5), ((376, -228), (398, -226), 7, 5),
          ((-62, -46), (-150, 42), 31, 24), ((-150, 42), (-236, 96), 22, 14), ((-236, 96), (-272, 112), 15, 11),
          ((-38, 172), (-72, 320), 50, 42), ((38, 172), (62, 320), 50, 42)]
    hgt = np.zeros((h, w))
    for a, b, ra, rb in P_:
        hgt = np.maximum(hgt, _cap(X, Y, a, b, ra, rb))
    mask = hgt > 0
    hgt = ndimage.gaussian_filter(hgt, 2.2)
    # musculature: scapulae, lats, deltoids, spine groove, hair curls
    for (bx, by, br, bh) in ((-22, -22, 30, 9), (72, -40, 32, 9), (-34, 40, 34, 6), (58, 30, 34, 6), (-62, -50, 26, 7),
                             (112, -72, 26, 7), (-20, 150, 30, 5), (28, 150, 30, 5), (170, -112, 22, 5), (-104, -6, 22, 5)):
        hgt += bh * np.exp(-((X - bx) ** 2 + (Y - by) ** 2) / (2 * (br * 0.6) ** 2))
    sp = _cap(X, Y, (4, 150), (30, -70), 9, 7)
    hgt -= 1.1 * sp
    hair = ((X - 48) ** 2 + (Y + 156) ** 2 < 47 ** 2)
    hgt += hair * 4.5 * np.sin(X * 0.42 + np.sin(Y * 0.3) * 2.0) * np.sin(Y * 0.4 + X * 0.1)
    gy, gx = np.gradient(hgt)
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    lam = np.clip((gx * 0.5 + gy * 0.62) * nz * -1 + 0.6 * nz, 0, None)      # light from upper left
    fade = 1 - np.clip((Y - 215) / 110, 0, 1)
    dens = (0.05 + 0.95 * lam ** 2.2) * mask * fade
    dens /= dens.max()
    pts = []
    rr = np.random.default_rng(4)
    while len(pts) < 17000:
        x = rr.random(60000) * w; y = rr.random(60000) * h
        k = rr.random(60000) < dens[y.astype(int), x.astype(int)]
        pts += list(zip(x[k] - ox, y[k] - oy))
    pts = np.array(pts[:17000])
    edge = mask & ~ndimage.binary_erosion(mask, iterations=1)
    ey, ex = np.nonzero(edge)
    keep = rr.random(len(ex)) < 0.55 * fade[ey, ex]
    contour = np.c_[ex[keep] - ox, ey[keep] - oy].astype(float)
    al = (ndimage.gaussian_filter(mask.astype(float), 0.8) * fade * 255).astype(np.uint8)
    def img(col):
        f = al.astype(float) / 255
        arr = np.dstack([(col[0] * f), (col[1] * f), (col[2] * f), al]).astype(np.uint8)
        return skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    return pts, contour, img((19, 26, 31)), img((0, 0, 0)), (ox, oy)


_fp, _fc, FIG2_PAPER, FIG2_BLACK, FIG2_O = build_figure2()
FIG2_STIP = [tolist(_fp[i::4]) for i in range(4)]
FIG2_EDGE = tolist(_fc)


def build_fiber2():
    r = np.random.default_rng(8)
    f = ndimage.gaussian_filter(r.normal(0, 1, (H, W)), (0.5, 7)); f /= f.std()
    g = ndimage.gaussian_filter(r.normal(0, 1, (H, W)), (5, 0.5)); g /= g.std()
    f = np.clip((f + 0.5 * g - 0.9) * 0.45, 0, 1)
    arr = np.dstack([(150 * f), (200 * f), (205 * f), f * 255]).astype(np.uint8)
    return skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)


FIBER2 = build_fiber2()


# ============================================================ DRAW
def eng_ring(c, r, a, lw=1.0, n=240, gap=6.0):
    """engraved double ring with radial hatching between the two lines"""
    circ(c, 0, 0, r, GOLD, a * 0.8, 1.3 * lw)
    circ(c, 0, 0, r + gap, GOLD, a * 0.3, 1.0 * lw)
    ticks(c, r, n, gap, GOLD, a * 0.22, 1.0 * lw, 20, gap + 5)


def draw_hyper2(c, t, a, d=1500.0, scale=1.0, tt=None):
    if tt is None:
        e2, e3, e4, a4 = st_hyper(t); R = spin(t)
    else:
        e2 = e3 = e4 = 1.0; a4 = tt * 0.35; R = rotm(0.5, tt * 0.22)
    v = HV * np.array([1, e2, e3, e4])
    x, w = v[:, 0].copy(), v[:, 3].copy()
    ca, sa = math.cos(a4), math.sin(a4)
    v[:, 0] = x * ca - w * sa; v[:, 3] = x * sa + w * ca
    s4 = 3.4 / (3.4 - v[:, 3])
    p2, z = proj((v[:, :3] * s4[:, None] * S3 * scale) @ R.T, d)
    cols = [GOLD, CYAN, CYAN, SILVER]; es = [1, e2, e3, e4]
    for i, j, k in HE:
        if es[k] < 0.01:
            continue
        zz = (z[i] + z[j]) / 2
        seg(c, p2[i], p2[j], cols[k], a * (0.42 + 0.5 * np.clip(zz / (360 * scale) + 0.5, 0, 1)), 1.2)
    dots(c, tolist(p2), WHITE, a * 0.9, 4.2)


def draw_solid2(c, V, E, R, rad, grow, a, d=1500.0, dota=1.0, col=CYAN):
    p2, z = proj((V * rad) @ R.T, d)
    for i, j in E:
        m = (p2[i] + p2[j]) / 2
        aa = a * (0.3 + 0.7 * np.clip((z[i] + z[j]) / (4 * rad) + 0.5, 0, 1))
        if grow >= 0.999:
            seg(c, p2[i], p2[j], col, aa, 1.2)
        else:
            seg(c, p2[i], p2[i] + (m - p2[i]) * grow, col, aa, 1.2); seg(c, p2[j], p2[j] + (m - p2[j]) * grow, col, aa, 1.2)
    dots(c, tolist(p2), WHITE, a * dota, max(2.4, 3.8 * min(1, rad / 200)))


def draw_torus2(c, Rm, a, geo, mer_f=1.0, par_a=1.0, knot_f=1.0, zdepth=470.0, d=1500.0, lw=1.0):
    mer, par, knots = geo
    def run(cv, col, aa, step=12, split=False):
        p2, z = proj(cv @ Rm.T, d)
        for i in range(0, len(p2) - 1, step):
            mid = min(i + step // 2, len(z) - 1)
            cc = col
            if split:
                cc = SILVER if cv[mid, 2] > 0 else GOLD
            line(c, p2[i:i + step + 1], cc, aa * (0.25 + 0.75 * np.clip(z[mid] / zdepth + 0.5, 0, 1)), 1.1 * lw)
    for k, cv in enumerate(mer):
        f = min(1.0, max(0.0, mer_f * 12 - k // 3))
        if f > 0:
            run(cv[:max(2, int(73 * f))], SILVER, a * (0.6, 0.45, 0.35)[k % 3], 6, True)
    if par_a > 0:
        for q, cv in enumerate(par):
            run(cv, (SILVER, SILVER, GOLD, SILVER)[q], a * 0.4 * par_a)
    if knot_f > 0:
        n = max(2, int(433 * knot_f))
        run(knots[0][:n], WHITE, a * 0.8)
        run(knots[1][:n], WHITE, a * 0.28); run(knots[2][:n], WHITE, a * 0.28)


def draw_section2(cB, cL, k, a, lw=1.0, paper=0.0, small=False):
    """paper = opacity of the cut-paper card, independent of the drawing on it"""
    if a <= 0.004:
        return
    ppath = N.SECTIONS[k]['paper_path']
    if paper > 0:
        pa = a * paper
        sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(190 * pa)))
        sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
        cB.save(); cB.translate(12, 16); cB.drawPath(ppath, sh); cB.restore()
        cB.drawPath(ppath, skia.Paint(AntiAlias=True, Color=skia.Color(13, 40, 46, int(255 * pa))))
        cL.drawPath(ppath, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(235 * pa))))
        cL.drawPath(ppath, P(CHALK, pa * 0.22, 1.0 * lw))
    N.draw_section(cB, cL, k, a, lw=lw, paper=False)


def draw_figure2(cB, cL, a, reveal=1.0, lw=1.0, paper=True, sub=4):
    if a <= 0.004:
        return
    ox, oy = FIG2_O
    if paper:
        sp = skia.Paint(); sp.setAlphaf(a)
        sp.setImageFilter(skia.ImageFilters.DropShadow(12, 18, 12, 12, skia.Color(0, 0, 0, 210)))
        cB.drawImage(FIG2_PAPER, -ox, -oy, LIN, sp)
        kp = skia.Paint(); kp.setAlphaf(min(1, a * 0.95))
        cL.drawImage(FIG2_BLACK, -ox, -oy, LIN, kp)
    for i in range(sub):
        dots(cL, FIG2_STIP[i], (234, 233, 226), a * 0.62 * ss(i * 0.2, i * 0.2 + 0.4, reveal), 1.6 * lw)
    dots(cL, FIG2_EDGE, (226, 230, 232), a * 0.42, 1.2 * lw)


def titles(c, t):
    c.drawRect(skia.Rect.MakeLTRB(44, 44, W - 44, H - 44), P(SILVER, 0.07, 1.0))
    for k, (num, name) in enumerate(PLATES):
        a = win(t, TS[k] + ((5.6 if ANNOTATE else 1.5) if k == 0 else 0.7), TS[k] + ((10.6 if ANNOTATE else 9.0) if k == 0 else 5.2), 1.4, 1.6)
        if a <= 0:
            continue
        text(c, 'FIGURA ' + num, 84, H - 104, TF_SERIF, 24, SILVER, a * 0.8, sp=8)
        text(c, name, 85, H - 76, TF_SERIF, 15, GOLD, a * 0.78, sp=6)
        if k == 0:
            text(c, 'NOUS', CX, 104, TF_SERIF, 24, SILVER, win(t, 5.2 if ANNOTATE else 3, 10.6 if ANNOTATE else 10, 2, 2) * 0.8, sp=16, align='c')


VIOLET = (150, 120, 235)
VEF = [(8, 12, 6), (4, 6, 4), (6, 12, 8), (12, 30, 20), (20, 30, 12)]
EIG = np.diag(A_PATH[-1])


def mono(c, s_, x, y, col, a, size=15, align='l'):
    text(c, s_, x, y, TF_MONO, size * 1.2, col, a * 0.85, align=align)


def eqn(c, parts, x, y, size, col, a, align='l'):
    rich(c, parts, x, y, size, col, a * 0.9, align=align)


def leader(c, p, q, a):
    seg(c, p, q, SILVER, a * 0.28, 1.0)
    circ(c, q[0], q[1], 2.2, SILVER, a * 0.5, fill=True)


def hyper_p2(t):
    e2, e3, e4, a4 = st_hyper(t)
    v = HV * np.array([1, e2, e3, e4])
    x, w = v[:, 0].copy(), v[:, 3].copy()
    v[:, 0] = x * math.cos(a4) - w * math.sin(a4); v[:, 3] = x * math.sin(a4) + w * math.cos(a4)
    s4 = 3.4 / (3.4 - v[:, 3])
    D3 = lerp(1500.0, 1300.0, ss(32, 48, t))
    return proj((v[:, :3] * s4[:, None] * S3) @ spin(t).T, D3)[0] * (1 + 0.10 * ss(30, 50, t))


def annotate(c, t):
    """Second NOUS only. Each mark is attached to the thing it names, arrives when the relation is visible, and leaves."""
    c.save(); c.translate(CX, CY)
    # I  the origin acquires a coordinate
    a = win(t, 6.4, 11.6, 1.2, 1.0)
    if a > 0:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            seg(c, (dx * 16, dy * 16), (dx * 44, dy * 44), SILVER, a * 0.4, 1.0)
        mono(c, '(0, 0)', 22, 34, SILVER, a)
    # II the dyad: states, the exchange R, its square, its two sectors, the diagonal form
    if 12 < t < 31:
        d, th = st_dyad(t)
        p0 = np.array([-d * math.cos(th), -d * math.sin(th)]); p1 = -p0
        a = win(t, 15.0, 30.2, 1.0, 0.6)
        for p, lab in ((p0, '0'), (p1, '1')):
            n_ = p / (np.hypot(*p) + 1e-9)
            mono(c, lab, p[0] + n_[0] * 34, p[1] + n_[1] * 34 + 5, SILVER, a, 16, 'c')
        ar = max(win(t, 17.6, 21.2, 0.5, 0.7), win(t, 22.1, 25.6, 0.5, 0.6), win(t, 26.4, 29.6, 0.5, 0.5))
        text(c, 'R', -S3 - 62, -S3 * 0.55, TF_SERIF, 34, VIOLET, ar * 0.95)
        a = win(t, 20.6, 30.2, 0.8, 0.6)
        mono(c, '+1', 44, -38, GOLD, a); mono(c, '−1', p1[0] * 0.5 - 26, p1[1] * 0.5 + (34 if abs(p1[1]) < 90 else 0), CYAN, a * (1 - min(1, abs(math.sin(th)) * 2.5)))
        eqn(c, [('R', 'n'), ('2', 's'), (' = I', 'n')], S3 + 70, -S3 * 0.55, 34, WHITE, win(t, 25.0, 30.0, 0.7, 0.8))
        eqn(c, [('HRH', 'i'), (' −1', 's'), (' = diag(1, −1)', 'n')], W / 2 - 84, H / 2 - 82, 30, WHITE, win(t, 27.2, 30.3, 0.8, 0.6), 'r')
    # III number: each duplication is a product with one more two-valued coordinate
    if 30 < t < 50:
        p2 = hyper_p2(t)
        for k, (t0, t1) in enumerate(((31.0, 34.5), (35.5, 39.0), (40.0, 43.5)), start=1):
            a = win(t, t0 + 0.6, t1 + 1.4, 0.6, 0.8)
            if a > 0:
                m = (p2[0] + p2[1 << k]) / 2
                mono(c, '× {0,1}', m[0] - 18, m[1] + 5, (CYAN, CYAN, SILVER)[k - 1], a, 14, 'r')
        j = int(np.argmax(p2[:, 0] - p2[:, 1]))
        for (t0, t1), parts in (((30.6, 31.6), [('2', 'n')]), ((34.4, 37.2), [('2 × 2 = 4', 'n')]), ((38.9, 41.6), [('2', 'n'), ('3', 's'), (' = 8', 'n')]),
                               ((43.4, 48.2), [('2', 'n'), ('4', 's'), (' = 16', 'n')])):
            a = win(t, t0, t1, 0.6, 0.7)
            if a > 0:
                q = p2[j] + (70, -56)
                leader(c, q + (-8, 4), p2[j] + (8, -8), a)
                eqn(c, parts, q[0], q[1], 28, WHITE, a)
    # IV form: the counts change, their alternating sum does not
    if 50.5 < t < 70.6:
        k = 0
        for q, tk in enumerate((53.1, 57.1, 62.1, 66.5)):
            if t >= tk:
                k = q + 1
        tks = (50.9, 53.1, 57.1, 62.1, 66.5, 99)
        fl = min(1.0, (t - tks[k]) / 0.5) * (1 - ss(tks[k + 1] - 0.4, tks[k + 1], t)) if k < 5 else 1
        a = win(t, 51.2, 70.2, 0.8, 0.8)
        V, E, F = VEF[k]
        x0, y0 = RING + 58, -44
        leader(c, (x0 - 10, y0 + 22), (RING + 8, y0 + 22), a)
        for i, (lab, val) in enumerate((('V', V), ('E', E), ('F', F))):
            mono(c, lab, x0, y0 + i * 25, SILVER, a, 16); mono(c, '%2d' % val, x0 + 26, y0 + i * 25, CYAN, a * fl, 16)
        a2 = a * ss(56.4, 57.8, t)
        eqn(c, [('V', 'i'), (' − ', 'n'), ('E', 'i'), (' + ', 'n'), ('F', 'i'), (' = ', 'n')], x0, y0 + 96, 28, WHITE, a2)
        eqn(c, [('2', 'n')], x0 + 132, y0 + 96, 28, GOLD, a2)
        mono(c, '%d − %d + %d' % (V, E, F), x0, y0 + 124, SILVER, a2 * fl, 13)
    # V cosmos: two remainders of one counter; the pair names the node. Then the product of two circles.
    if T_STEP0 - 0.5 < t < 90:
        n, s, settled, fr = st_counter(t)
        tilt = 1.08 * ss(76.5, 84, t) * (1 - ss(87.6, 90.6, t))
        Rt = rotm(tilt, 0, 0.05 * max(0, t - 76) * (1 - ss(87.6, 90.6, t)))
        a = win(t, T_STEP0 + 0.2, 87.4, 0.8, 1.0)
        if a > 0:
            kk = crt(n)
            ang = kk * math.pi / 6 - math.pi / 2
            p = proj(np.array([[RING * math.cos(ang), RING * math.sin(ang), 0.0]]) @ Rt.T)[0][0]
            o = p / (np.hypot(*p) + 1e-9)
            sa_ = a * ss(0.45, 0.95, fr)
            mono(c, 'k = %d' % kk, p[0] + o[0] * 44, p[1] + o[1] * 44 + 5, GOLD, sa_, 16, 'c')
            x0, y0 = -RING - 250, -30
            mono(c, 'k mod 4 = %d' % (n % 4), x0, y0, CYAN, a, 15); mono(c, '△', x0 - 26, y0, CYAN, a, 15)
            mono(c, 'k mod 3 = %d' % ((-n) % 3), x0, y0 + 26, CYAN, a, 15); mono(c, '□', x0 - 26, y0 + 26, CYAN, a, 15)
        eqn(c, [('12 = 4 × 3', 'n')], W / 2 - 84, H / 2 - 82, 30, WHITE, win(t, 86.8, 89.9, 0.8, 0.8), 'r')
        a = win(t, 82.0, 86.6, 1.0, 0.8)
        eqn(c, [('S', 'i'), ('1', 's'), (' × ', 'n'), ('S', 'i'), ('1', 's')], RING + 175, -150, 30, WHITE, a)
        mono(c, 'ring angle · tube angle', RING + 175, -122, SILVER, a, 13)
    # VI change of basis: the operator, its conjugate, the independent modes and their values; what the saving costs
    if 91 < t < 105:
        a = win(t, 94.2, 95.9, 0.7, 0.5)
        eqn(c, [('A', 'i')], -390, -310, 34, WHITE, a); mono(c, '12 × 12 couplings', -356, -314, SILVER, a, 13)
        a = win(t, 95.7, 98.6, 0.4, 0.5)
        eqn(c, [('Q', 'i'), ('T', 's'), ('AQ', 'i')], -390, -310, 34, WHITE, a); mono(c, 'the same operator, basis turning', -292, -314, SILVER, a, 13)
        a = win(t, 98.4, 103.4, 0.6, 0.8)
        eqn(c, [('Q', 'i'), ('T', 's'), ('AQ', 'i'), (' = diag(λ)', 'n')], -390, -310, 34, WHITE, a * (1 - 0.0))
        yy = (np.arange(12) - 5.5) * 50.0
        for i in range(12):
            mono(c, ('%+.2f' % EIG[i]).replace('-', '−'), 408, yy[i] + 5, GOLD if EIG[i] >= 0 else SILVER, a * 0.9, 12)
        mono(c, 'to apply: 144 → 12', -390, 322, GOLD, a, 14); mono(c, 'to change basis: paid once', -390, 344, SILVER, a, 14)
        pa = win(t, 99.2, 104.4, 0.8, 0.7)
        mono(c, 'ω', -70, -372, GOLD, pa, 15, 'c'); mono(c, '3ω/2', 70, -372, CYAN, pa, 15, 'c')
        u, p_, m_ = st_pend(t)
        for sx, ang, lab in ((-150, (p_ + m_) * 0.62, 'p + m'), (150, (p_ - m_) * 0.62, 'p − m')):
            mono(c, lab, sx + 400 * math.sin(ang), -265 + 400 * math.cos(ang) - 24, SILVER, pa, 13, 'c')
    # VII matter: the curve's law; the angle, the two vectors, what cancels and what remains
    if 109 < t < 120.6:
        a = win(t, 110.0, 113.2, 0.8, 0.8)
        eqn(c, [('r = a e', 'i'), ('bθ', 's')], 250, -250, 30, CHALK, a)
        th = st_water(t)
        a = win(t, 113.8, 120.0, 0.8, 0.8)
        mono(c, ('%.1f°' % math.degrees(th)), 0, 98, CHALK, a, 15, 'c')
        Lv = 120.0
        v1 = np.array([math.sin(th / 2), -math.cos(th / 2)]) * Lv
        T0 = np.array([0.0, 300.0])
        mono(c, 'p₁', T0[0] + v1[0] * 0.5 + 14, T0[1] + v1[1] * 0.5 + 16, CYAN, a, 14)
        mono(c, 'p₂', T0[0] + v1[0] * 0.5 + 14, T0[1] + 2 * v1[1] - v1[1] * 0.5 - 6, CYAN, a, 14)
        a2 = a * ss(116.4, 117.6, t)
        eqn(c, [('2', 'n'), ('p', 'i'), (' cos(', 'n'), ('θ', 'i'), ('/2)', 'n')], -24, 300 + v1[1] + 6, 26, GOLD, a2, 'r')
        mono(c, ('= %.3f p' % (2 * math.cos(th / 2))), -24, 300 + v1[1] + 32, GOLD, a2, 13, 'r')
        mono(c, 'sideways: +p sin(θ/2) − p sin(θ/2) = 0', 150, 300 + v1[1] + 6, CYAN, a2 * 0.9, 13)
    # VIII the observer: state, observation, representation, action, and the loop they close
    a = win(t, 127.6, 134.8, 1.4, 1.2)
    if a > 0:
        tip = -48.0 * FIG2_DIR
        head = tip - FIG2_TIP + (48, -152)
        card = np.array([470.0, -200.0])
        def arc(p, q, bend, lab, lx=0, ly=0):
            p = np.array(p, float); q = np.array(q, float); m = (p + q) / 2
            nrm = np.array([-(q - p)[1], (q - p)[0]]); nrm /= np.hypot(*nrm)
            ctl = m + nrm * bend
            path = skia.Path(); path.moveTo(*p); path.quadTo(ctl[0], ctl[1], q[0], q[1])
            pt = P(SILVER, a * 0.5, 1.1); pt.setPathEffect(skia.DashPathEffect.Make([5, 6], 0)); c.drawPath(path, pt)
            dq = q - ctl; dq /= np.hypot(*dq); nq = np.array([-dq[1], dq[0]])
            seg(c, q, q - dq * 11 + nq * 5, SILVER, a * 0.6, 1.1); seg(c, q, q - dq * 11 - nq * 5, SILVER, a * 0.6, 1.1)
            lm = 0.25 * p + 0.5 * ctl + 0.25 * q
            mono(c, lab, lm[0] + lx, lm[1] + ly, SILVER, a, 14, 'c')
        arc((44, -34), card, -70, 'observe', 0, -14)
        arc(card + (-170, 120), head + (30, -56), 250, 'represent', 0, -14)
        arc(head + (110, 30), tip + (-26, 34), 40, 'act', 0, 24)
        mono(c, 's', 16, -20, WHITE, a, 16)
        mono(c, 'state', 34, 36, SILVER, a * 0.8, 12)
        eqn(c, [('s', 'i'), ('(t+1) = ', 'n'), ('F', 'i'), ('(', 'n'), ('s', 'i'), ('(t))', 'n')], W / 2 - 84, H / 2 - 82, 30, WHITE, win(t, 130.6, 134.8, 1.0, 1.0), 'r')
        mono(c, 'the observer is inside s', W / 2 - 84, H / 2 - 54, SILVER, win(t, 131.6, 134.8, 1.0, 1.0), 13, 'r')
    # IX return: each ring recovers its signature; they resolve, and are withdrawn before the forms are
    a = win(t, 141.2, 145.4, 1.2, 1.0)
    if a > 0:
        x0 = 560
        rows = ((112, [('2', 'n'), ('4', 's')], -250), (232, [('V', 'i'), (' − ', 'n'), ('E', 'i'), (' + ', 'n'), ('F', 'i'), (' = 2', 'n')], -180),
                (348, [('Z', 'n'), ('4', 'b'), (' × ', 'n'), ('Z', 'n'), ('3', 'b')], -110), (468, [('s', 'i'), (' ↦ ', 'n'), ('F', 'i'), ('(', 'n'), ('s', 'i'), (')', 'n')], -40))
        for q, (rr, parts, y) in enumerate(rows):
            aa = a * ss(141.2 + 0.45 * q, 142.2 + 0.45 * q, t)
            xr = math.sqrt(max(rr * rr - y * y, 0))
            leader(c, (x0 - 10, y - 8), (xr, y - 8 if rr > abs(y) else y), aa)
            eqn(c, parts, x0, y, 26, WHITE, aa)
        aa = a * ss(143.0, 144.0, t)
        leader(c, (x0 - 10, 22), (10, 2), aa)
        eqn(c, [('R', 'n'), ('2', 's'), (' = I', 'n')], x0, 30, 26, GOLD, aa)
    c.restore()


def teal_amount(t):
    return 0.22 + 0.78 * ss(105, 109, t) * (1 - 0.62 * ss(119.5, 123, t)) * (1 - ss(135, 140, t))


def render(t, grain=None):
    cL = surfL.getCanvas(); cB = surfB.getCanvas()
    cL.resetMatrix(); cB.resetMatrix()
    cL.clear(skia.ColorBLACK)
    te = teal_amount(t)
    c0 = (lerp(7, 9, te), lerp(13, 62, te), lerp(15, 72, te)); c1 = (lerp(2, 3, te), lerp(4, 24, te), lerp(5, 30, te))
    bp = skia.Paint()
    bp.setShader(skia.GradientShader.MakeRadial(skia.Point(CX, CY), 1150,
                 [skia.Color(int(c0[0]), int(c0[1]), int(c0[2])), skia.Color(int(c1[0]), int(c1[1]), int(c1[2]))]))
    cB.drawPaint(bp)
    fp = skia.Paint(); fp.setAlphaf((0.05 + 0.04 * te) * ss(4, 14, t)); fp.setBlendMode(skia.BlendMode.kPlus)
    cB.drawImage(FIBER2, 0, 0, LIN, fp)
    cL.translate(CX, CY); cB.translate(CX, CY)
    c = cL
    glob = ss(0.5, 4, t) * (1 - ss(149.0, 149.9, t))

    # ---- CAMERA: one continuous slow advance through the dust; withdrawal in IX; a surge through the torus
    sa = ss(2, 12, t) * (1 - ss(146.5, 149, t))
    adv = 0.0042 * min(t, 135.0) - 0.16 * ss(135, 143, t) + 0.5 * ss(104.8, 108.5, t) * (1 - ss(108.5, 113, t))
    for pl, par, al, sz in zip(STARS2, (0.3, 0.6, 1.0), (0.3, 0.42, 0.58), (1.1, 1.5, 2.0)):
        c.save()
        s_ = 0.5 * math.exp(adv * par * 1.6)
        c.scale(s_, s_); c.rotate(t * 0.04 * par)
        dots(c, pl, SILVER, sa * al * (1 - 0.45 * te), sz / s_)
        c.restore()

    # ---- II the dyad: exchange (the pair), preservation (gold midpoint), reversal (cyan arrow)
    a2 = win(t, 12.3, 30.6, 1.0, 0.7)
    if a2 > 0:
        d, th = st_dyad(t)
        p0 = np.array([-d * math.cos(th), -d * math.sin(th)]); p1 = -p0
        ml = P(SILVER, a2 * 0.3, 1.0); ml.setPathEffect(skia.DashPathEffect.Make([3, 9], 0))
        c.drawLine(0, -430, 0, 430, ml)
        la = a2 * ss(14.5, 16.5, t)
        c.drawCircle(0, 0, d, P(SILVER, la * 0.14, 1.0))
        ticks(c, d, 72, 4, SILVER, la * 0.12)
        arrow(c, p0 * 0.86, p1 * 0.86, CYAN, la * 0.8, 1.3, 13)
        circ(c, 0, 0, 22 + 3 * math.sin(t * 1.3), GOLD, la * 0.9, 1.4)
        circ(c, 0, 0, 34, GOLD, la * 0.25, 1.0)
        seg(c, (0, -64), (0, -34), GOLD, la * 0.7, 1.2); seg(c, (0, 34), (0, 64), GOLD, la * 0.7, 1.2)
        circ(c, p0[0], p0[1], 6.2, WHITE, a2, 1.8)                      # one state hollow
        circ(c, p1[0], p1[1], 5.4, WHITE, a2, fill=True)                # the other filled
        circ(c, p0[0], p0[1], 14, SILVER, la * 0.45, 1.0); circ(c, p1[0], p1[1], 14, SILVER, la * 0.45, 1.0)

    # ---- III number: recursive duplication 2 -> 4 -> 8 -> 16, camera advancing through the lattice
    D3 = lerp(1500.0, 1300.0, ss(32, 48, t))
    a3 = win(t, 29.8, 51.0, 0.8, 0.8)
    if a3 > 0:
        z3 = 1 + 0.10 * ss(30, 50, t)
        la3 = win(t, 35.5, 52.5, 4.0, 2.5)
        if la3 > 0:
            p3 = LAT @ spin(t).T
            p2, z = proj(p3 * z3, D3)
            for lo, hi, al, sz in ((-9e9, -500, 0.3, 2.2), (-500, -100, 0.48, 2.9), (-100, 150, 0.5, 3.3), (150, 260, 0.34, 3.5),
                                   (260, 360, 0.2, 3.7), (360, 450, 0.08, 3.8)):
                m = (p3[:, 2] >= lo) & (p3[:, 2] < hi)
                dots(c, tolist(p2[m]), CYAN, la3 * al, sz)
        c.save(); c.scale(z3, z3)
        draw_hyper2(c, t, a3, D3)
        c.restore()

    # ---- IV form: each solid constructed on the one before it, inside one preserved circle
    R = spin(t)
    for V, E, ins, (i0, i1), grow, (o0, o1) in SOL:
        al = ss(i0, i1, t) * (1 - ss(o0, o1, t))
        if V is _cube:
            al = ss(50.0, 51.0, t) * (1 - ss(o0, o1, t))
        if al <= 0.003:
            continue
        sc = ins + (1 - ins) * (ss(grow[0], grow[1], t) if grow else 1.0)
        g = 1.0 if V is _cube else ss(i0 + 0.3, i1 + 0.5, t)
        draw_solid2(c, V, E, R, RING * sc, 0.02 + 0.98 * g, al, D3, dota=ss(i0, i0 + 0.7, t) if V is not _cube else 1.0)
    ac = ss(50.5, 53, t) * (1 - ss(70.0, 71.6, t))
    if ac > 0:
        eng_ring(c, RING, ac)

    # ---- V cosmos: ring of twelve, two cycles driven by one counter, torus from two circular coordinates
    tilt = 1.08 * ss(76.5, 84, t) * (1 - ss(87.6, 90.6, t))
    Rt = rotm(tilt, 0, 0.05 * max(0, t - 76) * (1 - ss(87.6, 90.6, t)) + 0.05 * 11.6 * ss(87.6, 90.6, t) * 0)
    th12 = np.arange(12) * math.pi / 6 - math.pi / 2
    def P3(ang, rad):
        ang = np.atleast_1d(ang)
        return proj(np.c_[rad * np.cos(ang), rad * np.sin(ang), np.zeros_like(ang)] @ Rt.T)[0]
    a5 = ss(69.6, 71.2, t) * (1 - ss(89.8, 92.2, t))
    if a5 > 0:
        cth = np.linspace(0, 2 * math.pi, 145)
        line(c, P3(cth, RING), GOLD, a5 * 0.8, 1.3)
        line(c, P3(cth, RING + 6), GOLD, a5 * 0.3, 1.0)
        n, s, settled, fr = st_counter(t)
        ia = a5 * ss(70.4, 72.4, t)
        z0 = P3(0.0, 0.0)[0]
        nodes = P3(th12, RING)
        for p in nodes:
            seg(c, z0, p, SILVER, ia * 0.14, 1.0)
            circ(c, p[0], p[1], 9, SILVER, ia * 0.45, 1.0)
        for p in P3(th12 + math.pi / 12, RING):
            seg(c, z0 + (p - z0) * 0.5, p, SILVER, ia * 0.07, 1.0)
        tri = P3(np.arange(4) * 2 * math.pi / 3 - math.pi / 2 + s * math.pi / 6, RING)
        sq = P3(np.arange(5) * math.pi / 2 - math.pi / 2 - s * math.pi / 6, RING)
        line(c, tri, CYAN, ia * 0.85, 1.3); line(c, sq, CYAN, ia * 0.6, 1.3)
        if t > T_STEP0 - 0.6:
            arrive = ss(0.45, 0.95, fr)
            vis = sorted({crt(m) for m in range(0, n)})
            if vis:
                dots(c, tolist(nodes[vis]), GOLD, ia, 9.0)
            k = crt(n)
            dots(c, tolist(nodes[[k]]), GOLD, ia * arrive, 9.0)
            circ(c, nodes[k][0], nodes[k][1], 13, GOLD, ia * 0.9 * arrive, 1.4)
            if n > 0 and fr < 1.0:
                kp = crt(n - 1)
                circ(c, nodes[kp][0], nodes[kp][1], 13, GOLD, ia * 0.9 * (1 - ss(0.0, 0.5, fr)), 1.4)
                g = ss(0.05, 0.7, fr)
                seg(c, nodes[kp], nodes[kp] + (nodes[k] - nodes[kp]) * g, GOLD, ia * 0.5 * (1 - ss(0.75, 1.0, fr)), 1.1)
    ta = ss(75.5, 78, t) * (1 - ss(87.4, 90.2, t))
    if ta > 0:
        draw_torus2(c, Rt, ta, TORUS, mer_f=ss(75.5, 81, t), par_a=ss(77.5, 82, t), knot_f=min(1.0, max(0.0, (t - 78) / 8.2)))

    # ---- VI change of basis: a defined operator, conjugated by a rotation of the basis until diagonal
    if 69.8 <= t < 106:
        an = ss(69.8, 71.5, t) * (1 - ss(103.6, 105.0, t))
        yy = (np.arange(12) - 5.5) * 50.0
        un = ss(90.2, 92.4, t)                       # unroll: ring -> straight column, order kept
        sp = ss(92.2, 93.8, t)                       # the column doubles: inputs to the left, outputs to the right
        if un <= 0:
            col = P3(th12, RING)
        else:
            a_ = np.arange(12) - 5.5
            Ls = lerp(RING * math.pi / 6, 50.0, un)
            kap = max(1e-6, (1 - un)) / RING * (RING * math.pi / 6) / Ls * lerp(1.0, 1.0, un)
            al_ = math.radians(lerp(165.0, 90.0, un))
            T_ = np.array([math.cos(al_), math.sin(al_)]); N_ = np.array([-T_[1], T_[0]])
            M_ = np.array([RING * math.sin(math.radians(165.0)), -RING * math.cos(math.radians(165.0))]) * (1 - un)
            sv = a_ * Ls
            col = M_[None] + np.outer(np.sin(kap * sv) / kap, T_) + np.outer((1 - np.cos(kap * sv)) / kap, N_)
        nl = col + np.array([-390.0 * sp, 0.0]); nr = col + np.array([390.0 * sp, 0.0])
        mv = sp
        dim = 1 - 0.65 * ss(98, 99.5, t)
        dots(c, tolist(nl), WHITE, an * dim, 6.0)
        if mv > 0:
            dots(c, tolist(nr), WHITE, an * dim, 6.0)
        ta_ = ss(93.0, 94.6, t) * an
        if ta_ > 0:
            tau = ss(95.6, 98.4, t)
            A = A_PATH[int(round(tau * 80))]
            draw_on = ss(93.0, 95.4, t)
            for i in range(12):
                for j in range(12):
                    wgt = abs(A[i, j]) / A_MAX
                    if wgt < 0.015:
                        continue
                    path = skia.Path(); path.moveTo(-390, yy[j]); path.cubicTo(-120, yy[j], 120, yy[i], 390, yy[i])
                    if i == j:
                        base = GOLD if A[i, i] >= 0 else SILVER
                        col = tuple(lerp(CYAN[q], base[q], tau) for q in range(3))
                        p = P(col, ta_ * min(1.0, 0.3 + 0.9 * wgt + 0.35 * (1 - tau)) * dim, 1.1 + 1.3 * wgt * tau)
                    else:
                        p = P(CYAN, ta_ * min(0.8, 2.6 * wgt), 1.1)
                    if draw_on < 1:
                        p.setPathEffect(skia.DashPathEffect.Make([900 * draw_on + 0.1, 2000], 0))
                    c.drawPath(path, p)
        # coupled pendulums: displacements are the sum and difference of two mode phasors (2 : 3)
        pa = win(t, 98.3, 104.9, 1.2, 0.9)
        if pa > 0:
            def angs(tt):
                u, p, m = st_pend(tt)
                return (p + m) * 0.62, (p - m) * 0.62
            u, pm, mm = st_pend(t)
            Lr = 400.0; py = -265.0
            seg(c, (-330, py), (330, py), SILVER, pa * 0.5, 1.1)
            a_, b_ = angs(t)
            bobs = []
            for sx, ang, col in ((-150, a_, CYAN), (150, b_, GOLD)):
                bob = np.array([sx + Lr * math.sin(ang), py + Lr * math.cos(ang)]); bobs.append(bob)
                seg(c, (sx, py), bob, SILVER, pa * 0.7, 1.1)
                seg(c, (sx, py), (sx, py + Lr + 30), SILVER, pa * 0.12, 1.0)
                circ(c, bob[0], bob[1], 11, WHITE, pa * 0.9, 1.3); circ(c, bob[0], bob[1], 3.4, WHITE, pa, fill=True)
                circ(c, sx, py, 3.2, SILVER, pa * 0.8, fill=True)
                tr = []
                for q in range(70):
                    tau_ = q * 0.045
                    if t - tau_ < 99.0 and q > 1:
                        break
                    g = angs(t - tau_)[0 if sx < 0 else 1]
                    tr.append((sx + Lr * math.sin(g), py + Lr * math.cos(g) + 26 + tau_ * 46))
                tr = np.array(tr)
                for q in range(0, max(0, len(tr) - 2), 6):
                    line(c, tr[q:q + 7], col, pa * 0.75 * (1 - q / 70), 1.3)
            # coupling between the bobs
            b0, b1 = bobs
            v = b1 - b0; nrm = np.array([-v[1], v[0]]) / (np.hypot(*v) + 1e-9)
            zz = [b0 + v * 0.06] + [b0 + v * (0.1 + 0.8 * q / 16) + nrm * (7 if q % 2 else -7) for q in range(17)] + [b1 - v * 0.06]
            line(c, np.array(zz), SILVER, pa * 0.4, 1.0)
            # the two mode phasors
            for cx_, ph, col in ((-70, 2 * math.pi * u, GOLD), (70, 3 * math.pi * u, CYAN)):
                cy_ = py - 62
                circ(c, cx_, cy_, 26, col, pa * 0.55, 1.1)
                tip = (cx_ + 26 * math.sin(ph), cy_ - 26 * math.cos(ph))
                seg(c, (cx_, cy_), tip, col, pa * 0.9, 1.3); circ(c, tip[0], tip[1], 3, col, pa, fill=True)
                seg(c, (cx_ - 26, cy_ + 34), (cx_ + 26, cy_ + 34), col, pa * 0.25, 1.0)
                circ(c, cx_ + 26 * math.cos(ph), cy_ + 34, 2.6, col, pa, fill=True)

    # ---- passage: the twelve parallel strands close into the torus (a flat torus rolled up); the camera goes through its core
    pt = ss(103.6, 105.2, t) * (1 - ss(107.6, 109.0, t))
    if pt > 0:
        sc = math.exp(1.05 * max(0.0, t - 105.2))
        c.save(); c.scale(sc, sc)
        draw_torus2(c, rotm(0, 0, 0.12 * (t - 104)), pt, TORUS, zdepth=300.0, lw=1 / sc)
        c.restore()

    # ---- VII matter
    a7 = win(t, 106.4, 121.0, 1.2, 1.0)
    if a7 > 0:
        f = ss(107.6, 114.2, t)
        dimw = 1 - 0.55 * ss(113, 115, t)
        fo = 1 - ss(119.6, 121, t)
        c.save()
        s7 = 1 + 0.06 * ss(107, 120, t)
        c.scale(s7, s7); c.rotate(-(t - 107) * 1.6)
        sa7 = a7 * ss(107.4, 108.6, t)
        ca_ = sa7 * 0.22 * dimw * ss(109, 113, t)
        for k in range(12):
            e = (math.cos(k * math.pi / 6), math.sin(k * math.pi / 6))
            seg(c, (e[0] * 60, e[1] * 60), (e[0] * 492, e[1] * 492), CHALK, ca_ * 0.6, 1.0)
        circ(c, 0, 0, 478, CHALK, ca_ * 1.6, 1.1); circ(c, 0, 0, 486, CHALK, ca_ * 0.8, 1.0)
        ticks(c, 478, 360, 5, CHALK, ca_ * 1.2, 1.0, 30, 16)
        dashed_circle(c, 296, CHALK, ca_ * 1.2)
        for rr_ in (48, 78, 108, 138, 168):
            circ(c, 0, 0, rr_, CHALK, ca_ * 0.9, 1.0)
        for k in range(24):
            e = (math.cos(k * math.pi / 12), math.sin(k * math.pi / 12))
            seg(c, (e[0] * 48, e[1] * 48), (e[0] * 168, e[1] * 168), CHALK, ca_ * 0.55, 1.0)
        for thk in (4.2, 6.6, 9.0):
            rk = 6.2 * math.exp(SB * thk); pt_ = np.array([rk * math.cos(thk), rk * math.sin(thk)])
            tg = np.array([SB * math.cos(thk) - math.sin(thk), SB * math.sin(thk) + math.cos(thk)]); tg /= np.hypot(*tg)
            seg(c, pt_ - tg * 120, pt_ + tg * 760, CHALK, ca_ * 0.8, 1.0)
            circ(c, pt_[0], pt_[1], 5, CHALK, ca_ * 1.6, 1.0)
        draw_spiral(c, max(0.02, f), sa7 * dimw * fo)
        c.restore()
        ka = ss(107.2, 109.5, t) * a7 * (0.9 - 0.45 * ss(113, 115, t))
        dots(c, CORE_L[:int(len(CORE_L) * ss(107.2, 110.5, t))], CHALK, ka * 0.75, 1.6)
        wa = win(t, 112.8, 120.4, 1.0, 0.9)
        if wa > 0:
            th = st_water(t); Lb = 215.0
            hl = np.array([-Lb * math.sin(th / 2), Lb * math.cos(th / 2)]); hr = np.array([Lb * math.sin(th / 2), Lb * math.cos(th / 2)])
            seg(c, (0, 0), hl, SILVER, wa * 0.8, 1.3); seg(c, (0, 0), hr, SILVER, wa * 0.8, 1.3)
            circ(c, 0, 0, 20, SILVER, wa * 0.8, 1.2)
            circ(c, hl[0], hl[1], 11, SILVER, wa * 0.8, 1.2); circ(c, hr[0], hr[1], 11, SILVER, wa * 0.8, 1.2)
            if th > 0.05:
                arc = np.linspace(math.pi / 2 - th / 2, math.pi / 2 + th / 2, 30)
                line(c, np.c_[62 * np.cos(arc), 62 * np.sin(arc)], CHALK, wa * 0.6, 1.0)
            # the two bond vectors laid tip to tail; their closing side is the resultant, on the axis
            va = wa * ss(113.6, 115.0, t)
            Lv = 120.0
            v1 = np.array([math.sin(th / 2), -math.cos(th / 2)]) * Lv; v2 = np.array([-math.sin(th / 2), -math.cos(th / 2)]) * Lv
            T0 = np.array([0.0, 300.0 - 0.0])
            for h in (hl, hr):
                arrow(c, h * 0.8, h * 0.42, CYAN, va * 0.55, 1.3)
            arrow(c, T0, T0 + v1, CYAN, va * 0.9, 1.4); arrow(c, T0 + v1, T0 + v1 + v2, CYAN, va * 0.9, 1.4)
            seg(c, T0 + v1, (0, (T0 + v1)[1]), CYAN, va * 0.3, 1.0)
            arrow(c, T0, T0 + v1 + v2, GOLD, va * (0.5 + 0.5 * ss(116.6, 118.2, t)), 1.5 + 0.6 * ss(116.6, 118.2, t), 14)

    # ---- VIII the observer
    a8 = win(t, 119.6, 137.6, 1.2, 2.0)
    pull = ss(135, 142, t)
    if a8 > 0:
        c.save(); cB.save()
        s8 = (1 + 0.035 * ss(120, 135, t)) * lerp(1.0, 0.5, pull)
        c.scale(s8, s8); cB.scale(s8, s8)
        draw_interference(c, t, a8 * win(t, 125.5, 135.2, 1.0, 1.2) * 0.5)
        draw_traces(c, ss(121.5, 128.5, t), a8)
        sep = ss(121.6, 125.4, t)
        tgt = [(250, -335), (600, -250), (690, 190)]; par = [0.6, 1.0, 1.7]
        for k in (0, 1, 2):
            dr = np.array([math.sin(t * 0.21 + k * 2) * 14 - (t - 128) * 3.0, math.cos(t * 0.17 + k) * 9]) * par[k]
            pos = (np.array(tgt[k]) + dr) * sep
            sc = lerp(1.0, [0.62, 0.8, 0.95][k], sep)
            ak = a8 * (ss(119.8, 121.6, t) if k == 0 else ss(121.6, 123.4, t))
            for cc in (c, cB):
                cc.save(); cc.translate(float(pos[0]), float(pos[1])); cc.rotate([-3, 4, -6][k] * sep); cc.scale(sc, sc)
            pa_ = ss(121.2, 122.6, t)
            draw_section2(cB, c, k, ak, paper=pa_)
            c.restore(); cB.restore()
        fa = a8 * ss(123.2, 126.4, t)
        if fa > 0:
            reach = ss(124.5, 131.5, t)
            off = -48.0 * FIG2_DIR - 70 * (1 - reach) * FIG2_DIR - FIG2_TIP
            for cc in (c, cB):
                cc.save(); cc.translate(float(off[0]), float(off[1]))
            draw_figure2(cB, c, fa, reveal=ss(123.2, 127.6, t) * 1.2)
            c.restore(); cB.restore()
        c.restore(); cB.restore()

    # ---- IX return
    a9 = ss(136.2, 140.5, t) * (1 - ss(145.6, 148.6, t))
    if a9 > 0:
        c.save()
        s9 = lerp(2.3, 1.0, ss(135.2, 143, t))
        c.scale(s9, s9)
        lw = 1.0 / s9 ** 0.5
        tt = t - 135
        # withdrawal order of the final fade: outermost first, so that complexity contracts onto the point
        fo = [1 - ss(145.6 + 0.5 * q, 146.8 + 0.5 * q, t) for q in range(4)]      # outer .. inner
        a_out, a_tor, a_sol, a_lat = [ss(136.2, 140.5, t) * f for f in fo]
        eng_ring(c, 112, a_lat * 0.7, lw, 72, 4); eng_ring(c, 232, a_sol * 0.65, lw, 120, 5)
        eng_ring(c, 348, a_tor * 0.65, lw, 180, 5); eng_ring(c, 468, a_out * 0.7, lw, 360, 6)
        draw_hyper2(c, t, a_lat * 0.9, scale=0.27, tt=tt + 3)
        for k in range(5):
            ang = -math.pi / 2 + k * 2 * math.pi / 5 + tt * 0.035
            c.save(); c.translate(172 * math.cos(ang), 172 * math.sin(ang))
            V, E = SOL[[1, 0, 2, 3, 4][k]][:2]
            draw_solid2(c, V, E, rotm(0.4, tt * 0.3 + k), 40, 1.0, a_sol * 0.85)
            c.restore()
        draw_torus2(c, rotm(0, 0, tt * 0.05), a_tor * 0.9, TORUS9, zdepth=90.0, lw=lw)
        th = th12 + tt * 0.05
        dots(c, tolist(np.c_[290 * np.cos(th), 290 * np.sin(th)]), WHITE, a_tor, 4.5)
        tip = -356 * FIG2_DIR
        c.save(); c.translate(float(tip[0] - FIG2_TIP[0] * 0.2), float(tip[1] - FIG2_TIP[1] * 0.2)); c.scale(0.2, 0.2)
        draw_figure2(cB, c, a_out * 0.75, 1.2, lw=2.6, paper=False, sub=1)
        c.restore()
        secang = (-math.pi / 2, -0.25, 0.75)
        for k, ang in enumerate(secang):
            c.save(); c.translate(408 * math.cos(ang), 408 * math.sin(ang)); c.scale(0.25, 0.25)
            draw_section2(cB, c, k, a_out * 0.5, lw=2.6, small=True)
            c.restore()
        figang = math.atan2(-FIG2_DIR[1], -FIG2_DIR[0])
        for k in range(48):
            ang = k * 2 * math.pi / 48 + 0.065
            if min(abs(((ang - q + math.pi) % (2 * math.pi)) - math.pi) for q in secang) < 0.3 or \
               abs(((ang - figang - 0.12 + math.pi) % (2 * math.pi)) - math.pi) < 0.42:
                continue
            r0, r1 = (360, 400) if k % 2 else (372, 456)
            seg(c, (r0 * math.cos(ang), r0 * math.sin(ang)), (r1 * math.cos(ang), r1 * math.sin(ang)), GOLD, a_out * 0.35, lw)
            circ(c, r1 * math.cos(ang), r1 * math.sin(ang), 2.2, GOLD, a_out * 0.5, lw)
        c.restore()

    # ---- the constant
    ax_a = 0.10 * ss(8, 14, t) * (1 - ss(146.5, 148.6, t))
    seg(c, (0, -500), (0, -40), SILVER, ax_a, 1.0); seg(c, (0, 40), (0, 500), SILVER, ax_a, 1.0)
    br = 1.0 + 0.08 * math.sin(t * 0.8)
    pr = (3.2 + 2.2 * ss(0, 12, t)) * br
    circ(c, 0, 0, pr * 3.2, WHITE, glob * 0.22, fill=True)
    circ(c, 0, 0, pr, WHITE, glob, fill=True)

    c.resetMatrix()
    titles(c, t)
    if ANNOTATE:
        annotate(c, t)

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
    fr = int(round(t * FPS)) if grain is None else int(grain)        # the grain's own clock: the output frame, when the plate is retimed or held
    gp = skia.Paint(); gp.setBlendMode(skia.BlendMode.kOverlay); gp.setAlphaf(0.34 + 0.08 * math.sin(t * 0.7))
    cB.save()
    if fr % 2:
        cB.translate(W, 0); cB.scale(-1, 1)
    cB.drawImage(GRAINS[(fr * 7 + (fr // 3)) % len(GRAINS)], 0, 0, skia.SamplingOptions(), gp)
    cB.restore()
    blk = (1 - ss(0, 0.6, t)) + ss(149.3, 150.0, t)
    if blk > 0:
        cB.drawColor(skia.Color(0, 0, 0, int(255 * min(1, blk))))
    return surfB.toarray(colorType=skia.kRGBA_8888_ColorType)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        from PIL import Image
        for ts in sys.argv[3:]:
            Image.fromarray(render(float(ts))[:, :, :3]).save(os.path.join(sys.argv[2], 'g_%07.2f.jpg' % float(ts)), quality=90)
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
