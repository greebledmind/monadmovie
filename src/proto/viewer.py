"""Viewer cuts for testing: the same pictures as the motion studies, with the stage labels removed (they named the outcomes) and each
prediction or recognition point held still for six seconds with a PAUSE cue. Run: python3 viewer.py render N out.mp4 | stills N out.jpg t..."""
from lib import *
import lib
import p1_contraction as P1, p3_exchange as P3, p5_ensemble as P5, p6_motif as P6

FREEZE = 6.0
CUTS = {1: (P1, [23.0, 42.6]), 3: (P3, [32.0]), 5: (P5, [32.0, 67.6]), 6: (P6, [13.0, 25.6, 75.2])}


def remap(tau, pauses):                      # viewer time -> study time, and whether the picture is being held
    t, held = tau, False
    for p in sorted(pauses):
        if t > p: held = held or t < p + FREEZE; t = max(p, t - FREEZE)
    return t, held


def grab(n, tau):
    mod, pauses = CUTS[n]; t, held = remap(tau, pauses)
    if n == 1: mod.draw(SURF.getCanvas(), t)
    elif n == 6: mod.grab(t)
    else: lib.frame(mod, t)
    c = SURF.getCanvas()
    c.drawRect(skia.Rect.MakeLTRB(0, H, W, H + SLUG), paint((0, 0, 0), 1, fill=True)); seg(c, 0, H + 0.5, W, H + 0.5, SILVER, 0.25, 1)
    text(c, tc(tau), 8, H + 25, 14, WH, 0.95, tf=TFM); text(c, 'study %d · viewer cut · silent' % n, 66, H + 25, 11, SILVER, 0.8)
    if held: text(c, 'PAUSE', W - 12, H + 26, 15, WH, 0.95, 'r', TFM)
    return SURF.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)


if __name__ == '__main__':
    mode, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; mod, pauses = CUTS[n]; total = mod.T_END + FREEZE * len(pauses)
    if mode == 'render':
        tmp = out + '.part.mp4'; enc = encoder(tmp)
        for f in range(int(total * FPS)): enc.stdin.write(grab(n, f / FPS).tobytes())
        enc.stdin.close(); assert enc.wait() == 0; os.replace(tmp, out)
        print(n, 'length %.1f s' % total, 'pauses at', ['%d:%04.1f' % divmod(p + FREEZE * k, 60) for k, p in enumerate(sorted(pauses))])
    else:
        from PIL import Image
        Image.fromarray(np.hstack([np.array(grab(n, float(x)))[:, :, :3] for x in sys.argv[4:]])).save(out, quality=88)
