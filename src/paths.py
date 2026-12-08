"""Locations for this checkout. A script puts src/ on sys.path, then imports this module:

    import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths

Importing it puts src/aq/, src/animatic/ and src/proto/ on sys.path, as the scripts expect.
"""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))          # src/
REPO = os.path.dirname(ROOT)                                 # the repository root
for _d in ('proto', 'animatic', 'aq'):
    _p = os.path.join(ROOT, _d)
    if _p not in sys.path: sys.path.insert(0, _p)

BASE_RGB = os.path.join(ROOT, 'animatic', 'base.rgb')

# The film was drawn with DejaVu (animatic, studies) and Crimson Text (plates). Put the .ttf files in fonts/ at the repo root
# (or install them) for the same letterforms; otherwise the stand-ins below are used.
_FONT_DIRS = [os.path.join(REPO, 'fonts'), '/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext', os.path.expanduser('~/Library/Fonts'),
              '/Library/Fonts', '/opt/homebrew/share/fonts', '/System/Library/Fonts/Supplemental']
_FALLBACK = {'DejaVuSerif.ttf': 'Georgia.ttf', 'DejaVuSerif-Italic.ttf': 'Georgia Italic.ttf', 'DejaVuSansMono.ttf': 'Courier New.ttf',
             'CrimsonText-Regular.ttf': 'Georgia.ttf', 'CrimsonText-Italic.ttf': 'Georgia Italic.ttf'}
SUBSTITUTED = []


def font(name):
    """Path of a font file that exists here: the named one if found, else its stand-in (recorded in SUBSTITUTED)."""
    for d in _FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p): return p
    alt = _FALLBACK.get(name)
    if alt:
        for d in _FONT_DIRS:
            p = os.path.join(d, alt)
            if os.path.exists(p):
                SUBSTITUTED.append((name, alt)); return p
    raise FileNotFoundError('font %s not found in %s' % (name, _FONT_DIRS))
