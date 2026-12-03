"""Week 5 experiment: does the classifier add measurable value, and how much
capacity does it need?

Compares, on identical data and identical test conditions:
  - random legal move            (lower bound)
  - minimax oracle               (non-AI baseline, exact)
  - linear softmax classifier    (27 -> 9, no hidden layer)
  - small MLP                    (27 -> 16 -> 9)
  - deployed MLP                 (27 -> 128 -> 128 -> 9)
and sweeps the temperature knob that produces the difficulty levels.
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
np.seterr(all="ignore")
import ttt
from train import EPOCHS, LR, forward, init_params, masked_softmax

GAMES = 2000


def train_model(hidden, X, Y, M, epochs=EPOCHS, seed=7):
    rng = np.random.default_rng(seed)
    sizes = (27,) + tuple(hidden) + (9,)
    params = init_params(rng, sizes)
    state = [[np.zeros_like(W), np.zeros_like(b), np.zeros_like(W), np.zeros_like(b)]
             for W, b in params]
    b1, b2, eps = 0.9, 0.999, 1e-8
    n = len(X)
    t0 = time.time()
    for ep in range(1, epochs + 1):
        acts = forward(params, X)
        P = masked_softmax(acts[-1], M)
        g = (P - Y) / n
        for i in range(len(params) - 1, -1, -1):
            W, b = params[i]
            gW = acts[i].T @ g
            gb = g.sum(axis=0)
            if i > 0:
                g = (g @ W.T) * (acts[i] > 0)
            mW, mb, vW, vb = state[i]
            mW[:] = b1 * mW + (1 - b1) * gW
            mb[:] = b1 * mb + (1 - b1) * gb
            vW[:] = b2 * vW + (1 - b2) * gW * gW
            vb[:] = b2 * vb + (1 - b2) * gb * gb
            W -= LR * (mW / (1 - b1 ** ep)) / (np.sqrt(vW / (1 - b2 ** ep)) + eps)
            b -= LR * (mb / (1 - b1 ** ep)) / (np.sqrt(vb / (1 - b2 ** ep)) + eps)
    return params, time.time() - t0, sum(W.size + b.size for W, b in params)


def logits_of(params, board):
    h = np.array(ttt.encode(board), dtype=np.float64)
    for i, (W, b) in enumerate(params):
        h = h @ W + b
        if i < len(params) - 1:
            h = np.maximum(h, 0.0)
    return h


def pick_argmax(params, board):
    z = logits_of(params, board)
    return int(np.argmax(np.where([board[c] == 0 for c in range(9)], z, -1e4)))


def pick_temp(params, board, T, rng):
    z = logits_of(params, board)
    mask = np.array([1.0 if board[c] == 0 else 0.0 for c in range(9)])
    zz = np.where(mask > 0, z / max(T, 1e-6), -1e4)
    zz -= zz.max()
    e = np.exp(zz) * mask
    return int(rng.choice(9, p=e / e.sum()))


def exhaustive(move_fn, model_player):
    """Every opponent line against a deterministic policy."""
    res = {"win": 0, "draw": 0, "loss": 0, "nodes": 0}

    def walk(board):
        res["nodes"] += 1
        done, w = ttt.terminal(board)
        if done:
            res["draw" if w == 0 else ("win" if w == model_player else "loss")] += 1
            return
        me = ttt.player_to_move(board)
        if me == model_player:
            walk(ttt.play(board, move_fn(board), me))
        else:
            for c in ttt.legal_moves(board):
                walk(ttt.play(board, c, me))

    walk(ttt.EMPTY)
    return res


def series(move_fn, opponent, rng, games=GAMES):
    tally = {"win": 0, "draw": 0, "loss": 0}
    for g in range(games):
        mp = 1 if g % 2 == 0 else 2
        board = ttt.EMPTY
        while True:
            done, w = ttt.terminal(board)
            if done:
                tally["draw" if w == 0 else ("win" if w == mp else "loss")] += 1
                break
            me = ttt.player_to_move(board)
            c = move_fn(board) if me == mp else opponent(board, rng)
            board = ttt.play(board, c, me)
    return tally


def pct(t, k, games=GAMES):
    return 100.0 * t[k] / games


def main():
    print("building the shared experimental dataset ...")
    Xl, Yl, Ml, boards = ttt.dataset(beta=0.6)
    X, Y, M = (np.array(v, dtype=np.float64) for v in (Xl, Yl, Ml))
    optimal = [set(ttt.best_moves(b)) for b in boards]
    print("  %d positions, identical for every model\n" % len(X))

    rng = np.random.default_rng(11)
    rnd = lambda b, r: int(r.choice(ttt.legal_moves(b)))
    perfect = lambda b, r: int(ttt.best_moves(b)[r.integers(len(ttt.best_moves(b)))])

    configs = [("linear (no hidden layer)", ()),
               ("MLP 16", (16,)),
               ("MLP 128-128 (deployed)", (128, 128))]
    results = []
    for name, hidden in configs:
        params, secs, nparams = train_model(hidden, X, Y, M)
        picks = [pick_argmax(params, b) for b in boards]
        acc = float(np.mean([p in o for p, o in zip(picks, optimal)]))
        fn = lambda b, _p=params: pick_argmax(_p, b)
        ex = {p: exhaustive(fn, p) for p in (1, 2)}
        losses = ex[1]["loss"] + ex[2]["loss"]
        vs_rand = series(fn, rnd, np.random.default_rng(5))
        vs_perf = series(fn, perfect, np.random.default_rng(5))
        results.append({
            "model": name, "params": nparams, "train_s": round(secs, 1),
            "accuracy": round(acc, 4), "exhaustive_losses": losses,
            "vs_random": vs_rand, "vs_perfect": vs_perf,
        })
        print("%-26s %6d params  acc %.4f  exhaustive losses %d  "
              "vs random %.1f/%.1f/%.1f  vs perfect %.1f/%.1f/%.1f"
              % (name, nparams, acc, losses,
                 pct(vs_rand, "win"), pct(vs_rand, "draw"), pct(vs_rand, "loss"),
                 pct(vs_perf, "win"), pct(vs_perf, "draw"), pct(vs_perf, "loss")))

    # ---- baselines on the same test conditions ------------------------
    print()
    for label, fn in (("random legal move", lambda b: int(np.random.default_rng().choice(ttt.legal_moves(b)))),
                      ("minimax oracle (baseline)", lambda b: ttt.best_moves(b)[0])):
        vr = series(fn, rnd, np.random.default_rng(5))
        vp = series(fn, perfect, np.random.default_rng(5))
        print("%-26s %22s  vs random %.1f/%.1f/%.1f  vs perfect %.1f/%.1f/%.1f"
              % (label, "", pct(vr, "win"), pct(vr, "draw"), pct(vr, "loss"),
                 pct(vp, "win"), pct(vp, "draw"), pct(vp, "loss")))
        results.append({"model": label, "vs_random": vr, "vs_perfect": vp})

    # ---- latency -------------------------------------------------------
    print("\nlatency per move (mean of 2000 calls on an unseen position):")
    deployed, _, _ = train_model((128, 128), X, Y, M)
    pos = tuple(int(c) for c in "100020000")
    t0 = time.time()
    for _ in range(2000):
        pick_argmax(deployed, pos)
    cls_ms = (time.time() - t0) / 2000 * 1000
    t0 = time.time()
    for _ in range(2000):
        ttt.best_moves(pos)
    warm_ms = (time.time() - t0) / 2000 * 1000
    cold = []
    for _ in range(20):
        ttt._memo.clear()
        t0 = time.time()
        ttt.best_moves(ttt.EMPTY)
        cold.append((time.time() - t0) * 1000)
    print("  classifier forward pass        %.4f ms" % cls_ms)
    print("  minimax, memo already warm     %.4f ms" % warm_ms)
    print("  minimax, cold solve from empty %.2f ms" % np.mean(cold))
    timing = {"classifier_ms": round(cls_ms, 4), "minimax_warm_ms": round(warm_ms, 4),
              "minimax_cold_ms": round(float(np.mean(cold)), 2)}

    # ---- temperature sweep --------------------------------------------
    print("\ntemperature sweep on the deployed model (difficulty is one knob):")
    sample_rng = np.random.default_rng(3)
    sample = [boards[i] for i in sample_rng.choice(len(boards), 2000)]
    sweep = []
    for T in (0.0, 0.25, 0.5, 0.75, 1.0, 2.0, 4.0, 6.0, 10.0):
        r = np.random.default_rng(21)
        if T == 0.0:
            mv = lambda b: pick_argmax(deployed, b)
        else:
            mv = lambda b, _T=T: pick_temp(deployed, b, _T, r)
        bad = sum(1 for b in sample if mv(b) not in set(ttt.best_moves(b)))
        vr = series(mv, rnd, np.random.default_rng(5), games=600)
        sweep.append({"T": T, "blunder_pct": round(100.0 * bad / len(sample), 1),
                      "vs_random_loss_pct": round(pct(vr, "loss", 600), 1)})
        print("  T = %5.2f   blunders %5.1f%%   loses %5.1f%% of games to a random player"
              % (T, sweep[-1]["blunder_pct"], sweep[-1]["vs_random_loss_pct"]))

    with open("experiment_results.json", "w") as fh:
        json.dump({"models": results, "timing": timing, "temperature_sweep": sweep,
                   "games_per_matchup": GAMES}, fh, indent=2)
    print("\nwrote experiment_results.json")


if __name__ == "__main__":
    main()
