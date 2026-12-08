# AGENTS.md: rules for coding agents

Read this first. `README.md` is for humans; `docs/` explains *why*. This file says *what to do*. Every command goes through the `Makefile`; CI runs `make verify`.

---

## Invariants (MUST hold after every change)

| # | Invariant | Predicate | Checked by |
|---|---|---|---|
| 1 | **The film's mathematics holds** | `32` / `37` / `41` / `28` checks pass in `aq/tests.py`, `paper_checks.py`, `ext.py`, `machines.py` | `make verify` → `evidence/aq.json` |
| 2 | **Gold never dims or moves while a carrier changes** | over `16` gold passages, the largest difference is `≤ 2` of `255` where the kept layer is opaque | `tools/test_gold.py` → `evidence/gold.json` |
| 3 | **No new single-frame pops** | every pop (`> 500` px changing `> 48` levels, standing alone) falls in a beat of `verify.KNOWN_POPS` and the counts equal the ledger; Part VI has `0` | `tools/pops.py` → `evidence/pops.json` |
| 4 | **No caption runs past two lines** | `captions_over_two_lines == 0` at `596` px, `12.5` pt | `tools/caption_lines.py` → `evidence/captions.json` |
| 5 | **The schedule is what the docs say** | `tl.TOTAL == 2669.6` (`44:29`); every ledger `result` equals the committed one | `verify.py --check` |
| 6 | **Every beat asserts its mathematics before it draws** | the top-level `assert`s in `logos_x.py`, `logos_y.py`, `logos_z.py`, `seeds.py`, `proto/p*.py` stay; importing them is a check | import |
| 7 | **The sound has its own clock** | `sound.SR == 22050`; the picture's frame rate never enters `sound.py` or `plate_sound.py` | `make verify-sound` (local) |
| 8 | **A film to be shown draws its plates live** | NOUS ranges built with `NOUS_LIVE=1` (`make film-live`, `make film-hd`) | by construction |
| 9 | **One easing, one window** | motion uses `core.ss` and `core.win`; counts step by `core.step` / `core.blink`; dissolves by `core.xfade` | review |
| 10 | **Fixed colour roles** | `GOLD` kept · `CYAN` active state · `SILVER` carrier and construction · `VIOLET` a setting · `WARM` a failed rule | review |
| 11 | **`plate_sound.py` follows `plates/audio2.py`** | change both together; the `port` sound check compares them | `make verify-sound` |

## Visual grammar: one behaviour per kind of relation

| Relation | Behaviour | Example beat |
|---|---|---|
| identity | **stays where it is, at full strength** | gold copy in `xmem` |
| invertible re-expression | **travels, and travels back** | dots to the table and back in `xkinds` |
| reading (projection) | **merges what it cannot tell apart; does not come back** | three gold classes in `xkinds` |
| contraction | **gold arrows step over a ghost of the whole** | end of `xkinds` |
| failed contraction | **the gold rule turns `WARM`, a wire is drawn** | `xa0f` |
| structural correspondence | **a gold line between two forms that keep their places** | `arch` |
| change of carrier | **the first leaves, the kept part stands alone, the second arrives** | `core.carrier_swap`, `logos_x.stage` |

## Forbidden patterns

| Forbidden | Why (evidence) | Mandatory replacement |
|---|---|---|
| Stretching recorded sound with ffmpeg `atempo` | `7–43%` flutter; factors `< 0.5` fail silently (a `10` s silent run in v6) | `plate_sound.render` on the picture's clock |
| Reading plates from `base.rgb` where a run eases into a hold | repeated frames: stutter | `NOUS_LIVE=1` |
| Building `base.rgb` from the film in `source/` | that is an earlier cut (captions, torus in Plate V) | `make base` (renders `plates/nous2.py`) |
| Rule 30 or its second-order form as the last automaton | not one-to-one on a ring (`223` of `256`); the second-order form is another automaton with a regular figure (compresses to `0.15`) | `machines.rule158r_step` (`158R`, `0.68`) |
| Stepping a count by `int()` | hands and lamps jump | `core.step`, `core.blink`, `logos_x.steps` |
| Hard cuts or plain cross-fades between beats | the shared picture dips | `core.xfade` via an `XFADE` entry |
| One pixel per cell, nearest sampling, under a zoom | shimmer across thousands of pixels | `3×3` px cells with mipmaps (`logos_z`) |
| Cross-fading two gold cards | breaks invariant 2 | a new picture (`xrev`) |
| Morphing things that only correspond | a morph asserts identity | a cut with a dashed `SILVER` ghost, or label "an analogy" |
| A latch or memory built by feedback | not in the paper | `A14(c)` exchange and `A20(d)` carriers |
| A caption the paper does not support | the film makes no new mathematical claim | narrow it, keep its conditions ("to leading order", "ideal") |
| Questions or prompts to the viewer, a voice, status words ("untested", "predicted") | production decisions | text only, question-form titles only |
| Performance, benchmark or hardware figures on screen | production decision | none |
| `diff3 -m` to merge `tl.py` or `logos_c.py` | it truncated both files silently | `git merge` and a manual read |

## What you are doing → exactly what to use

| Task | Use | Cost | Verified by |
|---|---|---|---|
| Change a caption or a beat's length | the beat row in `tl.Q`, then **`make evidence`** and update the numbers the docs cite | `< 1` min | `make verify` |
| Add a beat to an existing scene | a row in `tl.Q`; a drawing in the scene's module, routed by `(n, kind)` (`logos_x.BEATS`, `logos_y`/`logos_z` `SCENES`) | minutes | `tools/pops.py N:a N:b` over the beat |
| Change a carrier | `core.carrier_swap` or `logos_x.stage` + `swap`; add the passage to `tools/test_gold.py` | minutes | `make verify` |
| Look at frames | `src/tools/sheet_build.py` (contact sheet by beat) or `render_hd.py still T out.png` | seconds | eye |
| Preview a range | `make film F0=… F1=… OUT=…` (needs `base.rgb`) | LOGOS draws at about `150` frames/s before encoding (`evidence/pops_all.json`, `run.wall_s`) | eye |
| Film to be shown | `make film-live` or `make film-hd`, then `make sound` and mux (playbook) | slow: plates drawn live | eye and ear |
| Change sound | `sound.py` cues keyed by `(scene, kind)`; plates via `plate_sound.py` | see `evidence/sound.json` | `make verify-sound` |
| New mathematics | a function plus `ok(...)` checks in `aq/`; raise the count in `verify.py` and the docs | minutes | `make test-aq` |

## Toolchain guardrails

- Python `3.12` with `requirements.txt` pinned; **`make setup`** makes `.venv`. No new packages.
- **Run from the repo root through `make`.** Scripts find each other through `src/paths.py`; never hard-code a path.
- Fonts: DejaVu Serif and Sans Mono, Crimson Text; installed or put in `fonts/`. Stand-ins lack `↦` and `⊕`: **no render meant to be seen without the real fonts** (`paths.SUBSTITUTED` must be empty).
- Never commit `*.rgb`, `*.wav`, `*.mp4`, `outputs/`, `source/`, `fonts/*.ttf`.

## Verification loop

1. `make verify`. All suites `ok`, `docs ... ok`.
2. If a result changed **on purpose**: `make evidence`, update every doc number it names, `make verify` again.
3. Sound or plates touched: `make verify-sound`. Whole of LOGOS touched: `make verify-pops-all`.
4. Pictures touched that the README shows: `make stills`.
5. **`make clean`** last.

## Reading list

1. `docs/NOUS_LOGOS_NOUS_GUIDE.md` (what the film is and why, vocabulary)
2. `docs/BUILD_AND_RENDER_PLAYBOOK.md` (recipes, debugging)
3. `docs/TIMELINE_AND_RENDER_BUDGETS.md` (scene table, budgets, presets)
4. `docs/production_report.md` (every campaign, including what failed)
