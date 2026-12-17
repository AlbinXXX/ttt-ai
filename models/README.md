# Trained weights

Copies of the weights the game serves from the Mac mini (`/Volumes/SSD/ttt-ai`).
Each `.npz` has a matching `.json` with its layer sizes and training settings.
To use one, copy it next to `src/serve.py`.

| file | what it is |
|---|---|
| `model.npz` + `model.json` | **3x3, the deployed opponent** (week 6). 27-128-128-9 MLP, 100% optimal moves on all 4,520 positions; `hard` is unbeatable when every line is checked |
| `model_3x3_k3.npz` | 3x3 from the week 7 sampled pipeline (weaker than `model.npz`, kept for the comparison) |
| `model_4x4_k4.npz` | 4x4 classifier after the tactics fixes and symmetry augmentation |
| `model_5x5_k4.npz` | 5x5 classifier after the tactics fixes and symmetry augmentation |
| `model_6x6_k4.npz` | 6x6 classifier, structural (`feat`) encoding (week 10), the one the game serves |
| `model_6x6_k4.plain.npz` | 6x6 classifier with the older plain one-hot encoding (week 10 baseline) |
| `model_6x6_k4_h32.npz` | 32-unit 6x6 move-ordering net (week 8) |
| `zero_6x6_k4.npz` | 6x6 self-play policy + value net (week 11), warm-started, used with MCTS |
| `zero_6x6_k4.scratch.npz` | 6x6 self-play from scratch (week 11 failed run, kept as the negative result) |

Training datasets are not included. Rebuild them with `src/bigboard.py`.
