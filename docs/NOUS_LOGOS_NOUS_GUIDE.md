# NOUS – LOGOS – NOUS: guide to the film and its claims

**State:** animatic `v7.1`, 7 December 2026 · **Length:** `44:29` · **Checks:** `make verify`

> [!IMPORTANT]
> **Verdict.** The film draws one claim and keeps to it: *a structure that is kept is independent of what carries it.* The same relation is shown on a dial, in water, in pendulums, in a lattice of states and in a machine. The kept part is gold and never moves while the carrier changes. Every mathematical statement on screen is either a theorem of the Aquarius paper (`A0`–`A26`) checked numerically in `src/aq/`, or, in Part VI only, the brief's own mathematics, built and checked in `src/aq/machines.py`. Nothing on screen is a measurement, a benchmark or a prediction.

---

## 1. Golden rules

1. **Gold is what is kept.** It never cross-fades and never moves during a change of carrier. Only `SILVER` (carrier) and `CYAN` (active state) change. *(invariant 2, `tools/test_gold.py`)*
2. **A morph asserts identity.** Use one only for exact identity or an invertible change of representation. A correspondence gets a cut with a dashed `SILVER` ghost. An analogy is labelled "an analogy".
3. **No new mathematical claim.** A caption the paper does not support is cut or narrowed, and keeps its conditions ("to leading order", "ideal", "if").
4. **The viewer is not questioned.** There are no prompts and no voice. The scene titles are the film's own questions.
5. **One behaviour per kind of relation.** See the visual-grammar table in `AGENTS.md`.
6. **Every picture asserts its mathematics before it draws.**
7. **The sound has its own clock.** It is synthesized at `22,050` Hz and joined to the picture afterwards.

---

## 2. Obstructions: what the film may not say

| Obstruction | Consequence on screen |
|---|---|
| The paper is the only source of mathematical claims (Parts I–V) | Production derivations (the NOT reading of one exchange, the sphere as home vessel) stay out of captions or are named as choices |
| The paper does not establish, for water, restored gate outputs, the threshold detector, a state that opens a channel, the copy step, sustained driven circulation or a general write | These mechanisms are not drawn as facts; the scenes show the abstract construction |
| The paper's statement is finite (`A13`: one fixed network computes every Boolean function of its inputs) | Part VI names what a general machine adds: "a row with no last cell" |
| `A12` holds to leading order, while one turn is brief | The read is drawn with its condition; the window is checked in `aq/window.py` (departure `9.42 (αS)²`) |
| A read relates to `cos ψ` only, so an offset and its negative look alike | Study 5 shows four offsets, not a continuous sweep |
| "Reversible" has three senses (erasure-free machine, one-to-one function, cellular rule with a local inverse) | Kept apart in Part VI; see §5 |

---

## 3. Architecture of the film

```mermaid
flowchart LR
  N1["First NOUS<br/>214 s<br/>Plates I–IX"] --> B1["bridge<br/>6 s"] --> L["LOGOS<br/>2166.6 s<br/>prologue + Parts I–VI"] --> B2["bridge<br/>6 s"] --> N2["Second NOUS<br/>277 s<br/>plates recognized, gold figure"]
```

**The three movements.** *NOUS* is perception, *LOGOS* is understanding, and *NOUS* again is recognition. The first NOUS has no notation and no gold mark; it is the plates alone. The second NOUS holds each plate (holds `D1`–`D9b`) in three windows: illumination, one line of notation, and withdrawal. A gold figure of eleven parts grows on a spine at the left edge and folds into the point at `END`.

**The nine plates** (`src/plates/nous2.py`): I The One · II The Dyad · III Number · IV Form · V Cosmos · VI Change of Basis · VII Matter · VIII The Observer · IX Return.

**The six parts of LOGOS** (`tl.PARTS`). Lengths are from `evidence/timeline.json`.

| Part | Question | Scenes (in play order) | Provenance (`tl.Q`, `prov`) |
|---|---|---|---|
| prologue | dial → water → lattice; the map | `0` | `A0`'s map |
| I | How does complexity become possible? | `1`–`5` | counting; `A0(a)`–`A0(d)` |
| II | Where can such a structure live? | `6`–`8` | `A1`–`A9`, `A14(d)`, `A17` |
| III | How can motion decide and remember? | `9`–`11` | `A10`, `A11`, `A13`–`A16`, `A18(c)`, `A19`, `A20`, Cor. `8.1` |
| IV | What can a return read? | `12`, `17` | `A12` |
| V | What can be done with what is kept? | `14`, `15`, `16`, `18`, `19`, `13`, `20` | `A20(b)`, `A21`–`A26` |
| VI | What can one architecture compute, and make? | `21`–`24` | brief 25 (`machines.py`); scene `22` draws on `A0`, `A13`, `A14` |

**The corner map.** `A0`'s commuting square, $f = D \circ \Phi \circ E$, stands in the corner from Part I on and fills as the parts arrive.

---

## 4. Shared vocabulary

| Term | Meaning |
|---|---|
| `A0`–`A19` | Theorems of the paper: `A0` contraction (a–d), `A10` the junction, `A12` the read, `A13` the program network, `A14` the reversible network, `A17` the coupled ring |
| `A20`–`A26` | Later theorems, rebuilt at toy size in `aq/ext.py` |
| scene `n` | an entry of `tl.Q`. **Ids are not in play order** (`17` sits between `12` and `14`; `13` is the recap) |
| beat kinds | `title` `case` `show` `hold` `found` `open`; seeds `seedA`–`seedE`; clips `p1`–`p5`, `v7`–`v9`; expression beats `x*`; Part VI `tm*` `uni*` `ca*` `r1`–`r6` `ret` |
| seeds A–E | early pictures that return later: cube (scene `2`), `4×4` table (`3`), scene `5`, a 16-leaf tree (`9`), interior and wall (`10`) |
| motion studies 1–9 | `proto/p1_contraction.py` … `p9_shared.py`: standalone films that LOGOS plays as clips |
| carriers | dial, water (vessel), pendulums, lattice, machine: physical vehicles of one structure |
| gold figure | eleven parts on a vertical spine, one per plate, folding to the point |
| expression beats | `xreg xa0 xcrt xex xmodes xgate ti`: the carrier leaves, the relation stays, a machine arrives (`logos_x.py`) |
| the three words | *physical embodiment · mathematical structure · computational expression*: introduced in `xreg`, kept in `xmodes` only |
| `158R` | the reversible second-order rule of scene `24`: `next = table₁₅₈(l, c, r) ⊕ before` |
| turning row (`G`, `E`, `D`) | the other organization of a Turing machine: the reading stays and the row turns past it |
| `K` | shape constant of the `A12` read (`5.048607` on the middle surface of the sphere, `aq/tests.py`) |

---

## 5. Evidence: what is checked, and how

| Layer | Claim | Check | Ledger |
|---|---|---|---|
| models | the shared models (flow, `K`, `A12` read and write, the network) behave as the paper says | `aq/tests.py`: `32` | `evidence/aq.json` |
| paper | `37` selected statements, re-derived independently (sympy and numerics, not a proof) | `aq/paper_checks.py` | same |
| reconstructions | `A20`–`A26` at toy size, each with a **counterexample** showing which condition matters | `aq/ext.py`: `41` | same |
| machines | Part VI's mathematics | `aq/machines.py`: `28` | same |
| pictures | each beat's `assert`s on import; gold, pops, captions | `make verify` | `gold.json`, `pops.json`, `captions.json` |
| schedule | lengths and frame counts | `verify.py` timeline suite | `timeline.json` |
| sound | flutter, presence, joins, ends, close, port | `make verify-sound` | `sound.json` |

**Part VI, the culmination.** The mathematics comes from the brief, not the paper:

- **A classical machine.** The brief's pseudocode runs binary increment, `1011 → 1100`, in `8` transitions. The run is `Fⁿ(C₀)` at every step.
- **The turning row.** `G∘E = E∘F` and `D∘E = id` hold on `4,800` random tables and configurations, so the claim is about any table. One classical step is three operations: look up, exchange, turn.
- **The five-cell automaton.** The brief's example (`00000, 00100, 01010, 10101`) is a bijection of the `1,024` complete states. It returns after `10` generations. A real Turing machine (`3,174` rules) writes its generations on a tape of three segments.
- **`158R`.** Its table, `1 0 0 1 1 1 1 0`, is Rule 30's with the case `111` changed. The step is one-to-one on all `65,536` complete states of a ring of eight. Its figure from one cell compresses to `0.68`, against `0.71` for Rule 30. Its inverse, applied `240` times, recovers the single cell. A tape machine of `19,832` rules writes three generations on eleven cells.
- **Why not Rule 30.** It merges rows on a ring (`223` successors for `256` rows). Its second-order form agrees with it for one generation only and is regular (`0.15`). That is a different automaton, so the figure taken back would not be the figure that grew.

---

## 6. Workloads: the source modules

| Module | Holds | Entry points |
|---|---|---|
| `aq/aq.py` | flow, period, turn, `K` (`shape`), read/write normal forms, ring levels, the network `U`, `HOME` (the sphere) | imported by LOGOS |
| `aq/ext.py` | `a20` … `a26` | `python ext.py` |
| `aq/machines.py` | `run_turing_machine`, `F`, `E`, `D`, `G`, `G_rev`, `G_back`, `rca_step`, `rca_back`, `rule30`, `rule158r_step`, `local_machine`, `disorder` | `checks()` |
| `animatic/logos_c.py` | LOGOS frame by frame (`frame_logos`), the `XFADE` table, hooks into `logos_x`/`y`/`z` | `build.frame` |
| `animatic/nous_panels.py` | both NOUS movements, the bridges, the gold figure | `frame_n1`, `frame_n2`, `frame_bridge` |

---

## 7. Roadmap: open questions

**For the paper's author** (none of these goes on screen; they decide how narrowly a scene is drawn):

1. `A26`: what rule gives six branches of eighteen symbols and one residue branch of twelve, from the twenty-one cycles of $K_8$?
2. `A20(c)`: should tamper evidence be stated as conditional on the hash? (`ext.py` shows an `8`-bit commitment giving two records one name.)
3. `A21`: what does the witness's ladder cost to build and store at the paper's real size?
4. `A22(a)`, `A23`: how do the paper's particles, cavities and state manifold relate to vessels of water?
5. `A25`: is it intended that a device's return does not depend on the others' choices?
6. `A22(b)`, `A26(b)`: with a small joining cost, can a widened bound keep the pruning exact?
7. `A12`: in what regime is it meant to hold? Here the leading-order read holds within a tenth only while $\alpha S \lesssim 0.1$.
8. `A12`: the read sees only $\cos\psi$. Is that intended?
9. How should the signatures of the proposed test be read?
10. What exactly is claimed when returns compose?
11. The mechanisms §2 lists as not established for water.
12. What moves in a vessel during the `A14(d)` exchange?
13. The NOT reading (two rails of one bit exchanged) is this production's derivation, not the paper's.
14. The sphere as home vessel is a production choice; `K` depends on it.

**For the film:**

- **Nobody has watched `v6.2`–`v7.1` in motion or heard their sound.** The checks cover pixels and signals, not judgement.
- Deferred minors from the v4 review: `10`, `11`, `14` (rest), `15`, `16`, `18` (rest), `20` (unreachable code), `21`. See `production_report.md`.
- Undecided rulings: whether the gold hand may turn in `t2`; whether `K` is drawn in gold or silver; the toy counts shown in Part V.

---

## 8. Reproducibility ledger

| Item | Value | Re-derive with |
|---|---|---|
| Length | `44:29` = `2669.6` s | `make verify` (timeline) |
| LOGOS | `156` beats in `25` scenes | `evidence/timeline.json` |
| Checks | `32` · `37` · `41` · `28` | `make test-aq` |
| Gold passages | `16`, largest difference `1` | `make verify` |
| Packages | numpy `2.5.5`, scipy `1.18.1`, sympy `1.14.0`, skia-python `144.1`, Pillow `13.0.0` | `requirements.txt` |
| Stills | nine, sha256 each | `make stills` → `evidence/stills.json` |

---

## 9. Where the film came from: the briefs

The film was made in response to twenty-five written briefs, received in order between the first concept and the final culmination. They are not published here; this is what each group asked for.

| Briefs | Theme | Became |
|---|---|---|
| `01`–`04` | the concept: a computational cosmogony in three movements; its conceptual and artistic architecture; a recursive pedagogical reconstruction | the NOUS – LOGOS – NOUS form, the nine plates |
| `05`–`08` | computational reorientation; a catalytic pedagogy in three parts | LOGOS as questions; the seeds A–E |
| `09`–`11` | visualization and presentation; mathematical dependency; cinematic and audiovisual grammar | the corner map, colour roles, the motion grammar |
| `12`–`15` | the foundational LOGOS; `A12` as the scientific climax; the computational culmination (`A20`–`A26`) | Parts I–V |
| `16`–`17` | perception, recognition and return; recursive production and evaluation | the second NOUS and the gold figure |
| `18`–`22` | native implementation; research context; presentation-oriented communication | the motion studies; the v4 continuation |
| `23` | integration of mathematical structure, physical embodiment and computational architecture | the expression beats (v5) |
| `24` | computer architecture as mathematical expression | scenes `18`–`20` and the brief-24 beats (v6) |
| `25` | the final computational culmination | Part VI (v7, v7.1) |
