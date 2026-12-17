<a href="https://albinxxx.github.io/ttt-ai/"><img src="docs/readme/hero.svg" width="100%" alt="Tic-Tac-Toe AI: a classifier, not a search"></a>

<p align="center"><img alt="ECS-609" src="https://img.shields.io/badge/ECS--609-Intro%20to%20AI-E6FF3D?style=for-the-badge&labelColor=0A0A0A"> <img alt="12 weeks" src="https://img.shields.io/badge/weekly%20decks-12-E6FF3D?style=for-the-badge&labelColor=0A0A0A"> <img alt="3x3" src="https://img.shields.io/badge/3%C3%973%20hard%20level-0%20losses%20(exhaustive)-E6FF3D?style=for-the-badge&labelColor=0A0A0A"> <img alt="6x6" src="https://img.shields.io/badge/6%C3%976%20self--play-beats%20alpha--beta-E6FF3D?style=for-the-badge&labelColor=0A0A0A"></p>

# Tic-Tac-Toe AI — a neural move classifier

ECS-609 Introduction to Artificial Intelligence · individual project #36 from the
approved Project Bank · Albin Rushiti · Tetovo group

A tic-tac-toe opponent whose AI component is a **classifier, not a search**: a
neural network maps the board to a probability for each cell and plays the
result. Minimax only labels the training data. On the classic 3×3 board the
hard level is **proven unbeatable** by walking every game an opponent could play.
Weeks 7–11 take the same method to larger tic-tac-toe boards (4×4, 5×5, 6×6,
four in a row) to find where it breaks and how to get past that.

## Weekly presentations

Click a card to open that week's presentation in the browser (click or &rarr; to
advance, **F** for fullscreen). Under each card: the same slides as a **PDF**,
and that week's **Weekly Project Progress Form**.

<table>
<tr>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-01/AlbinRushiti_Week1_Presentation.html"><img src="docs/readme/week-01.svg" width="100%" alt="Week 1: Proposal"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-01/AlbinRushiti_Week1_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-01/AlbinRushiti_Week1_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-01/AlbinRushiti_Week1_Report.pdf">Progress form</a></sub></td>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-02/AlbinRushiti_Week2_Presentation.html"><img src="docs/readme/week-02.svg" width="100%" alt="Week 2: Dataset"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-02/AlbinRushiti_Week2_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-02/AlbinRushiti_Week2_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-02/AlbinRushiti_Week2_Report.pdf">Progress form</a></sub></td>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-03/AlbinRushiti_Week3_Presentation.html"><img src="docs/readme/week-03.svg" width="100%" alt="Week 3: Prototype"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-03/AlbinRushiti_Week3_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-03/AlbinRushiti_Week3_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-03/AlbinRushiti_Week3_Report.pdf">Progress form</a></sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-04/AlbinRushiti_Week4_Presentation.html"><img src="docs/readme/week-04.svg" width="100%" alt="Week 4: Results"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-04/AlbinRushiti_Week4_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-04/AlbinRushiti_Week4_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-04/AlbinRushiti_Week4_Report.pdf">Progress form</a></sub></td>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-05/AlbinRushiti_Week5_Presentation.html"><img src="docs/readme/week-05.svg" width="100%" alt="Week 5: Experiment"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-05/AlbinRushiti_Week5_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-05/AlbinRushiti_Week5_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-05/AlbinRushiti_Week5_Report.pdf">Progress form</a></sub></td>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-06/AlbinRushiti_Week6_Presentation.html"><img src="docs/readme/week-06.svg" width="100%" alt="Week 6: Proof"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-06/AlbinRushiti_Week6_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-06/AlbinRushiti_Week6_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-06/AlbinRushiti_Week6_Report.pdf">Progress form</a></sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-07/AlbinRushiti_Week7_Presentation.html"><img src="docs/readme/week-07.svg" width="100%" alt="Week 7: Bigger boards"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-07/AlbinRushiti_Week7_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-07/AlbinRushiti_Week7_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-07/AlbinRushiti_Week7_Report.pdf">Progress form</a></sub></td>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-08/AlbinRushiti_Week8_Presentation.html"><img src="docs/readme/week-08.svg" width="100%" alt="Week 8: Audit"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-08/AlbinRushiti_Week8_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-08/AlbinRushiti_Week8_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-08/AlbinRushiti_Week8_Report.pdf">Progress form</a></sub></td>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-09/AlbinRushiti_Week9_Presentation.html"><img src="docs/readme/week-09.svg" width="100%" alt="Week 9: Coverage"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-09/AlbinRushiti_Week9_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-09/AlbinRushiti_Week9_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-09/AlbinRushiti_Week9_Report.pdf">Progress form</a></sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-10/AlbinRushiti_Week10_Presentation.html"><img src="docs/readme/week-10.svg" width="100%" alt="Week 10: Structure"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-10/AlbinRushiti_Week10_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-10/AlbinRushiti_Week10_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-10/AlbinRushiti_Week10_Report.pdf">Progress form</a></sub></td>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-11/AlbinRushiti_Week11_Presentation.html"><img src="docs/readme/week-11.svg" width="100%" alt="Week 11: Self-play"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-11/AlbinRushiti_Week11_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-11/AlbinRushiti_Week11_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-11/AlbinRushiti_Week11_Report.pdf">Progress form</a></sub></td>
<td width="33%" valign="top"><a href="https://albinxxx.github.io/ttt-ai/docs/week-12/AlbinRushiti_Week12_Presentation.html"><img src="docs/readme/week-12.svg" width="100%" alt="Week 12: Final"></a><br><sub><b><a href="https://albinxxx.github.io/ttt-ai/docs/week-12/AlbinRushiti_Week12_Presentation.html">&#9654; Slides</a></b> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-12/AlbinRushiti_Week12_Presentation.pdf">PDF</a> &nbsp;&middot;&nbsp; <a href="https://albinxxx.github.io/ttt-ai/docs/week-12/AlbinRushiti_Week12_Report.pdf">Progress form</a></sub></td>
</tr>
</table>

<details>
<summary><b>The same twelve weeks as a list</b></summary>

| Week | Topic | Presentation | PDF | Progress form |
|---:|---|---|---|---|
| **1** | **Proposal** — Problem, scope, KPIs and the measurement plan. No code yet. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-01/AlbinRushiti_Week1_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-01/AlbinRushiti_Week1_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-01/AlbinRushiti_Week1_Report.pdf) |
| **2** | **Dataset & baseline** — All 4,520 positions enumerated and solved exactly; minimax and random baselines. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-02/AlbinRushiti_Week2_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-02/AlbinRushiti_Week2_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-02/AlbinRushiti_Week2_Report.pdf) |
| **3** | **Prototype** — 27-128-128-9 classifier trained; playable game, model hosted on a separate machine. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-03/AlbinRushiti_Week3_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-03/AlbinRushiti_Week3_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-03/AlbinRushiti_Week3_Report.pdf) |
| **4** | **Results** — 2,000 games per matchup; difficulty is one temperature; error analysis. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-04/AlbinRushiti_Week4_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-04/AlbinRushiti_Week4_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-04/AlbinRushiti_Week4_Report.pdf) |
| **5** | **Experiment** — Capacity sweep: 96% accuracy still loses 29% of games. Classifier vs minimax. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-05/AlbinRushiti_Week5_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-05/AlbinRushiti_Week5_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-05/AlbinRushiti_Week5_Report.pdf) |
| **6** | **Proof** — Exhaustive verification: 0 losses over 2,250 positions; 34/34 tests; defense prep. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-06/AlbinRushiti_Week6_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-06/AlbinRushiti_Week6_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-06/AlbinRushiti_Week6_Report.pdf) |
| **7** | **Bigger boards** — Same method on 4x4, 5x5, 6x6; where it breaks; labels, symmetry, policy-guided search. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-07/AlbinRushiti_Week7_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-07/AlbinRushiti_Week7_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-07/AlbinRushiti_Week7_Report.pdf) |
| **8** | **Audit** — A week 7 result withdrawn after finding a broken clock; move-ordering race. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-08/AlbinRushiti_Week8_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-08/AlbinRushiti_Week8_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-08/AlbinRushiti_Week8_Report.pdf) |
| **9** | **Coverage** — Why a human still beat 6x6, diagnosed to one cell; DAgger round 2. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-09/AlbinRushiti_Week9_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-09/AlbinRushiti_Week9_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-09/AlbinRushiti_Week9_Report.pdf) |
| **10** | **Structure** — Line-structure input: 6x6 losses to a 2-ply search 69.4% -> 49.4%. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-10/AlbinRushiti_Week10_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-10/AlbinRushiti_Week10_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-10/AlbinRushiti_Week10_Report.pdf) |
| **11** | **Self-play** — Policy+value net with MCTS beats alpha-beta depth 2 and 4 (59-4-27, 61-2-27). | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-11/AlbinRushiti_Week11_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-11/AlbinRushiti_Week11_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-11/AlbinRushiti_Week11_Report.pdf) |
| **12** | **Final** — The whole project, the claims I defend and what did not work. | [▶ Slides](https://albinxxx.github.io/ttt-ai/docs/week-12/AlbinRushiti_Week12_Presentation.html) | [PDF](https://albinxxx.github.io/ttt-ai/docs/week-12/AlbinRushiti_Week12_Presentation.pdf) | [Form](https://albinxxx.github.io/ttt-ai/docs/week-12/AlbinRushiti_Week12_Report.pdf) |

</details>

Every week ends on the course sequence **COMPLETED · EVIDENCE · NEXT**, and
lists what is *not* verified. The raw measurements behind every number are in
[`docs/evidence/`](docs/evidence/), organised by week.

<img src="docs/readme/journey.svg" width="100%" alt="6x6: losses to a 2-ply search fall from 100% to 30% across weeks 7 to 11">

## Repository layout

```
docs/
  week-01/ … week-12/   each week: presentation (.html + .pdf) and progress form (.pdf)
  evidence/             raw output behind the numbers: 3x3 files at the top,
                        week07/ … week11/ for the larger-board work
  figures/              interface screenshots used in the slides
  readme/               the animated SVGs on this page (tools/readme_art.py)
src/        engine and models (runs on the model host)
  ttt.py          3x3 rules and the exact minimax oracle
  mnk.py          any n x n board, k in a row: minimax, alpha-beta, tactics, encodings
  train.py        3x3 supervised training
  bigboard.py     larger boards: sample, label, repair, augment, train, evaluate
  zero.py         self-play: policy+value network with MCTS (week 11)
  serve.py        model host: one JSON line in, one move out
  evaluate.py     strength suite and the exhaustive proof
  experiment.py   capacity sweep (week 5)
models/     the trained weights (+ a .json of settings each); see models/README.md
client/     the game: play.py (terminal), web.py + web/ (browser)
tests/      tests.py (3x3), test_search.py (search vs oracle), wincheck.py (tactics audit)
scripts/    batch runs executed on the host
tools/      generators for every presentation, PDF and form (build_site.py)
```

## Running it

```sh
cp run-local.sh.example run-local.sh   # fill in your own host; run-local.sh is gitignored
./run-local.sh                          # browser UI at http://127.0.0.1:8787
python3 client/play.py                  # terminal game, same model
python3 client/play.py --evaluate       # strength suite + exhaustive proof
```

Copy `src/*.py` to the host directory named in `TTT_REMOTE_DIR`; it is flat and
self-contained.

## Tests

```sh
python3 tests/test_search.py   # the search baselines agree
python3 tests/tests.py         # 3x3 behaviour
python3 tests/wincheck.py      # tactical audit
```

## The model

- **Data.** Every one of the **4,520** reachable non-terminal positions, each
  solved exactly by minimax. No sampling: the dataset is the complete population.
- **Labels.** Not a single best move but a softmax over `0.6 × minimax score`,
  where a move scores `±(10 − plies)` for a forced win or loss and `0` for a draw.
  The argmax stays optimal while weaker moves keep mass in proportion to how weak
  they are — the property that later produces three difficulty levels.
- **Features.** 27 values (`empty / mine / theirs` per cell) from the mover's
  point of view, so one network plays both X and O.
- **Training.** Masked softmax cross-entropy, full-batch Adam, lr 3e-3, 4,000
  epochs, fixed seed. 13.5 s on the host. **100% optimal-move accuracy on all
  4,520 positions.**

## Difficulty is one knob

All three levels are the same weights; only the temperature on the logits changes.

| mode | T | pick | blunder rate | vs random (W/D/L) | vs perfect |
|---|---|---|---|---|---|
| easy | 6.0 | sample | 45.5% | 49.9 / 12.9 / 37.1 | 0 / 15.7 / 84.3 |
| medium | 0.75 | sample | 12.2% | 81.9 / 10.0 / 8.1 | 0 / 56.9 / 43.1 |
| hard | 0 | argmax | 0.0% | 86.2 / 13.8 / **0** | 0 / **100 draw** / 0 |

2,000 games per matchup, sides alternating. `hard` is additionally verified
**exhaustively**: walking every line an opponent could play against it, as X and
as O, gives 499 wins, 245 draws and **0 losses** over 2,250 positions.

## What the experiment found

Only the deployed size is good enough, and accuracy is the wrong acceptance test:

| model | params | optimal-move accuracy | losing lines | vs perfect play |
|---|---|---|---|---|
| linear, no hidden layer | 252 | 64.6% | 484 | 0 / 0 / 100 |
| MLP 16 | 601 | 96.0% | 35 | 0 / 70.7 / 29.3 |
| **MLP 128-128 (deployed)** | 21,257 | **100%** | **0** | 0 / **100** / 0 |
| minimax baseline | — | 100% | 0 | 0 / 100 / 0 |

**96% accuracy still loses 29.3% of its games.** A game is a chain, so one error
in a critical position is not averaged away. The decisive KPI is the exhaustive
losing-line count, not accuracy.

Honest verdict on value: against minimax the classifier ties on strength, is
marginally slower warm (0.0099 ms vs 0.0030 ms) and wins less against a weak
opponent (86.2% vs 91.0%). What it adds is one calibrated distribution that
yields three verified difficulty levels and a per-move confidence from a single
mechanism.

## Rebuilding the presentations

```sh
python3 tools/build_site.py          # all 12 weeks into docs/week-NN/
python3 tools/build_site.py 8        # one week
python3 tools/readme_art.py          # the animated SVGs in this README
```

Needs `chromium` for the PDFs. Speaker notes are written only to `presenter/`,
which is gitignored; the published slides and PDFs contain no notes.

## Data card

Fully synthetic. Every position is generated by `src/ttt.py` from the rules of
the game; nothing is collected, and no personal, institutional or third-party
data is involved anywhere in the project. The dataset is deterministic and is
regenerated on each run rather than stored.
