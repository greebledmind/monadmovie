"""How many lines each caption of LOGOS takes at the size the film sets it (core.wrap, 596 wide, 12.5). More than two is reported.

    python tools/caption_lines.py [first scene number]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
import skia
import core, tl

def lines(s, width=596.0, size=12.5, tf=None):
    f = skia.Font(tf or core.TF, size); out, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if f.measureText(t) > width and cur: out.append(cur); cur = w
        else: cur = t
    return out + [cur]

n0 = int(sys.argv[1]) if len(sys.argv) > 1 else 0; long = 0
for (t0, dur, kind, q, bi, words) in tl.LOGOS:
    if q['n'] < n0 and n0 < 21 or (n0 >= 21 and q['n'] < n0) or not words: continue
    L = lines(('→  ' + words) if kind == 'open' else words, tf=core.TFI if kind == 'open' else None)
    if len(L) > 2 or n0: print('%2d:%-6s %d lines, %4.1f s, %.1f words a second%s' % (q['n'], kind, len(L), dur, len(words.split()) / dur, '   <-- more than two' if len(L) > 2 else '')); long += len(L) > 2
print('captions of more than two lines:', long)
sys.exit(1 if long else 0)
