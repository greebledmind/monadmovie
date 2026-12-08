"""The README's stills: nine frames of the current cut, drawn live at 1920x1080 by animatic/render_hd.py and saved as
1280x720 JPEGs in docs/stills/, with their film times and sha256 in evidence/stills.json.

    python src/tools/stills.py            # make stills

Each still is named by a beat (scene number, beat kind, fraction of the beat), so it follows the beat if the schedule moves.
"""
import hashlib, json, os, platform, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE); REPO = os.path.dirname(SRC)
sys.path.insert(0, SRC); import paths
sys.path.insert(0, os.path.join(SRC, 'animatic'))
import render_hd as R           # sets NOUS_AUDIENCE and NOUS_LIVE before the movements load
import tl
from PIL import Image

OUT = os.path.join(REPO, 'docs', 'stills')
# (file, what it shows, where): where is ('N1', t) for the first NOUS, ('N2', t) for the second, else (scene, kind, fraction)
STILLS = [
    ('01-first-nous.jpg', 'The first NOUS: a plate, before any notation', ('N1', 150.0)),
    ('02-part-i-cube.jpg', 'Part I: marks double to a cube', (2, 'show', 0.75)),
    ('03-part-i-machine.jpg', 'Part I: the same relation as a machine', (5, 'xa0', 0.7)),
    ('04-part-ii-water.jpg', 'Part II: the still ring of water', (6, 'show', 0.6)),
    ('05-part-iii-reversible.jpg', 'Part III: nothing is erased', (10, 'xrev', 0.7)),
    ('06-part-iv-return.jpg', 'Part IV: what a return reads (A12)', (12, 'b6', 0.6)),
    ('07-part-v-shared.jpg', 'Part V: many devices, one space, one record (motion study 9)', (16, 'v9', 0.85)),
    ('08-part-vi-158r.jpg', 'Part VI: what the reversible rule 158R makes of one cell', (24, 'r5', 0.9)),
    ('09-second-nous.jpg', 'The second NOUS: the plates return beside the gold figure', ('N2', 250.0)),
]


def film_time(where):
    if where[0] == 'N1': return tl.T_N1 + where[1]
    if where[0] == 'N2': return tl.T_N2 + where[1]
    n, kind, u = where
    e = next(e for e in tl.LOGOS if e[3]['n'] == n and e[2] == kind)
    return tl.T_LOGOS + e[0] + u * e[1]


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); rows = []; t0 = time.time()
    for name, what, where in STILLS:
        T = round(film_time(where), 3)
        im = Image.fromarray(R.frame(T)[:, :, :3]).resize((1280, 720), Image.LANCZOS)
        p = os.path.join(OUT, name); im.save(p, 'JPEG', quality=85, optimize=True)
        rows.append({'file': 'docs/stills/' + name, 'shows': what, 'film_time_s': T, 'timecode': '%d:%04.1f' % (T // 60, T % 60),
                     'bytes': os.path.getsize(p), 'sha256': hashlib.sha256(open(p, 'rb').read()).hexdigest()})
        print('%-28s %8.1f s  %s' % (name, T, what))
    led = {'suite': 'stills', 'command': 'make stills', 'result': {'stills': rows, 'size_px': [1280, 720], 'rendered_at': [1920, 1080]},
           'run': {'wall_s': round(time.time() - t0, 1), 'python': platform.python_version(), 'fonts_substituted': paths.SUBSTITUTED}}
    os.makedirs(os.path.join(REPO, 'evidence'), exist_ok=True)
    with open(os.path.join(REPO, 'evidence', 'stills.json'), 'w') as f: json.dump(led, f, indent=1, ensure_ascii=False); f.write('\n')
