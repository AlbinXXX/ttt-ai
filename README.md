# Tic-Tac-Toe AI — a neural move classifier

ECS-609 Introduction to Artificial Intelligence · individual project #36 from the
approved Project Bank · Albin Rushiti

The opponent is a **classifier**, not a search. A 27–128–128–9 network maps a
board to a probability distribution over the nine cells and plays the result.
Minimax appears only in training: it labels the data. At play time no search runs.

The model is hosted on a separate machine (Mac mini, Apple M4) and reached over
one long-lived SSH connection. The game client holds the rules; the host holds
the policy.

```
  laptop                                   Mac mini (your-host)
  client/web.py  ──ssh -T──▶  python3 -u ~/ttt-ai/serve.py
                    ◀─ one JSON line per move ─   model.npz (21,257 params)
```


## Repository layout

```
src/        the engine and the models -- this is what runs on the host
  ttt.py          3x3 rules and the exact minimax oracle
  mnk.py          generic m,n,k engine: minimax, alpha-beta, tactics, encodings
  train.py        3x3 supervised training
  bigboard.py     larger boards: sample, label, repair, augment, train, evaluate
  zero.py         self-play: policy+value network with PUCT MCTS, no teacher
  serve.py        model host -- one JSON line in, one move out
  evaluate.py     strength suite and the exhaustive proof
  experiment.py   capacity sweep

client/     what you actually play
  play.py         terminal client
  web.py          local web client (http://127.0.0.1:8787)
  web/            the browser UI

tests/      run these to check the claims
  tests.py        3x3 behaviour suite
  test_search.py  alpha-beta vs plain minimax, and vs the independent oracle
  wincheck.py     tactical audit: wins, blocks, forks taken

scripts/    batch runs executed on the host
tools/      generators for the slides and the weekly progress forms
docs/       course deliverables
  slides/     presentations
  reports/    weekly progress forms
  evidence/   the raw measurement output the slides cite
  figures/    screenshots used in the decks
```

## Running it against your own host

The machine details are not in the repository. Copy the example launcher and
fill in your own:

```sh
cp run-local.sh.example run-local.sh   # run-local.sh is gitignored
./run-local.sh                          # browser UI at http://127.0.0.1:8787
```

Or set them yourself:

```sh
export TTT_SSH_TARGET="user@your-host"
export TTT_REMOTE_DIR="~/ttt-ai"
python3 client/web.py
```

Copy `src/*.py` to `$TTT_REMOTE_DIR` on the host; that directory is flat and
self-contained.

## Playing

```sh
./run-local.sh              # browser UI
python3 client/play.py      # terminal game, same model
python3 client/play.py --ping      # what the host has loaded
python3 client/play.py --evaluate  # strength suite + exhaustive proof
```

In the browser: click a cell or press `1`-`9`, `N` for a new game, `A` to
analyse. A position can be reproduced with
`?board=100020000&difficulty=hard&analyse=1`.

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

## Coursework deliverables

| | |
|---|---|
| `docs/slides/AlbinRushiti_TicTacToeAI_Presentation.html` | the talk: animated, click-through, self-contained |
| `docs/slides/AlbinRushiti_TicTacToeAI_Notes.html` | speaker notes window; follows the deck, keep it on your own screen |
| `docs/slides/AlbinRushiti_TicTacToeAI_Deck.pdf` | the same talk as a PDF, for submission |
| `docs/slides/AlbinRushiti_Week{1..7}_Presentation.pdf` | the weekly decks, 16:9 |
| `docs/reports/AlbinRushiti_Week{1..7}_Report.pdf` | the weekly progress forms |
| `docs/evidence/test_log.csv` | 34 test cases, expected vs actual |
| `docs/evidence/experiment_results.json` | raw numbers behind every table |
| `docs/slides/AlbinRushiti_Week7_Talk_Presentation.html` | week 7 talk: animated, self-contained |
| `docs/evidence/week7/` | every measurement the week 7 deck cites |
| `docs/figures/` | interface screenshots used in the decks |

Regenerate with `python3 tools/weekly_decks.py`, `python3 tools/weekly_forms.py`,
`python3 tools/week7_pitch.py` (the week 7 talk) and
`python3 tools/present.py week7_pitch` (its animated HTML and notes window).
All of them write into `docs/`.

The two HTML files talk to each other through the browser's shared storage for
`file://` pages, so the notes window follows the deck with no server and no
pop-up permission. Open the deck on the projector and the notes on your own
screen; arrow keys work from either window.

## Data card

Fully synthetic. Every position is generated by `src/ttt.py` from the rules of
the game; nothing is collected, and no personal, institutional or third-party
data is involved anywhere in the project. The dataset is deterministic and is
regenerated on each run rather than stored.
