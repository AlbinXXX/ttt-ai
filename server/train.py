"""Train the move classifier: 27 board features -> distribution over 9 cells.

Runs on the Mac mini. Pure numpy, no external deps beyond numpy.
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttt

HERE = os.path.dirname(os.path.abspath(__file__))
WEIGHTS = os.path.join(HERE, "model.npz")
HIDDEN = (128, 128)
EPOCHS = 4000
LR = 3e-3
SEED = 7
NEG = -1e4


def masked_softmax(z, mask):
    z = np.where(mask > 0, z, NEG)
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z) * mask
    return e / e.sum(axis=1, keepdims=True)


def init_params(rng, sizes):
    params = []
    for a, b in zip(sizes[:-1], sizes[1:]):
        W = rng.normal(0.0, np.sqrt(2.0 / a), size=(a, b))
        params.append([W, np.zeros(b)])
    return params


def forward(params, X):
    acts = [X]
    h = X
    for i, (W, b) in enumerate(params):
        z = h @ W + b
        h = np.maximum(z, 0.0) if i < len(params) - 1 else z
        acts.append(h)
    return acts


def main():
    print("building dataset from the minimax oracle ...")
    t0 = time.time()
    Xl, Yl, Ml, boards = ttt.dataset(beta=0.6)
    X = np.array(Xl, dtype=np.float64)
    Y = np.array(Yl, dtype=np.float64)
    M = np.array(Ml, dtype=np.float64)
    print("  %d positions, %.1fs" % (len(X), time.time() - t0))

    optimal = [set(ttt.best_moves(b)) for b in boards]

    rng = np.random.default_rng(SEED)
    sizes = (27,) + HIDDEN + (9,)
    params = init_params(rng, sizes)
    state = [[np.zeros_like(W), np.zeros_like(b), np.zeros_like(W), np.zeros_like(b)]
             for W, b in params]
    b1, b2, eps = 0.9, 0.999, 1e-8

    n = len(X)
    t0 = time.time()
    for ep in range(1, EPOCHS + 1):
        acts = forward(params, X)
        P = masked_softmax(acts[-1], M)
        loss = -np.sum(Y * np.log(np.clip(P, 1e-12, None))) / n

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
            c1 = 1 - b1 ** ep
            c2 = 1 - b2 ** ep
            W -= LR * (mW / c1) / (np.sqrt(vW / c2) + eps)
            b -= LR * (mb / c1) / (np.sqrt(vb / c2) + eps)

        if ep % 250 == 0 or ep == 1:
            picks = P.argmax(axis=1)
            acc = np.mean([p in o for p, o in zip(picks, optimal)])
            print("  epoch %4d  loss %.5f  optimal-move accuracy %.4f"
                  % (ep, loss, acc))

    acts = forward(params, X)
    P = masked_softmax(acts[-1], M)
    picks = P.argmax(axis=1)
    agree = [p in o for p, o in zip(picks, optimal)]
    acc = float(np.mean(agree))
    print("done in %.1fs -- final optimal-move accuracy %.4f (%d/%d)"
          % (time.time() - t0, acc, sum(agree), len(agree)))
    if acc < 1.0:
        bad = [i for i, ok in enumerate(agree) if not ok][:5]
        for i in bad:
            print("  miss: board=%s picked=%d optimal=%s"
                  % ("".join(str(v) for v in boards[i]), picks[i], sorted(optimal[i])))

    flat = {}
    for i, (W, b) in enumerate(params):
        flat["W%d" % i] = W
        flat["b%d" % i] = b
    np.savez(WEIGHTS, **flat)
    meta = {"sizes": list(sizes), "accuracy": acc, "positions": int(n),
            "beta": 0.6, "trained_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(os.path.join(HERE, "model.json"), "w") as fh:
        json.dump(meta, fh, indent=2)
    print("wrote %s (%d layers)" % (WEIGHTS, len(params)))


if __name__ == "__main__":
    main()
