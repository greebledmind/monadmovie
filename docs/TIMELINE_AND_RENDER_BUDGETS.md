# Timeline and render budgets

Reference tables for the current cut (`v7.1`). **Generators:** the schedule is `tl.Q`, flattened by `tl.logos_schedule()` into `tl.LOGOS`. Every number here is read from [`evidence/timeline.json`](../evidence/timeline.json), which `src/tools/verify.py` (timeline suite) writes. `make verify` fails if they disagree.

---

## 1. The film in five segments

| Segment | Starts | Length | Frames at `24` fps | Frames at `60` fps |
|---|---|---|---|---|
| first NOUS (`N1_LEN`) | `0:00` | `214` s | `0`–`5,136` | `0`–`12,840` |
| bridge (`BRIDGE`) | `3:34` | `6` s | `5,136`–`5,280` | `12,840`–`13,200` |
| LOGOS (`LOGOS_LEN`) | `3:40` | `2166.6` s | `5,280`–`57,278` | `13,200`–`143,196` |
| bridge | `39:46.6` | `6` s | `57,278`–`57,422` | `143,196`–`143,556` |
| second NOUS (`N2_LEN`) | `39:52.6` | `277` s | `57,422`–`64,070` | `143,556`–`160,176` |
| **total** (`tl.TOTAL`) | | **`2669.6` s = `44:29`** | **`64,070`** | **`160,176`** |

Frame = film seconds × fps. **Render the NOUS ranges with `NOUS_LIVE=1`** (`0`–`5,280` and `57,278`–`64,070` at `24` fps); LOGOS renders the same either way.

---

## 2. LOGOS by part

| Part | Length |
|---|---|
| prologue | `74` s (`1:14`) |
| I | `344` s (`5:44`) |
| II | `308.4` s (`5:08`) |
| III | `261.6` s (`4:22`) |
| IV | `326.6` s (`5:27`) |
| V | `434` s (`7:14`) |
| VI | `418` s (`6:58`) |


## 3. LOGOS by scene (play order)

Scene ids are not in play order. Start times are film time (`tl.T_LOGOS` + the scene's start in LOGOS).

| Scene | Part | Title | Starts (film) | Length | Beats | Beat kinds |
|---|---|---|---|---|---|---|
| `0` | prologue | — | `3:40.0` | `74` s | `5` | `p1` `p2` `p3` `p4` `p5` |
| `1` | I | What is the least that can be told apart? | `4:54.0` | `22` s | `4` | `title` `case` `found` `open` |
| `2` | I | What do distinctions make together? | `5:16.0` | `64` s | `7` | `title` `case` `show` `seedA` `xreg` `found` `open` |
| `3` | I | How large does a description become? | `6:20.0` | `40` s | `5` | `title` `show` `seedB` `found` `open` |
| `4` | I | What does a reading keep? | `7:00.0` | `46` s | `6` | `title` `case` `hold` `show` `found` `open` |
| `5` | I | When can what is kept evolve by itself? | `7:46.0` | `172` s | `14` | `title` `case` `hold` `show` `show2` `seedC` `xa0` `xa0f` `show3` `xcrt` `show4` `xkinds` `found` `open` |
| `6` | II | What motion returns to itself? | `10:38.0` | `99` s | `8` | `title` `case` `hold` `show` `show2` `xves` `found` `open` |
| `7` | II | What turns it, and what only presses on it? | `12:17.0` | `51` s | `7` | `title` `case` `hold` `show` `show2` `found` `open` |
| `8` | II | How do many parts fall into order, and what reveals it? | `13:08.0` | `158.4` s | `11` | `title` `case` `hold` `show` `show3` `xex` `xsim` `show2` `xmodes` `found` `open` |
| `9` | III | Where does a continuous motion make a discrete decision? | `15:46.4` | `104.6` s | `7` | `title` `show` `xgate` `tree` `seedD` `found` `open` |
| `10` | III | Can it compute without forgetting? | `17:31.0` | `118` s | `10` | `title` `case` `xctl` `show` `xmem` `cards` `xrev` `seedE` `found` `open` |
| `11` | III | Does the answer depend on the material? | `19:29.0` | `39` s | `6` | `title` `case` `show` `xfde` `found` `open` |
| `12` | IV | What does a return carry? | `20:08.0` | `286.6` s | `13` | `title` `b1` `b2` `b3` `b4` `b5` `b6` `b7` `b8` `b9` `b10` `b11` `b12` |
| `17` | IV | — | `24:54.6` | `40` s | `4` | `t1` `t2` `ti` `t3` |
| `14` | V | How much must be seen from outside? | `25:34.6` | `103` s | `4` | `title` `xo14` `v7` `open` |
| `15` | V | Must every candidate be tried? | `27:17.6` | `116` s | `4` | `title` `xo15` `v8` `open` |
| `16` | V | Can many hold one space and one record? | `29:13.6` | `109` s | `4` | `title` `xo16` `v9` `open` |
| `18` | V | Can a total be kept exactly? | `31:02.6` | `33` s | `4` | `title` `cons` `found` `open` |
| `19` | V | What names the ways a network closes? | `31:35.6` | `35` s | `3` | `title` `cyc` `found` |
| `13` | V | The whole, once more | `32:10.6` | `14` s | `1` | `recap` |
| `20` | V | — | `32:24.6` | `24` s | `1` | `arch` |
| `21` | VI | What is a machine, in general? | `32:48.6` | `70` s | `6` | `title` `tm1` `tm2` `tm3` `found` `open` |
| `22` | VI | What makes a machine general? | `33:58.6` | `81` s | `6` | `title` `uni1` `uni2` `uni3` `found` `open` |
| `23` | VI | Can one computation take two arrangements? | `35:19.6` | `127` s | `8` | `title` `ca1` `ca2` `ca3` `ca4` `ca5` `found` `open` |
| `24` | VI | What can one small rule make? | `37:26.6` | `140` s | `8` | `title` `r1` `r2` `r3` `r4` `r5` `r6` `ret` |

---

## 4. The second NOUS: holds

Each hold runs three windows: illumination (plate dimmed to `0.12`), one line of notation (plate at `0.40`), then withdrawal while the gold part travels to the spine. Runs ease out of and into holds over `tl.EASE = 2.0` s (`tl.n2_run`). Source: `tl.N2_SEGS`.

| Plate | Hold | Starts (film) | Length |
|---|---|---|---|
| `I` | `D1` | `40:02.6` | `10` s |
| `II` | `D2` | `40:22.6` | `12` s |
| `III` | `D3` | `40:52.6` | `10` s |
| `IV` | `D4` | `41:28.6` | `12` s |
| `V` | `D5a` | `41:50.6` | `10` s |
| `V` | `D5b` | `42:06.6` | `6` s |
| `VI` | `D6` | `42:30.6` | `14` s |
| `VII` | `D7` | `42:58.6` | `11` s |
| `VIII` | `D8` | `43:24.6` | `16` s |
| `IX` | `D9a` | `43:52.6` | `9` s |
| `IX` | `D9b` | `44:04.6` | `9` s |
| `IX` | `END` | `44:21.6` | `8` s |

---

## 5. Presets

| Preset | Size | fps | Plates | Band | Make target | Environment |
|---|---|---|---|---|---|---|
| working | `640×400` | `24` | `base.rgb` | production band (scene, beat, notes) | `cd src/animatic && python build.py F0 F1 out.mp4` | — |
| audience | `640×360` | `24` | `base.rgb` | none | `make film` | `NOUS_AUDIENCE=1` |
| audience, live | `640×360` | `24` | drawn live | none | `make film-live` | `NOUS_AUDIENCE=1 NOUS_LIVE=1` |
| HD | `1920×1080` | `60` | drawn live | none | `make film-hd` | set by `render_hd.py` |
| still | `1920×1080` → `1280×720` JPEG | — | drawn live | none | `make stills` | set by `render_hd.py` |
| sound | `22,050` Hz stereo | — | `plate_sound.py` | — | `make sound` | — |

`NOUS_ANNOTATE=1` turns on the plates' analytical layer in `plates/nous2.py`. The animatic draws its own notation and does not use it.

---

## 6. Budgets (measured)

| Quantity | Value | Source |
|---|---|---|
| Raw base frames | `640 × 360 × 3` bytes × `3,600` frames (`150` s of plates at `24` fps, mapped onto the first NOUS by `tl.n1_old`) = `2,488,320,000` bytes | `make base`; size of `src/animatic/base.rgb` (not in git) |
| LOGOS drawn without encoding | `51,998` frames in `339` s (about `150` frames/s) | `evidence/pops_all.json`, `run.wall_s` |
| CI pop stretches | `22,166` frames in `146` s | `evidence/pops.json` |
| `aq` checks | `12.7` s for all four | `evidence/aq.json` |
| Gold check | `2.5` s | `evidence/gold.json` |
| Sound sketch, whole film | `36` s to render (`make sound`); `63` s to check | `time make sound`; `evidence/sound.json` |
| Nine stills, drawn live at `1920×1080` | `3.6` s | `evidence/stills.json` |

Wall times are from one Apple-silicon Mac and are recorded, never compared.

---

## 7. Colour roles

| Name (`core.py`) | RGB | Role |
|---|---|---|
| `GOLD` | `#C9A45C` | what is kept; never cross-fades or moves during a change of carrier |
| `CYAN` | `#7FE3E6` | active state |
| `SILVER` | `#C4CED0` | carrier and construction; dashed ghosts |
| `VIOLET` | `#A88CE0` | a setting (a bias, a parameter) |
| `WARM` | `#E08A5A` | a failed rule (`xa0f`) |
| `INK` | `#0A1417` | ground |

## 8. Motion primitives

| Primitive | File | Does |
|---|---|---|
| `ss(a, b, t)` | `core.py` | the one easing (smoothstep from `a` to `b`) |
| `win(t, a, b, f)` | `core.py` | the one window: in, hold, out |
| `xfade(c, f, old, new)` | `core.py` | a dissolve in which what both pictures share does not dip |
| `step(x, d)`, `blink(x, d)` | `core.py` | a count that rests, then moves, eased |
| `carrier_swap(c, u, carriers, kept)` | `core.py` | carriers dissolve in order; `kept()` drawn last, at full strength |
| `TEXT_GAIN` | `core.py` | gates every word inside a second-NOUS disclosure |
| `stage(tb, t0, t1)`, `swap(c, g, first, second, kept)` | `logos_x.py` | a staged change of carrier; the kept part stands alone between |
| `steps`, `cell`, `roll`, `pulse`, `strata` | `logos_x.py` | eased steps; a cell; a value rolling on; a dot along a wire; the three words |
| `n2_run(s, t)` | `tl.py` | runs that ease out of and into holds |
