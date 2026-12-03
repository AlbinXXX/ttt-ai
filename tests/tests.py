"""Test suite for the tic-tac-toe project. Emits a CSV test log.

Every case states an expected value and the actual value produced by the
code, so the log can be checked by hand.  Usage:  python3 tests.py [out.csv]
"""
import csv
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.abspath(__file__)), os.pardir, "src"))
np.seterr(all="ignore")
import ttt
from serve import Model, board_from_str, handle

ROWS = []


def check(case_id, group, description, expected, actual):
    ok = expected == actual
    ROWS.append({
        "case": case_id, "group": group, "description": description,
        "expected": expected, "actual": actual,
        "result": "PASS" if ok else "FAIL",
    })
    return ok


def b(s):
    return tuple(int(c) for c in s)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "test_log.csv"
    model = Model()
    rng = np.random.default_rng(0)

    # --- group A: game rules -------------------------------------------
    check("A1", "rules", "row win detected", 1, ttt.winner(b("111220000")))
    check("A2", "rules", "diagonal win detected", 2, ttt.winner(b("211021002")))
    check("A3", "rules", "no winner on empty board", 0, ttt.winner(ttt.EMPTY))
    check("A4", "rules", "full board with no line is a draw",
          (True, 0), ttt.terminal(b("121212212")))
    check("A5", "rules", "X moves on even plies", 1, ttt.player_to_move(ttt.EMPTY))
    check("A6", "rules", "O moves after one X", 2, ttt.player_to_move(b("100000000")))

    # --- group B: minimax oracle ---------------------------------------
    check("B1", "oracle", "empty board is a draw with perfect play",
          0, ttt.negamax(ttt.EMPTY))
    check("B2", "oracle", "takes the immediate win at cell 3",
          [2], ttt.best_moves(b("110220000")))
    check("B3", "oracle", "blocks the opponent's immediate win",
          [2], ttt.best_moves(b("110020000")))
    check("B4", "oracle", "prefers the faster of two wins",
          True, ttt.move_scores(b("110220000"))[2] >= 5)
    check("B5", "oracle", "all 9 opening moves draw",
          [0, 1, 2, 3, 4, 5, 6, 7, 8], ttt.best_moves(ttt.EMPTY))

    # --- group C: dataset ----------------------------------------------
    positions = ttt.all_positions()
    check("C1", "dataset", "reachable non-terminal positions", 4520, len(positions))
    check("C2", "dataset", "no duplicate positions",
          len(positions), len(set(positions)))
    check("C3", "dataset", "no terminal position in the dataset",
          0, sum(1 for p in positions if ttt.terminal(p)[0]))
    X, Y, M, boards = ttt.dataset()
    check("C4", "dataset", "one target row per position", len(positions), len(Y))
    check("C5", "dataset", "every target distribution sums to 1",
          True, all(abs(sum(y) - 1.0) < 1e-9 for y in Y))
    check("C6", "dataset", "no probability mass on an illegal move",
          True, all(all(y == 0.0 for y, m in zip(row, mask) if m == 0)
                    for row, mask in zip(Y, M)))
    check("C7", "dataset", "feature vector is 27 wide", 27, len(X[0]))
    check("C8", "dataset", "argmax of every target is a minimax-optimal move",
          True, all(max(range(9), key=lambda i: y[i]) in set(ttt.best_moves(bd))
                    for y, bd in zip(Y, boards)))

    # --- group D: the classifier ---------------------------------------
    agree = 0
    for bd in positions:
        mv, _, _ = model.pick(bd, "hard", rng)
        agree += mv in set(ttt.best_moves(bd))
    check("D1", "model", "optimal-move accuracy over all 4520 positions",
          4520, agree)
    p, _ = model.probs(ttt.EMPTY, 1.0)
    check("D2", "model", "probabilities sum to 1", True, abs(p.sum() - 1.0) < 1e-9)
    p2, _ = model.probs(b("100000000"), 1.0)
    check("D3", "model", "occupied cell receives probability 0", 0.0, float(p2[0]))
    check("D4", "model", "hard is deterministic across 50 calls", 1,
          len(set(model.pick(b("100020000"), "hard", rng)[0] for _ in range(50))))
    easy_picks = set(model.pick(b("100020000"), "easy", rng)[0] for _ in range(200))
    check("D5", "model", "easy explores more than one cell", True, len(easy_picks) > 1)

    # --- group E: protocol, validation and error handling --------------
    check("E1", "protocol", "ping reports the loaded model",
          True, handle({"cmd": "ping"}, model, rng)["ok"])
    r = handle({"cmd": "move", "board": "100000000", "difficulty": "hard"}, model, rng)
    check("E2", "protocol", "move returns a legal cell", True, r["move"] in ttt.legal_moves(b("100000000")))
    check("E3", "protocol", "unknown difficulty is rejected", False,
          handle({"cmd": "move", "board": "100000000", "difficulty": "nightmare"},
                 model, rng)["ok"])
    check("E4", "protocol", "already-won position is rejected", False,
          handle({"cmd": "move", "board": "111220000"}, model, rng)["ok"])
    check("E5", "protocol", "full board is rejected", False,
          handle({"cmd": "move", "board": "121212212"}, model, rng)["ok"])
    try:
        board_from_str("12")
        bad = "no error"
    except ValueError:
        bad = "ValueError"
    check("E6", "protocol", "malformed board raises", "ValueError", bad)
    try:
        board_from_str("100000003")
        bad2 = "no error"
    except ValueError:
        bad2 = "ValueError"
    check("E7", "protocol", "out-of-range cell value raises", "ValueError", bad2)
    check("E8", "protocol", "analyze returns a score for every legal move",
          8, len(handle({"cmd": "analyze", "board": "100000000"},
                        model, rng)["minimax_scores"]))

    # --- group F: latency ----------------------------------------------
    t0 = time.time()
    for _ in range(1000):
        model.probs(b("100020000"), 1.0)
    ms = (time.time() - t0)
    check("F1", "latency", "1000 inferences complete under 1 second",
          True, ms < 1.0)
    ROWS.append({"case": "F2", "group": "latency",
                 "description": "mean inference time (ms), measured",
                 "expected": "< 1.0", "actual": round(ms, 4),
                 "result": "PASS" if ms < 1.0 else "FAIL"})

    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["case", "group", "description",
                                           "expected", "actual", "result"])
        w.writeheader()
        w.writerows(ROWS)

    passed = sum(1 for r in ROWS if r["result"] == "PASS")
    for r in ROWS:
        if r["result"] == "FAIL":
            print("FAIL %s %s: expected %s, got %s"
                  % (r["case"], r["description"], r["expected"], r["actual"]))
    print("%d/%d passed -- wrote %s" % (passed, len(ROWS), out))
    return 0 if passed == len(ROWS) else 1


if __name__ == "__main__":
    sys.exit(main())
