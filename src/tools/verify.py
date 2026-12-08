"""Run the checks, assert what the docs claim, and write or compare the evidence ledgers in evidence/*.json.

    python src/tools/verify.py --check            # run, assert, compare with the committed ledgers (make verify; CI)
    python src/tools/verify.py --write            # run, assert, rewrite the committed ledgers (make evidence)
    python src/tools/verify.py --check sound      # one or more suites by name (default: every CI suite)

Each ledger holds a `result` (deterministic: what the docs cite, compared by --check) and a `run` (wall time, versions,
sha256 of the checked sources: recorded, never compared). A suite whose assertion fails, a ledger that drifts from the
committed one, or a headline number in README.md / AGENTS.md / docs/*.md that no longer matches its ledger exits 1.
"""
import hashlib, json, os, platform, re, subprocess, sys, tempfile, time

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(SRC)
EVIDENCE = os.path.join(REPO, 'evidence')
PY = sys.executable
AUDIENCE = dict(os.environ, NOUS_AUDIENCE='1')

# The stretches of LOGOS the pop check renders in CI: the designed cut (scene 17), the longest scene of Part I (5),
# the A12 ensemble (12) and the whole of Part VI (21 to 24). `make verify-pops-all` renders the whole of LOGOS.
POP_STRETCHES = [('5:title', '5:open'), ('12:title', '12:b12'), ('17:t1', '17:t3'), ('21:title', '24:ret')]
POP_ALL = [('0:p1', '24:ret')]


def run(args, cwd=SRC, env=None, timeout=3600):
    t0 = time.time()
    p = subprocess.run([PY, '-B'] + args, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    return p, round(time.time() - t0, 1)


def sha(*rel):
    h = hashlib.sha256()
    for r in rel:
        with open(os.path.join(SRC, r), 'rb') as f: h.update(f.read())
    return h.hexdigest()


def versions():
    out = {'python': platform.python_version()}
    for m in ('numpy', 'scipy', 'sympy', 'skia', 'PIL'):
        try:
            mod = __import__(m); out[m] = getattr(mod, '__version__', '?')
        except Exception: pass
    return out


def need(cond, msg):
    if not cond: raise AssertionError(msg)


# ------------------------------------------------------------ suites: each returns (result, run)
def suite_aq():
    expect = {'tests.py': (r'(\d+) of (\d+) model tests passed', 32), 'paper_checks.py': (r'(\d+) of (\d+) checks passed', 37),
              'ext.py': (r'(\d+) of (\d+) reconstruction checks passed', 41), 'machines.py': (r'(\d+) of (\d+) checks passed', 28)}
    result, wall = {}, {}
    for f, (pat, n) in expect.items():
        p, w = run([f], cwd=os.path.join(SRC, 'aq'))
        m = re.findall(pat, p.stdout)
        need(p.returncode == 0 and m, 'aq/%s failed (exit %d)\n%s' % (f, p.returncode, p.stdout[-2000:] + p.stderr[-2000:]))
        passed, total = map(int, m[-1])
        need(passed == total == n, 'aq/%s: %d of %d passed, the docs claim %d of %d' % (f, passed, total, n, n))
        result[f] = {'passed': passed, 'total': total}; wall[f] = w
    return result, {'wall_s': wall, 'sources_sha256': sha('aq/aq.py', 'aq/tests.py', 'aq/paper_checks.py', 'aq/ext.py', 'aq/machines.py')}


def suite_gold():
    p, w = run(['tools/test_gold.py'])
    need(p.returncode == 0, 'tools/test_gold.py failed\n' + p.stdout[-2000:] + p.stderr[-2000:])
    rows = re.findall(r'^ok\s+(.+?)\s+(\d+) kept pixels (checked|steady), largest difference (\d+)', p.stdout, re.M)
    need(len(rows) == 16, 'test_gold: %d passages, the docs claim 16' % len(rows))
    worst = max(int(r[3]) for r in rows)
    need(worst <= 2, 'test_gold: largest difference %d > 2' % worst)
    return ({'passages': len(rows), 'limit': 2, 'largest_difference': worst,
             'per_passage': {r[0]: {'kept_pixels': int(r[1]), 'kind': r[2], 'largest_difference': int(r[3])} for r in rows}},
            {'wall_s': w, 'sources_sha256': sha('tools/test_gold.py', 'animatic/core.py', 'animatic/logos_c.py', 'animatic/logos_x.py')})


def suite_captions():
    p, w = run(['tools/caption_lines.py'])
    m = re.search(r'captions of more than two lines: (\d+)', p.stdout)
    need(m, 'caption_lines.py failed\n' + p.stderr[-2000:])
    need(p.returncode == 0 and int(m.group(1)) == 0, 'captions over two lines: %s' % m.group(1))
    return {'captions_over_two_lines': 0, 'width_px': 596, 'size_pt': 12.5}, {'wall_s': w, 'sources_sha256': sha('tools/caption_lines.py', 'animatic/tl.py')}


def _pops(stretches):
    args = ['tools/pops.py'] + [s for ab in stretches for s in ab]
    p, w = run(args, env=AUDIENCE)
    m = re.search(r'pops in all: (\d+)', p.stdout)
    need(m, 'pops.py failed\n' + p.stderr[-2000:])
    rows = re.findall(r'^(\S+) to (\S+): (\d+) frames, largest change (\d+) pixels, (\d+) pops', p.stdout, re.M)
    where = re.findall(r'pop of\s+(\d+) pixels entering (\S+) ', p.stdout)
    total = int(m.group(1))
    by_beat = {}
    for _, w_ in where: by_beat[w_] = by_beat.get(w_, 0) + 1
    need(set(by_beat) <= set(KNOWN_POPS), 'pops in a beat outside the recorded baseline: %s' % sorted(set(by_beat) - set(KNOWN_POPS)))
    return ({'stretches': [{'from': a, 'to': b, 'frames': int(f), 'largest_change_px': int(c), 'pops': int(n)} for a, b, f, c, n in rows],
             'frames': sum(int(r[2]) for r in rows), 'pops': total,
             'pops_by_kind': {k: sum(n for b_, n in by_beat.items() if KNOWN_POPS[b_] == k) for k in sorted(set(KNOWN_POPS.values()))},
             'pops_by_beat': dict(sorted(by_beat.items())), 'threshold_levels': 48, 'limit_px': 500},
            {'wall_s': w})


# The recorded baseline (docs/production_report.md, "Pops"). Every pop must fall in one of these beats, and the counts
# must equal the committed ledger: a new pop anywhere fails `make verify`.
#   designed   the cut from the passage into Part V
#   study      a stepped reading inside a motion study played as a clip (studies 3, 4, 5, 7, 8, 9)
#   known      small pops recorded in v5-v7 and left as they are: the cube growing (2:show), seed A, Q5 show2, b12, the prologue dial
KNOWN_POPS = {'17:t3': 'designed',
              '8:show3': 'study', '9:show': 'study', '12:b7': 'study', '14:v7': 'study', '15:v8': 'study', '16:v9': 'study',
              '0:p1': 'known', '2:show': 'known', '2:seedA': 'known', '5:show2': 'known', '12:b12': 'known'}


def suite_pops():
    r, run_ = _pops(POP_STRETCHES); run_['sources_sha256'] = sha('tools/pops.py', 'animatic/tl.py'); return r, run_


def suite_pops_all():
    r, run_ = _pops(POP_ALL); run_['sources_sha256'] = sha('tools/pops.py', 'animatic/tl.py'); return r, run_


TIMELINE = r'''
import json, tl
from collections import OrderedDict
scenes, parts = OrderedDict(), OrderedDict()
for t0, d, k, q, i, w in tl.LOGOS:
    s = scenes.setdefault(str(q['n']), {'part': tl.PARTS[q['part']].split('.')[0] if q.get('part', -1) >= 0 else 'prologue', 'start_s': round(t0, 3), 'duration_s': 0.0, 'beats': 0})
    s['duration_s'] = round(s['duration_s'] + d, 3); s['beats'] += 1
for n, s in scenes.items():
    parts[s['part']] = round(parts.get(s['part'], 0.0) + s['duration_s'], 3)
T = round(tl.TOTAL, 3)
print(json.dumps({'total_s': T, 'length': '%d:%02d' % (T // 60, T % 60), 'frames_24fps': int(round(T * 24)), 'frames_60fps': int(round(T * 60)),
  'first_nous_s': tl.N1_LEN, 'bridge_s': tl.BRIDGE, 'logos_s': round(tl.LOGOS_LEN, 3), 'second_nous_s': round(tl.N2_LEN, 3),
  'starts_s': {'first_nous': tl.T_N1, 'bridge_1': tl.T_B1, 'logos': tl.T_LOGOS, 'bridge_2': round(tl.T_B2, 3), 'second_nous': round(tl.T_N2, 3)},
  'second_bridge_frame_24fps': int(round(tl.T_B2 * 24)), 'first_nous_frames_24fps': int(round((tl.T_B1) * 24)),
  'logos_beats': len(tl.LOGOS), 'logos_scenes': len(scenes), 'parts_s': parts, 'scenes': scenes}))
'''


def suite_timeline():
    p, w = run(['-c', TIMELINE], cwd=os.path.join(SRC, 'animatic'))
    need(p.returncode == 0, 'timeline failed\n' + p.stderr[-2000:])
    r = json.loads(p.stdout)
    need(r['total_s'] == 2669.6, 'TOTAL is %s s; the docs claim 2669.6 s (44:29)' % r['total_s'])
    return r, {'wall_s': w, 'sources_sha256': sha('animatic/tl.py')}


def suite_sound():
    wav = os.path.join(SRC, 'animatic', 'sketch.wav')
    need(os.path.exists(wav), 'src/animatic/sketch.wav is missing: run `make sound` first')
    p, w = run(['tools/test_sound.py'])
    rows = re.findall(r'^(ok|FAIL)\s+(\S+)\s+(.+?): worst (\S+) at (.+?) \(limit (\S+)\)$', p.stdout, re.M)
    need(p.returncode == 0 and 'all sound checks pass' in p.stdout, 'test_sound.py failed\n' + p.stdout[-3000:] + p.stderr[-2000:])
    return ({'checks': [{'name': n, 'what': wh, 'worst': float(v), 'limit': float(l)} for s, n, wh, v, at, l in rows], 'passed': len(rows),
             'port_checked': 'skip port' not in p.stdout},
            {'wall_s': w, 'sources_sha256': sha('tools/test_sound.py', 'animatic/sound.py', 'animatic/plate_sound.py')})


CI = ['aq', 'gold', 'captions', 'pops', 'timeline']
LOCAL = ['sound', 'pops_all']
SUITES = {n: globals()['suite_' + n] for n in CI + LOCAL}


# ------------------------------------------------------------ doc numbers: every headline number is its ledger's value
def doc_claims(ev):
    """(exact text, file): each headline number, in the sentence that states it, built from the ledgers. A changed result,
    or a doc edited away from its ledger, fails here."""
    t, a, g = ev['timeline']['result'], ev['aq']['result'], ev['gold']['result']
    p = ev['pops_all']['result'] if ev.get('pops_all') else None
    L, T, f24, f60 = t['length'], format(t['total_s'], 'g'), format(t['frames_24fps'], ','), format(t['frames_60fps'], ',')
    n = tuple(a[f]['passed'] for f in ('tests.py', 'paper_checks.py', 'ext.py', 'machines.py'))
    c = [('| Length of the current cut | **`%s`** (`%s` s)' % (L, T), 'README.md'),
         ('| `%s` at `24` fps · `%s` at `60` fps |' % (f24, f60), 'README.md'),
         ('**`%d` / `%d` / `%d` / `%d`** checks pass' % n, 'README.md'),
         ('**`%d` gold passages**, largest difference `%d` of `255`' % (g['passages'], g['largest_difference']), 'README.md'),
         ('| Length | `%s`: first NOUS `%g` s' % (L, t['first_nous_s']), 'README.md'),
         ('`%d` / `%d` / `%d` / `%d` checks pass' % n, 'AGENTS.md'),
         ('over `%d` gold passages' % g['passages'], 'AGENTS.md'),
         ('`tl.TOTAL == %s` (`%s`)' % (T, L), 'AGENTS.md'),
         ('**Length:** `%s`' % L, 'docs/NOUS_LOGOS_NOUS_GUIDE.md'),
         ('| Length | `%s` = `%s` s |' % (L, T), 'docs/NOUS_LOGOS_NOUS_GUIDE.md'),
         ('| LOGOS | `%d` beats in `%d` scenes |' % (t['logos_beats'], t['logos_scenes']), 'docs/NOUS_LOGOS_NOUS_GUIDE.md'),
         ('| Checks | `%d` · `%d` · `%d` · `%d` |' % n, 'docs/NOUS_LOGOS_NOUS_GUIDE.md'),
         ('| Gold passages | `%d`, largest difference `%d` |' % (g['passages'], g['largest_difference']), 'docs/NOUS_LOGOS_NOUS_GUIDE.md'),
         ('**`%s` s = `%s`** | **`%s`** | **`%s`** |' % (T, L, f24, f60), 'docs/TIMELINE_AND_RENDER_BUDGETS.md'),
         ('| LOGOS (`LOGOS_LEN`) | `3:40` | `%g` s | `5,280`–`%s` |' % (t['logos_s'], format(t['second_bridge_frame_24fps'], ',')), 'docs/TIMELINE_AND_RENDER_BUDGETS.md'),
         ('**Final cut:** `v7.1`, `%s`' % L, 'docs/production_report.md'),
         ('`%d` / `%d` / `%d` / `%d` mathematical checks, `%d` gold passages' % (n + (g['passages'],)), 'docs/production_report.md'),
         ('| `%s` s, `%d` beats, `%d` scenes |' % (T, t['logos_beats'], t['logos_scenes']), 'docs/production_report.md')]
    for part, secs in t['parts_s'].items():
        c.append(('| %s | `%g` s (`%d:%02d`) |' % (part, secs, secs // 60, round(secs % 60)), 'docs/TIMELINE_AND_RENDER_BUDGETS.md'))
    if p:
        k = tuple(p['pops_by_kind'].get(x, 0) for x in ('designed', 'study', 'known'))
        s_ = '`%d` in all of LOGOS: `%d` designed cut, `%d` stepped readings inside motion studies, `%d` small known ones' % ((p['pops'],) + k)
        c += [(s_, 'README.md'), (s_, 'docs/production_report.md'),
              ('`%s` frames, `%d` pops, all in known beats' % (format(p['frames'], ','), p['pops']), 'docs/production_report.md')]
    return c


def check_docs(ev):
    bad = []
    for text, f in doc_claims(ev):
        p = os.path.join(REPO, f)
        if not os.path.exists(p) or text not in open(p, encoding='utf-8').read(): bad.append('%s does not say: %s' % (f, text))
    return bad


def load(d, n):
    p = os.path.join(d, n + '.json')
    return json.load(open(p)) if os.path.exists(p) else None


def main():
    mode = '--check' if '--check' in sys.argv else '--write' if '--write' in sys.argv else None
    if not mode: print(__doc__); sys.exit(2)
    names = [a for a in sys.argv[1:] if not a.startswith('--')] or CI
    failures = []
    tmp = tempfile.mkdtemp(prefix='nous-verify-')
    try:
        for n in names:
            print('%-9s ...' % n, end=' ', flush=True)
            try:
                result, run_ = SUITES[n]()
            except AssertionError as e:
                print('FAIL'); failures.append('%s: %s' % (n, e)); continue
            run_.update(versions())
            led = {'suite': n, 'command': 'make %s' % ('verify' if n in CI else 'verify-' + n.replace('_', '-')), 'result': result, 'run': run_}
            out_dir = EVIDENCE if mode == '--write' else tmp
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, n + '.json'), 'w') as f: json.dump(led, f, indent=1, ensure_ascii=False); f.write('\n')
            if mode == '--check':
                old = load(EVIDENCE, n)
                if old is None: failures.append('%s: evidence/%s.json is not committed (run make evidence)' % (n, n)); print('NEW'); continue
                if old['result'] != result: failures.append('%s: result drifted from evidence/%s.json' % (n, n)); print('DRIFT'); continue
            print('ok  (%s s)' % (run_['wall_s'] if not isinstance(run_['wall_s'], dict) else round(sum(run_['wall_s'].values()), 1)))
        if all(load(EVIDENCE, n) for n in ('timeline', 'aq', 'gold')):
            bad = check_docs({n: load(EVIDENCE, n) for n in ('timeline', 'aq', 'gold', 'pops_all')})
            print('docs      ...', 'ok' if not bad else 'FAIL'); failures += bad
    finally:
        for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
        os.rmdir(tmp)
    if failures:
        print('\n' + '\n'.join('FAIL ' + f for f in failures)); sys.exit(1)
    print('\nall checks pass')


if __name__ == '__main__':
    main()
