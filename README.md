# NOUS – LOGOS – NOUS

**A film in three movements, drawn entirely by code, that tells how a closed circulation of water can read, write and compute, and then sees the same structure again.** The first NOUS is perception (nine plates, no notation). LOGOS is understanding: six parts that each ask one question, from how distinctions make states to what one reversible rule can make. The second NOUS returns to the plates, which are now recognized, and a gold figure gathers what was kept.

> **Coding agents: read [`AGENTS.md`](AGENTS.md) first.** It holds the invariants, the forbidden patterns and the verification loop.

| | | |
|---|---|---|
| ![First NOUS](docs/stills/01-first-nous.jpg) | ![Part I](docs/stills/02-part-i-cube.jpg) | ![Part I, as a machine](docs/stills/03-part-i-machine.jpg) |
| ![Part II](docs/stills/04-part-ii-water.jpg) | ![Part III](docs/stills/05-part-iii-reversible.jpg) | ![Part IV](docs/stills/06-part-iv-return.jpg) |
| ![Part V](docs/stills/07-part-v-shared.jpg) | ![Part VI](docs/stills/08-part-vi-158r.jpg) | ![Second NOUS](docs/stills/09-second-nous.jpg) |

*Frames of animatic `v7.1`, drawn by `make stills`; their film times and sha256 are in [`evidence/stills.json`](evidence/stills.json).*

---

## Headline results

| Claim | Value | Source |
|---|---|---|
| Length of the current cut | **`44:29`** (`2669.6` s) | `tl.TOTAL` → [`evidence/timeline.json`](evidence/timeline.json) |
| Frames | `64,070` at `24` fps · `160,176` at `60` fps | same |
| Mathematics behind the pictures | **`32` / `37` / `41` / `28`** checks pass (models · paper · A20–A26 reconstructions · machines) | `make verify` → [`evidence/aq.json`](evidence/aq.json) |
| Gold, the kept layer, never dims or moves during a change of carrier | **`16` gold passages**, largest difference `1` of `255` | [`evidence/gold.json`](evidence/gold.json) |
| Single-frame pops are all accounted for | `109` in all of LOGOS: `1` designed cut, `94` stepped readings inside motion studies, `14` small known ones; `0` in Part VI | `make verify-pops-all` → [`evidence/pops_all.json`](evidence/pops_all.json) |
| No caption longer than two lines | `0` | [`evidence/captions.json`](evidence/captions.json) |
| Sound on its own clock: no flutter, seam, click or missing run | all checks pass (local) | `make verify-sound` → [`evidence/sound.json`](evidence/sound.json) |

Every number above is rewritten by `make evidence` and compared by `make verify`. CI fails if the code, a ledger or this table stops agreeing.

## How it is built

```mermaid
flowchart LR
  subgraph plates["src/plates"]
    N2["nous2.py<br/>nine plates"] --> A2["audio2.py<br/>the plates' sound"]
  end
  subgraph aq["src/aq"]
    M["aq.py · ext.py · machines.py<br/>models, checked"]
  end
  TL["animatic/tl.py<br/>schedule: scenes, beats, captions"]
  N2 -- "make base" --> BR["base.rgb<br/>640×360 frames"]
  N2 -- "NOUS_LIVE=1" --> NP
  BR --> NP["nous_panels.py<br/>first and second NOUS"]
  M --> LG["logos_c · logos_x · logos_y · logos_z<br/>LOGOS, Parts I–VI"]
  TL --> NP & LG
  NP & LG --> B["build.py (640×360, 24 fps)<br/>render_hd.py (1920×1080, 60 fps)"]
  TL --> S["sound.py + plate_sound.py<br/>22,050 Hz, its own clock"]
  A2 -.-> S
  B --> F(["ffmpeg mux → film"])
  S --> F
```

Each LOGOS beat checks its mathematics with `assert`s before it draws. The motion studies in `src/proto/` (`p1`–`p9`) are standalone films that LOGOS plays as clips.

## Film card

| | |
|---|---|
| Title | NOUS – LOGOS – NOUS (animatic) |
| Version | `v7.1` |
| Length | `44:29`: first NOUS `214` s · bridge `6` s · LOGOS `2166.6` s · bridge `6` s · second NOUS `277` s |
| Formats | audience `640×360` at `24` fps; `1920×1080` at `60` fps (`render_hd.py`) |
| Text | captions only, no voice; DejaVu Serif and DejaVu Sans Mono (LOGOS), Crimson Text (plates) |
| Sound | synthesized, `22,050` Hz, from `sound.py` and `plate_sound.py` |
| Sources | the Aquarius paper (`A0`–`A26`, not included) and, for Part VI, the brief's own mathematics (`src/aq/machines.py`) |
| Not included | the paper, the rendered films, the raw frames (`base.rgb`, `2.4` GB) |
| Licence | code MIT ([`LICENSE`](LICENSE)); docs, stills, evidence and film CC BY-NC-SA 4.0 ([`LICENSE-CONTENT`](LICENSE-CONTENT)) |

## Quickstart

```sh
make setup      # .venv with numpy, scipy, sympy, skia-python, Pillow (pinned in requirements.txt)
make verify     # every CI check; compares with evidence/ and with the numbers in these docs
make stills     # nine frames drawn live at 1920×1080 (needs the fonts, see the playbook)
make help       # every target
```

You need Python `3.12` and, for films, `ffmpeg`. Building and rendering are covered in [`docs/BUILD_AND_RENDER_PLAYBOOK.md`](docs/BUILD_AND_RENDER_PLAYBOOK.md).

## Repo map

```text
README.md  AGENTS.md  CLAUDE.md      entry points: humans, coding agents, a pointer to AGENTS.md
LICENSE  LICENSE-CONTENT             MIT for code; CC BY-NC-SA 4.0 for everything else
Makefile  requirements.txt           the single interface; pinned packages
docs/
  NOUS_LOGOS_NOUS_GUIDE.md           guide: what the film claims and why, vocabulary, open questions
  BUILD_AND_RENDER_PLAYBOOK.md       playbook: setup, recipes, render milestones, debugging
  TIMELINE_AND_RENDER_BUDGETS.md     reference: scene table, frame budgets, presets, colour roles
  production_report.md               report: every campaign from v3 to v7.1, failures included
  stills/                            the README's nine frames
evidence/                            JSON ledgers: the source of every number in the prose
src/
  paths.py                           puts aq/, animatic/, proto/ on sys.path; finds fonts
  aq/                                models and checks: aq.py (A0–A19), ext.py (A20–A26), machines.py (Part VI)
  animatic/                          tl.py schedule, core.py primitives, nous_panels.py, logos_*.py, sound.py, build.py, render_hd.py
  plates/                            nous.py, nous2.py (the nine plates), audio2.py (their sound)
  proto/                             motion studies p1–p9, lib.py harness, viewer.py
  tools/                             verify.py, stills.py, test_gold.py, test_sound.py, pops.py, caption_lines.py, sheets, parity
.github/workflows/verify.yml         CI: make verify
```
