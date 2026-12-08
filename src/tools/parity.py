"""Compare frames of the current build with a rendered film, side by side.

    python3 tools/parity.py out.jpg FRAME [FRAME ...]            # against outputs/…animatic v3.mp4 (not in git)
    python3 tools/parity.py out.jpg --ref other.mp4 FRAME ...

Left: the reference film. Right: this checkout's build.frame(). Prints the mean absolute difference of the picture area.
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import numpy as np
from PIL import Image
import build, core

args = sys.argv[1:]
out = args.pop(0)
ref = os.path.join(paths.REPO, 'outputs', 'NOUS - LOGOS - NOUS animatic v3.mp4')
if args and args[0] == '--ref': ref = args[1]; args = args[2:]
Hh = core.H + core.SLUG; rows = []
for f in (int(x) for x in args):
    mine = np.array(build.frame(f / core.FPS))[:, :, :3].astype(np.int16)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.4f' % (f / core.FPS), '-i', ref, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    r = np.frombuffer(raw, np.uint8).reshape(Hh, core.W, 3).astype(np.int16)
    d = np.abs(mine - r)[:core.H]
    print('frame %6d  %s  mean|diff| %.2f  pixels differing by more than 40: %.2f%%' % (f, core.tc(f / core.FPS), d.mean(), 100 * (d.max(axis=2) > 40).mean()))
    rows.append(np.hstack([r, mine]).astype(np.uint8))
Image.fromarray(np.vstack(rows)).save(out, quality=85)
if paths.SUBSTITUTED: print('stand-in fonts in use:', sorted(set(paths.SUBSTITUTED)))
