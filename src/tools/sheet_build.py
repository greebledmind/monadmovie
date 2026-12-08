"""Contact sheet from the current build (no film file needed).

    python3 tools/sheet_build.py out.jpg COLS SPEC [SPEC ...]

SPEC is a film time in seconds (e.g. 430.5) or a LOGOS beat as N:KIND:FRACTION (e.g. 4:hold:0.5 = halfway through
the hold beat of scene 4; a fourth field picks the k-th beat of that kind, from 0).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import numpy as np
from PIL import Image, ImageDraw
import build, core, tl


def when(spec):
    if ':' not in spec: return float(spec)
    p = spec.split(':'); n, kind, fr = int(p[0]), p[1], float(p[2]); k = int(p[3]) if len(p) > 3 else 0
    hits = [(s, d) for (s, d, kd, q, i, w) in tl.LOGOS if q['n'] == n and kd == kind]
    s, d = hits[k]
    return tl.T_LOGOS + s + d * fr


out, cols = sys.argv[1], int(sys.argv[2]); ts = [when(x) for x in sys.argv[3:]]
rows = (len(ts) + cols - 1) // cols
sheet = Image.new('RGB', (cols * core.W, rows * core.FH))
for i, t in enumerate(ts):
    im = Image.fromarray(np.array(build.frame(t))[:, :, :3])
    ImageDraw.Draw(im).text((4, 2), '%d:%04.1f' % (t // 60, t % 60), fill=(255, 230, 0))
    sheet.paste(im, ((i % cols) * core.W, (i // cols) * core.FH))
sheet.save(out, quality=86)
print('wrote', out, len(ts), 'frames', 'audience' if core.AUDIENCE else 'working')
if paths.SUBSTITUTED: print('stand-in fonts in use:', sorted(set(paths.SUBSTITUTED)))
