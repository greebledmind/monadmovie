# Build and render playbook

Recipes for setting up, changing and rendering the film. Each one ends with the check that proves it worked. Rules live in [`AGENTS.md`](../AGENTS.md); numbers live in [`TIMELINE_AND_RENDER_BUDGETS.md`](TIMELINE_AND_RENDER_BUDGETS.md).

---

## 1. Setup

```sh
make setup                      # python3 -m venv .venv; pip install -r requirements.txt
make verify                     # must end with "all checks pass"
```

**Fonts.** LOGOS is set in DejaVu Serif and DejaVu Sans Mono, the plates in Crimson Text. Use either route:

- **macOS:** `brew install --cask font-dejavu font-crimson-text`
- **Linux:** `apt install fonts-dejavu-core fonts-dejavu-extra` (the extra package has DejaVu Serif Italic), and Crimson Text (SIL OFL) from its upstream release

Or copy the `.ttf` files into `fonts/` at the repo root. `fonts/` is ignored by git.

`src/paths.py` searches `fonts/`, then the system folders. If a font is missing it falls back to Georgia or Courier New and records the swap in `paths.SUBSTITUTED`. The fallbacks lack `↦` and `⊕`, so **check that `paths.SUBSTITUTED == []` before any render meant to be seen.** `make stills` writes it to `evidence/stills.json` as `run.fonts_substituted`.

**ffmpeg** must be on the `PATH` for anything that writes a film.

---

## 2. The base frames of the first NOUS

The 640×360 build reads the first NOUS from `src/animatic/base.rgb`, raw frames at `24` fps (`2.4` GB, not in git). The base is **a render of `src/plates/nous2.py`**, not of any earlier film.

```sh
make base                       # nous2.py render → first_nous_1080.mp4 → scale 640×360 → base.rgb
```

With `NOUS_LIVE=1`, which `make film-live` and `make film-hd` use, the plates are drawn at each frame's true time and `base.rgb` is not needed.

---

## 3. Recipes

### 3.1 Change a caption or a beat's length

1. Edit the beat's row in `src/animatic/tl.py`, in `Q`. A row is `(seconds, 'kind', 'caption')`.
2. `make verify`. The timeline suite fails with `DRIFT` if the length changed. **That is intended.**
3. `make evidence`, then update every number in the docs that `verify.py` names (`docs ... FAIL` lists them).
4. Sound cues are keyed by `(scene, kind)` and read `tl`, so run `make verify-sound` too.

### 3.2 Add a beat to a scene

```python
# 1. tl.py: a row in the scene's beats
(14, 'xnew', 'One sentence, at most two lines at 596 px.'),

# 2. the scene's module: a function of (canvas, beat-local time) and a route by (n, kind)
def xnew(c, tb):
    assert <the mathematics this beat shows>          # every beat checks before it draws
    u = ss(0.0, 2.0, tb)                              # one easing: core.ss; one window: core.win
    k = step(tb / 1.5, 0.35)                          # counts step with core.step, never int()
    ...
BEATS[(5, 'xnew')] = xnew                             # logos_x; logos_y/logos_z use SCENES[n](c, kind, u, tb, tq)

# 3. a dissolve from the beat before and into the beat after, in seconds
XFADE[(5, 'xnew')] = (0.8, 0.8)
```

**Check:** `NOUS_AUDIENCE=1 python src/tools/pops.py 5:xnew 5:found` reports no pop in the new beat, and `python src/tools/caption_lines.py` reports `0`.

### 3.3 Change a carrier while keeping what is kept

```python
# core.carrier_swap(c, u, carriers, kept, hold=0.66): carriers dissolve beneath; kept is drawn last, at full strength
carrier_swap(c, u, [draw_dial, draw_water, draw_lattice], kept=draw_gold_reading)
# or, staged (logos_x): the first leaves, the kept part stands alone, the second arrives
g = stage(tb, 2.0, 6.0); swap(c, g, first=draw_water, second=draw_machine, kept=draw_gold)
```

**Check:** add the passage to `src/tools/test_gold.py` with `check(name, n, kind, us, kept_of)`, then run `make verify` and update the passage count in the docs.

### 3.4 Add a mathematical check

Add the function to `src/aq/<module>.py` and an `ok('statement', condition, 'note')` in its checks. Raise the expected count in `verify.suite_aq`, run `make evidence`, and update the counts in `README.md` and `AGENTS.md`.

### 3.5 Look at frames without rendering a film

```sh
cd src && python tools/sheet_build.py /tmp/sheet.jpg 4 5:xa0:0.5 8:xmodes:0.5 24:r5:0.9    # N:KIND:FRACTION or seconds
cd src/animatic && python render_hd.py still 2108.6 /tmp/one.png                         # one 1920×1080 frame, plates live
```

---

## 4. Rendering a film: milestones

| # | Milestone | Command | Done when |
|---|---|---|---|
| 1 | Checks pass | `make verify` | `all checks pass` |
| 2 | Fonts real | `make stills` | `run.fonts_substituted == []` |
| 3 | Sound | `make verify-sound` | `all sound checks pass`; `src/animatic/sketch.wav` written whole |
| 4 | Picture | `make film-live OUT=silent.mp4` (`24` fps) or `make film-hd OUT=hd.mp4 F1=160176` | the file is renamed from `*.part.mp4` |
| 5 | Mux | `ffmpeg -i silent.mp4 -i src/animatic/sketch.wav -map 0:v -map 1:a -c:v copy -c:a aac film.mp4` | the lengths agree (`44:29`) |
| 6 | Clean | `make clean` | no `*.part.mp4`, no caches |

**Ranges.** Frames run from `F0` to `F1`, where frame = film seconds × fps. Ranges can render side by side in separate processes and be joined with `ffmpeg -f concat -c copy`. Only the two NOUS ranges need `NOUS_LIVE=1` (see the reference for their frame numbers). LOGOS renders the same either way.

---

## 5. Debugging checklist

| Symptom | Likely cause | Fix |
|---|---|---|
| A run in a NOUS movement stutters into a hold | plates read from `base.rgb` (nearest frame) | render with `NOUS_LIVE=1` |
| Boxes instead of `↦` or `⊕` | font fell back to Georgia or Courier New | install DejaVu; check `paths.SUBSTITUTED` |
| Line breaks differ from an earlier render | skia on macOS sets DejaVu about `5%` narrower than on Linux | expected; run `caption_lines.py` on the machine that renders |
| `pops in a beat outside the recorded baseline` | a hard cut, a jump by `int()`, or a part appearing at a beat join | `XFADE` entry, `core.step`, or start the part inside the beat before |
| `test_gold` fails | something kept is drawn under a carrier, or faded with it | draw the kept layer last, at full strength (`carrier_swap`) |
| Flutter, a silent run, a click in the sound | a stretched recording; a tone cut while still sounding | `plate_sound.render` on the film's clock; let every tone close to nothing |
| `ImportError` for `core`, `tl` | the script was run without `src/paths.py` on `sys.path` | run through `make`, or from `src/` as shown above |
| `FileNotFoundError: font …` | neither the font nor its fallback was found (common on Linux) | install the fonts (§1) |
| Shimmer under a slow zoom | one pixel per cell with nearest sampling | draw `3×3` per cell with mipmaps (as `logos_z` does) |
