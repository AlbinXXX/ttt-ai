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
  web.py / play.py  ──ssh -T──▶  python3 -u ~/ttt-ai/serve.py
                    ◀─ one JSON line per move ─   model.npz (21,257 params)
```

## Run it

```sh
./web.py                   # browser UI at http://127.0.0.1:8787
./play.py                  # terminal game, same model
./play.py --ping           # what the host has loaded
./play.py --evaluate       # strength suite + exhaustive proof, on the host
./play.py --train          # retrain on the host (~14 s)
```

In the browser: click a cell or press `1`–`9`, `N` for a new game, `A` to analyse
the position. A position can be shared or reproduced with
`?board=100020000&difficulty=hard&analyse=1`.

In the terminal: `1`–`9` to move, `a` to analyse, `q` to quit.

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

## Tests

`python3 server/tests.py` — 34 cases across rules, oracle, dataset, model,
protocol and latency, with expected values fixed before training. All pass; the
log is written to CSV.

## Layout

| | |
|---|---|
| `play.py` | terminal client and the SSH transport both clients share |
| `web.py` | local server: serves the page, proxies each move to the host |
| `web/` | browser UI (`index.html`, `style.css`, `app.js`) |
| `server/ttt.py` | rules, minimax oracle, encoding, dataset generation |
| `server/train.py` | numpy training loop → `model.npz` |
| `server/serve.py` | JSON-line model host (`ping`, `move`, `analyze`) |
| `server/evaluate.py` | strength suite + exhaustive unbeatability check |
| `server/experiment.py` | capacity ablation, baseline comparison, temperature sweep |
| `server/tests.py` | test suite → `test_log.csv` |
| `docs/` | coursework: slides, weekly forms, evidence, screenshots |

`server/` is the source of truth and is copied to `~/ttt-ai` on the
host (never the internal disk — it has ~1.3 GB free):

```sh
scp -o server/*.py user@your-host:~/ttt-ai/
```

Override the host with `TTT_SSH_TARGET`, `TTT_SSH_OPTS`, `TTT_REMOTE_DIR`.

## Coursework deliverables

| | |
|---|---|
| `docs/slides/AlbinRushiti_TicTacToeAI_Presentation.html` | the talk: animated, click-through, self-contained |
| `docs/slides/AlbinRushiti_TicTacToeAI_Notes.html` | speaker notes window; follows the deck, keep it on your own screen |
| `docs/slides/AlbinRushiti_TicTacToeAI_Deck.pdf` | the same talk as a PDF, for submission |
| `docs/slides/AlbinRushiti_Week{1..6}_Presentation.pdf` | the six weekly decks, 16:9 |
| `docs/reports/AlbinRushiti_Week{1..6}_Report.pdf` | the six weekly progress forms |
| `docs/evidence/test_log.csv` | 34 test cases, expected vs actual |
| `docs/evidence/experiment_results.json` | raw numbers behind every table |
| `docs/shots/` | interface screenshots used in the decks |

Regenerate with `python3 docs/weekly_decks.py`, `python3 docs/weekly_forms.py`,
`python3 docs/pitch_deck.py` (talk + notes as PDF) and `python3 docs/present.py`
(the HTML presentation and its notes window).

The two HTML files talk to each other through the browser's shared storage for
`file://` pages, so the notes window follows the deck with no server and no
pop-up permission. Open the deck on the projector and the notes on your own
screen; arrow keys work from either window.
Set `REPO` at the top of `weekly_forms.py` once the repository is shared, then
re-run to stamp the link into all six forms.

## Data card

Fully synthetic. Every position is generated by `server/ttt.py` from the rules of
the game; nothing is collected, and no personal, institutional or third-party
data is involved anywhere in the project. The dataset is deterministic and is
regenerated on each run rather than stored.
