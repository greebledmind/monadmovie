"""Animatic core: canvas helpers, base footage, slug bar, encoder. Picture 640x360, slug band 40 px below."""
import math, subprocess, sys
import numpy as np
import skia
W, H, SLUG, FPS = 640, 360, 40, 24
CX, CY, RING = 320.0, 180.0, 110.0
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
AUDIENCE = os.environ.get('NOUS_AUDIENCE') == '1'       # the render meant to be seen: picture only, no working band
FH = H if AUDIENCE else H + SLUG                         # frame height
TF = skia.Typeface.MakeFromFile(paths.font('DejaVuSerif.ttf'))
TFI = skia.Typeface.MakeFromFile(paths.font('DejaVuSerif-Italic.ttf'))
TFM = skia.Typeface.MakeFromFile(paths.font('DejaVuSansMono.ttf'))
GOLD, CYAN, SILVER, VIOLET, WARM, COOL, INK = (0xC9, 0xA4, 0x5C), (0x7F, 0xE3, 0xE6), (0xC4, 0xCE, 0xD0), (0xA8, 0x8C, 0xE0), (0xE0, 0x8A, 0x5A), (0x6A, 0xA8, 0xE8), (0x0A, 0x14, 0x17)

def ss(a, b, t):
    if b == a: return float(t >= b)
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)

def win(t, a, b, f=1.0):
    return ss(a, a + f, t) * (1 - ss(b - f, b, t))

def paint(col, a=1.0, w=1.2, fill=False):
    p = skia.Paint(AntiAlias=True, Color=skia.Color(col[0], col[1], col[2], int(255 * max(0.0, min(1.0, a)))))
    if fill:
        p.setStyle(skia.Paint.kFill_Style)
    else:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

def line(c, pts, col, a=1.0, w=1.2, close=False, fill=False):
    if len(pts) < 2 or a <= 0: return
    p = skia.Path(); p.moveTo(float(pts[0][0]), float(pts[0][1]))
    for q in pts[1:]: p.lineTo(float(q[0]), float(q[1]))
    if close: p.close()
    c.drawPath(p, paint(col, a, w, fill))

def seg(c, x0, y0, x1, y1, col, a=1.0, w=1.2, dash=None):
    if a <= 0: return
    p = paint(col, a, w)
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    c.drawLine(float(x0), float(y0), float(x1), float(y1), p)

def circ(c, x, y, r, col, a=1.0, w=1.2, fill=False, dash=None):
    if a <= 0 or r <= 0: return
    p = paint(col, a, w, fill)
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    c.drawCircle(float(x), float(y), float(r), p)

def oval(c, x, y, rx, ry, col, a=1.0, w=1.2, fill=False, dash=None):
    if a <= 0: return
    p = paint(col, a, w, fill)
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), p)

def rect(c, x0, y0, x1, y1, col, a=1.0, w=1.2, fill=False, r=0):
    if a <= 0: return
    c.drawRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r, paint(col, a, w, fill))

def arrow(c, x0, y0, x1, y1, col, a=1.0, w=1.4, head=6):
    if a <= 0: return
    seg(c, x0, y0, x1, y1, col, a, w)
    ang = math.atan2(y1 - y0, x1 - x0)
    for s in (-1, 1):
        seg(c, x1, y1, x1 - head * math.cos(ang + s * 0.45), y1 - head * math.sin(ang + s * 0.45), col, a, w)

TEXT_GAIN = [1.0]                                               # the second NOUS shows geometry first: words wait for this gate

def text(c, s, x, y, size=13, col=SILVER, a=1.0, align='l', tf=None):
    a *= TEXT_GAIN[0]
    if a <= 0 or not s: return 0
    f = skia.Font(tf or TF, size); f.setSubpixel(True)
    wd = f.measureText(s)
    if align == 'c': x -= wd / 2
    elif align == 'r': x -= wd
    c.drawString(s, float(x), float(y), f, paint(col, a, fill=True))
    return wd

def wrap(c, s, x, y, width, size=13, col=SILVER, a=1.0, align='c', lead=1.3, tf=None):
    f = skia.Font(tf or TF, size); words = s.split(' '); lines = []; cur = ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if f.measureText(t) > width and cur:
            lines.append(cur); cur = w_
        else:
            cur = t
    if cur: lines.append(cur)
    for i, ln in enumerate(lines):
        text(c, ln, x, y + i * size * lead, size, col, a, align, tf)
    return len(lines)

def layer(c, alpha, fn):
    if alpha <= 0.004: return
    if alpha >= 0.996: fn(); return
    c.saveLayerAlpha(None, int(255 * alpha)); fn(); c.restore()

def xfade(c, f, old, new):
    """A dissolve from old() to new(), f from 0 to 1. The two layers add, so whatever both pictures share stays exactly as it is."""
    if f <= 0.004: old(); return
    if f >= 0.996: new(); return
    c.saveLayer()
    c.saveLayerAlpha(None, int(round(255 * (1 - f)))); old(); c.restore()
    c.saveLayer(None, skia.Paint(Alphaf=f, BlendMode=skia.BlendMode.kPlus)); new(); c.restore()
    c.restore()

def step(x, d=0.35):
    """A count that advances by eased steps: it rests on each whole number and moves to the next over the last d of the interval.
    One behaviour for every stepping hand, lamp and site (as motion study 1 steps its dial)."""
    n = math.floor(x); return n + ss(1 - d, 1.0, x - n)

def blink(x, d=0.35):
    """On (1) while the eased count rests on an odd number, off (0) on an even one, easing between."""
    return 1 - abs(1 - step(x, d) % 2)

def swap_phase(u, n):
    """Which carrier is on stage at u in [0, 1], and how far through its turn on stage."""
    x = min(max(u, 0.0), 0.999999) * n; k = int(x)
    return k, x - k

def carrier_swap(c, u, carriers, kept, hold=0.66):
    """A change of carrier. The carriers (silver, cyan) take the stage in order and cross-fade one into the next;
    kept() (gold: what a reading keeps) is drawn at full strength every time. Gold never fades or moves here."""
    k, f = swap_phase(u, len(carriers))
    g = ss(hold, 1.0, f) if k < len(carriers) - 1 else 0.0
    layer(c, 1.0 - g, carriers[k])
    if g > 0: layer(c, g, carriers[k + 1])
    kept()
    return k, f

def glow_point(c, x=CX, y=CY, a=1.0, r=2.2):
    circ(c, x, y, r * 3.2, (255, 255, 255), 0.10 * a, fill=True); circ(c, x, y, r * 1.8, (255, 255, 255), 0.25 * a, fill=True); circ(c, x, y, r, (255, 255, 255), a, fill=True)

def ground(c, teal=0.0):
    c.clear(skia.Color(*INK))
    sh = skia.GradientShader.MakeRadial(skia.Point(CX, CY), 330, [skia.Color(18 + int(10 * teal), 40 + int(46 * teal), 44 + int(52 * teal)), skia.Color(*INK)])
    p = skia.Paint(Shader=sh); c.drawRect(skia.Rect.MakeWH(W, H), p)

def dim(c, a):
    if a > 0: c.drawRect(skia.Rect.MakeWH(W, H), paint(INK, a, fill=True))

def tc(t):
    return '%02d:%02d' % (int(t) // 60, int(t) % 60)

def slug(c, t, movement, scene, note=''):
    if AUDIENCE: return
    c.drawRect(skia.Rect.MakeLTRB(0, H, W, H + SLUG), paint((0, 0, 0), 1, fill=True))
    seg(c, 0, H + 0.5, W, H + 0.5, SILVER, 0.25, 1)
    text(c, tc(t), 8, H + 17, 14, (255, 255, 255), 0.95, tf=TFM)
    text(c, movement, 66, H + 16, 11, GOLD, 0.95)
    text(c, scene, 66, H + 32, 11, SILVER, 0.9)
    text(c, note, W - 8, H + 32, 10.5, SILVER, 0.7, 'r', TFI)
    text(c, 'ANIMATIC', W - 8, H + 16, 9.5, SILVER, 0.45, 'r')

LIVE = os.environ.get('NOUS_LIVE') == '1'                # plates drawn by plates/nous2.py at each frame's exact engine time (slow); otherwise the nearest frame of base.rgb
GRAIN = [None]                                           # the output frame number, for the plate's grain; None: the grain follows engine time
_engine = None
def live_image(old_t):
    """The plate at engine time old_t, drawn now at full size (as animatic/render_hd.py does)."""
    global _engine
    if _engine is None:
        sys.path.insert(0, os.path.join(paths.ROOT, 'plates')); import nous2; _engine = nous2
    fr = np.ascontiguousarray(_engine.render(min(149.1, max(0.0, old_t)), GRAIN[0])); fr[:, :, 3] = 255
    return skia.Image.fromarray(fr, colorType=skia.kRGBA_8888_ColorType)

_base = None
def base(old_t):
    global _base
    if _base is None:
        _base = np.memmap(paths.BASE_RGB, dtype=np.uint8, mode='r').reshape(-1, 360, 640, 3)
    return _base[int(min(len(_base) - 1, max(0, round(old_t * 24))))]

def base_canvas(surface, old_t, zoom=None):
    """Draw a frame of the existing first NOUS into the picture area; zoom = (cx, cy, scale)."""
    c = surface.getCanvas()
    if LIVE:
        im = live_image(old_t); c.save()
        if zoom and zoom[2] != 1.0:
            zx, zy, zs = zoom; c.translate(CX, CY); c.scale(zs, zs); c.translate(-zx, -zy)
        c.drawImageRect(im, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); c.restore()
        return c
    fr = base(old_t)
    rgba = np.dstack([fr, np.full((360, 640, 1), 255, np.uint8)])
    im = skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType)
    if zoom and zoom[2] != 1.0:
        zx, zy, zs = zoom
        c.save(); c.translate(CX, CY); c.scale(zs, zs); c.translate(-zx, -zy)
        c.drawImage(im, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
    else:
        c.drawImage(im, 0, 0)
    return c

def encoder(out):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, FH), '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p', '-g', '48', out], stdin=subprocess.PIPE)
