# Production report: animatic v3 to v7.1

**Period:** 6–7 December 2026 · **Final cut:** `v7.1`, `44:29` · **Ledgers:** `evidence/*.json`

> [!IMPORTANT]
> **Verdict.** `v7.1` is the current cut. Every automated check passes: `32` / `37` / `41` / `28` mathematical checks, `16` gold passages, `0` captions over two lines, the sound checks, and a pop baseline that accounts for every single-frame change. **What no check covers:** nobody has watched `v6.2`, `v7` or `v7.1` in motion or listened to their sound. Pacing, legibility at playback size, and the sound by ear are unjudged.

The film was built in campaigns, one per brief or request. Each section below gives what was asked, what was built, what failed on the way, and what was measured. Numbers marked *historical* were measured at the time on films that are not in this repository. No target re-derives them; they are kept as the record.

---

## 1. Lengths by version

| Version | Campaign | Length | Frames at `24` fps |
|---|---|---|---|
| `v3` | the inherited animatic | `31:09` | — |
| `v3.1` | prompts and status notes removed | `30:15` | — |
| `v4` | the continuation: carriers, studies in, second NOUS restaged | `31:35` | `45,480` |
| `v5` | architecture strand: seven expression beats | `33:29` | `48,216` |
| `v5.1` | motion findings 6–13 folded in; shorter ensemble hold | `33:17` | `47,930` |
| `v5.2` | six production decisions on the strand | `33:52` | `48,782` |
| `v6` | architecture as expression (brief 24) | `37:23` | `53,834` |
| `v6.1` | sound repaired (picture of `v6`) | `37:23` | `53,834` |
| `v6.2` | `v5.2` and `v6.1` made one | `37:31` | `54,038` |
| `v7` | the final culmination: Part VI | `44:29` | `64,070` |
| `v7.1` | Part VI ends on `158R` | `44:29` | `64,070` |

*Historical, except `v7.1`, which `evidence/timeline.json` re-derives.*

---

## 2. v3 → v4: the continuation

**Asked:** that computation, shown as one structure across carriers, govern the film; that viewer prompts and status notes go; that the strongest motion studies come in; that the second NOUS return the whole journey.

**Built:**
- `core.carrier_swap` holds the kept (gold) layer at full strength while carriers dissolve beneath it. The prologue goes dial → water → lattice, and scene `11` is one exchange on three carriers.
- Studies 1–5 are played inside LOGOS as clips (`logos_v.Clip`), with their prompts removed. Study 5 is now the `A12` read in beat `b7`.
- Scene `17`, the passage from `A12` to Part V, is three beats, `t1` `t2` `t3`. `t3` is a designed cut with a dashed ghost.
- The second NOUS gives every hold three windows: illumination, one line of notation, withdrawal (`core.TEXT_GAIN`). A gold figure of eleven parts grows on a vertical spine.
- `tools/test_gold.py` was added.

**Failed or rejected on the way:**

| What | Why it failed | What replaced it |
|---|---|---|
| `base.rgb` rebuilt from the film in `source/` | that film is an earlier cut (captions, corner notation, a torus in Plate V) | `base.rgb` rendered from `plates/nous2.py` (`make base`) |
| The prologue's lattice fading together with its gold tick | `test_gold` failed: difference `181` | the lattice falls back and the gold stays: difference `1` |
| "about `120` returns", "`0.28` of the spread" in study 5 | this production's model, not the paper | removed |
| The parity cube inside the film; the NOT reading of study 3 | an analogy, and a production derivation | left out of the film; kept as checks in `aq/tests.py` |
| A `825` Hz tone through the first NOUS | it was the sound of the gold mark, which the first NOUS no longer shows | removed |
| Seed ghosts at the Part V entries | the shapes differ (a `4×4` table against two strips of eight), so a ghost lands on nothing | the return is named in the caption |

**Review:** one independent read-only review found `7` important and `14` minor issues. All the important ones were fixed. Minors `9`, `12`, `13`, `17`, the first part of `18`, and part of `20` were closed later (§6). **Still open:** `10`, `11`, the rest of `14`, `15`, `16`, the rest of `18`, the rest of `20` (unreachable code), and `21` (a faint "FIGURA II" under Plate I's second hold).

---

## 3. The motion audit (plans 001–005, findings 6–13)

**Method:** a frame-by-frame scan of the `v4` audience cut, all `45,482` frames, counting pixels that change by more than `48` levels from one frame to the next. *Historical:* over LOGOS, `192` single-frame pops before plans 001–005 and `167` after. There is no flashing: the largest change of mean brightness in a single frame anywhere in the film was `7.7` levels of `255`. That scan is now `src/tools/pops.py`.

| Plan / finding | Fault | Fix |
|---|---|---|
| `001` | notation lines cut off while their caption fades | the notation fades with its caption |
| `002` | hard cut on each side of a seed | the pictures on either side dissolve with the seed |
| `003` | the header and corner map jump at a scene change | they cross-fade |
| `004` | plates read from `base.rgb` stutter in a run that eases into a hold | `NOUS_LIVE=1`: plates drawn at each frame's true time |
| `005` | water parcels jump between the samples of a turn | parcels read between samples (`nous_panels.along`) |
| `6` | hard cuts between beats | `core.xfade`, where what both pictures share does not dip; `t3` stays a cut |
| `7` | stepping hands, lamps and rows jump (`int()`) | `core.step`, `core.blink` |
| `8` | the outgoing picture freezes under a dissolve | its clock runs on |
| `9`, `12` | runs stop dead into holds | `tl.n2_run`, eased over `EASE = 2.0` s |
| `10`–`13` | the second bridge's horizon; parts popping at beat joins; the spine's folds | each fixed in place |

### Pops: the current baseline

The whole of LOGOS (`51,998` frames) has `109` in all of LOGOS: `1` designed cut, `94` stepped readings inside motion studies, `14` small known ones. Source: `evidence/pops_all.json`, from `make verify-pops-all`.

| Kind | Beats | Why it stays |
|---|---|---|
| designed | `17:t3` | the cut into Part V's bare boundary |
| study | `8:show3` (study 3), `9:show` (study 4), `12:b7` (study 5), `14:v7`, `15:v8`, `16:v9` (studies 7–9) | each is a reading that steps: a row, a count or a candidate changes at once, by design |
| known | `0:p1`, `2:show` (the cube grows), `2:seedA`, `5:show2`, `12:b12` | `500`–`1,207` px, recorded since `v5` and not judged harmful in stills; they need a viewing in motion |

**Part VI has none.** CI renders four stretches (`evidence/pops.json`) and fails on any pop in a beat outside this baseline.

---

## 4. v5–v5.2: the architecture strand (brief 23)

**Asked:** that computer architecture grow out of each demonstration. The relation stays on screen while the carrier leaves and the machine arrives.

**Built:** seven expression beats in `logos_x.py` (`xreg`, `xa0`, `xcrt`, `xex`, `xmodes`, `xgate`, `ti`), and the shared vocabulary `stage`, `swap`, `strata`, `cell`, `roll`, `steps`, `pulse`. Scene `8` was reordered so that study 3 comes before the ring.

**Six production decisions** (answered 7 December, built as `v5.2`):
1. The length was approved.
2. Scene `8` asks "How do many parts fall into order, and what reveals it?"
3. The three words appear one at a time in `xreg`, are kept in `xmodes`, and are removed elsewhere.
4. The fifth junction is dashed and named as a drawing of $(t - y)/2$, with the paper's arithmetic in gold beside it.
5. Part V opens from the instruments (`xo14`, `xo15`, `xo16`).
6. The second NOUS recognizes the architecture through the eleven parts it already has (`logos_x.n2_expr`). There is no twelfth part.

**Failed on the way:** `diff3 -m` silently truncated both files it merged (`tl.py`, `logos_c.py`). Both sides of a merge dissolved out of `xcrt` into `show4`, so the picture would have gone and come back. The strand's entry was removed.

---

## 5. v6–v6.1: architecture as expression (brief 24) and the sound repair

**Built (`v6`):** `logos_y.py` with the beats `xa0f`, `xkinds`, `xves`, `xsim`, `xctl`, `xmem`, `xrev`, `xfde`, and scenes `18` (a total kept exactly, `A24(b)`), `19` (cycles as independent digits, `A26(a)`) and `20` (`arch`). Rulings:
- **No latch:** memory by feedback is not in the paper.
- **`xrev` is a new picture:** two gold cards may not fade.

**The sound repair (`v6.1`).** Each fault was measured in `sketch.wav` before anything was changed:

| Fault | Measured | Cause |
|---|---|---|
| flutter on the drone | `7–43%` of its level (the recording itself: `0.4%`) | the recording cut into pieces and stretched with ffmpeg `atempo` |
| a silent run | `10` s with no plate track | `atempo` refuses factors below `0.5`; it asked for `0.38`, and the error went unread |
| seams | a dip at every join; a `6–16` dB step at every hold | `40` ms fades between pieces; a substitute drone in holds |
| clicks | tones cut while still at `5–20%` | decaying tones stopped at their nominal length |
| the end | the last tone at full level | no closing fade |

**Fix:** `plate_sound.py` renders `plates/audio2.py` on any clock, sample by sample, through the picture's own time map. Nothing is stretched. Every tone closes to nothing, the film fades over its last `3` s, and `sketch.wav` is written whole or not at all. On the plates' own clock it reproduces the original track: correlation above `0.99`, level within `0.2` dB. *Historical, measured in the encoded film:* flutter `0.34 → 0.003`, the silent run `−34 → −22` dB, the largest step at a join `16 → 2` dB. **The frame rate was not the cause.** The sound has its own `22,050` Hz clock.

---

## 6. v6.2: one version

The two lines of work overlapped in ways git could not see. Production decisions 5 and 6 settled each overlap:
- `v6`'s `from` panels went (Part V opens through `xo14`–`xo16`).
- `v6`'s five overlapping second-NOUS counterparts and its twelfth gold part went.
- Plate V's table as two registers became a seventh moment of `n2_expr` (`D5a`).
- Double dissolves out of `xmem` and `arch` were removed.
- The sound's clock was rebuilt from `tl.n2_run`, so it eases with the picture.

At the time: `test_gold` `16` passages, largest difference `1`; the sound checks passed (flutter `0.001`, largest join step `1.4` dB).

---

## 7. v7–v7.1: the final culmination (brief 25)

**Built:** Part VI, "What can one architecture compute, and make?", scenes `21`–`24` (`418` s), placed after the synthesis and before the second bridge. Its mathematics is the brief's, not the paper's, and is built and checked in `aq/machines.py`. The guide §5 summarises it.

**Failed or rejected on the way:**

| What | Why | What replaced it |
|---|---|---|
| Rule 30's second-order form as the figure taken back (`v7`) | it is another automaton: it agrees with Rule 30 for one generation, then grows a regular figure (compresses to `0.15`) | `158R`, chosen from all `128` second-order rules that keep an empty row empty, by compressibility (`0.68`, against Rule 30's `0.71`) |
| Saying "Rule 30 cannot be taken back" | true only on a ring (`223` of `256`). On an empty row, a sweep from the empty side undoes it | the film says neither; the sweep is sequential and is not used |
| One pixel per cell, nearest sampling, under a slow zoom | shimmer across thousands of pixels in the zoom's last frames | `3×3` px per cell with mipmaps |
| `v7`'s `ret` beat | `3` pops where the bright pair of rows first moved | `v7.1`: `0` |
| Bare "reversible" | it has three senses (an erasure-free machine, a one-to-one function, a rule with a local inverse) | the captions keep them apart |

**Corrected record:** `158R`'s tape machine has `19,832` rules for three generations on eleven cells (`aq/machines.py`, last check). An earlier note said 21 cells; the code is right. The machines count is `28` in `v7.1` (`21` in `v7`).

---

## 8. Audit ledger

| Ledger | Command | Result | Wall time |
|---|---|---|---|
| `evidence/aq.json` | `make test-aq` | `32` / `37` / `41` / `28` | see `run.wall_s` |
| `evidence/gold.json` | `make verify` | `16` passages, largest difference `1` | " |
| `evidence/captions.json` | `make verify` | `0` over two lines | " |
| `evidence/pops.json` | `make verify` | CI stretches, against the baseline | " |
| `evidence/pops_all.json` | `make verify-pops-all` | `51,998` frames, `109` pops, all in known beats | " |
| `evidence/timeline.json` | `make verify` | `2669.6` s, `156` beats, `25` scenes | " |
| `evidence/sound.json` | `make verify-sound` | all checks | " |
| `evidence/stills.json` | `make stills` | nine stills, sha256 each | " |

Each ledger records the sha256 of the sources it checked (`run.sources_sha256`) and the package versions. Re-run the command, and `verify.py --check` compares your `result` with the committed one.
