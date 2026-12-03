"""Model host for the tic-tac-toe classifier.

Speaks newline-delimited JSON on stdin/stdout so it can be driven straight
through an SSH pipe, one long-lived process per game session.

Requests:
  {"cmd":"ping"}
  {"cmd":"move","board":"120000000","difficulty":"easy|medium|hard"}
  {"cmd":"analyze","board":"120000000"}
Every reply is one JSON line with "ok": true/false.
"""
import json
import os
import sys
import time

import numpy as np

# Accelerate on Apple Silicon emits spurious FP warnings for 1-D matmul.
np.seterr(all="ignore")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttt
from mnk import Game

HERE = os.path.dirname(os.path.abspath(__file__))

# the search baselines, for live battles against the classifier
G3 = Game(3, 3)
ALGOS = ("random", "minimax", "alphabeta")

# Ceilings so a live battle cannot hang the pipe. 3x3 minimax needs 549,945
# nodes and finishes inside the first; anything larger is stopped and says so.
MINIMAX_NODE_CAP = 600000
AB_TIME_CAP_S = 1.2

# Larger boards are loaded on demand: one Game and one set of weights each.
_BIG = {}


def big(n, k):
    """(Game, layers, meta) for an n x n board, loaded once and cached."""
    key = (n, k)
    if key in _BIG:
        return _BIG[key]
    mp = os.path.join(HERE, "model_%dx%d_k%d.npz" % (n, n, k))
    if not os.path.exists(mp):
        raise ValueError("no trained model for %dx%d k=%d" % (n, n, k))
    z = np.load(mp)
    layers, i = [], 0
    while ("W%d" % i) in z:
        layers.append((z["W%d" % i], z["b%d" % i]))
        i += 1
    meta = {}
    jp = os.path.join(HERE, "meta_%dx%d_k%d.json" % (n, n, k))
    if os.path.exists(jp):
        with open(jp) as fh:
            meta = json.load(fh)
    _BIG[key] = (Game(n, k), layers, meta)
    return _BIG[key]


def available_boards():
    out = []
    for fn in sorted(os.listdir(HERE)):
        if fn.startswith("model_") and fn.endswith(".npz"):
            try:
                core = fn[len("model_"):-len(".npz")]
                dims, kk = core.split("_k")
                n = int(dims.split("x")[0])
                out.append({"n": n, "k": int(kk), "cells": n * n})
            except Exception:
                continue
    return out


def hybrid_pick(g, layers, board, depth=2, top_k=4):
    """Policy-guided alpha-beta: the network ranks the moves, the search
    explores only its top_k, in that order. Pruning therefore starts from a
    good guess, which is what lets a shallow search punch above its depth."""
    me = g.to_move(board)
    z = big_logits(g, layers, board)
    legal = g.legal(board)
    ranked = sorted(legal, key=lambda c: -z[c])[:max(1, top_k)]
    stats = {"nodes": 0, "cutoffs": 0, "tt_hits": 0, "timeout": False}
    tt = {}
    best, best_c, alpha = -10 ** 9, ranked[0], -10 ** 9
    for c in ranked:
        v, _ = g.alphabeta(g.play(board, c, me), depth - 1, -10 ** 9, -alpha,
                           stats, tt, None)
        v = -v
        if v > best:
            best, best_c = v, c
            alpha = max(alpha, v)
    return int(best_c), best, stats


def _enc_of(g):
    """Which input encoding this board's model expects, from its meta file."""
    key = (g.n, g.k)
    ent = _BIG.get(key)
    return (ent[2].get("encoding", "plain") if ent else "plain")


def big_logits(g, layers, board):
    # The model records which encoding it was trained on; using the other one
    # silently feeds the network the wrong number of inputs.
    h = np.array(g.encode_feat(board) if _enc_of(g) == "feat" else g.encode(board),
                 dtype=np.float64)
    for i, (W, b) in enumerate(layers):
        h = h @ W + b
        if i < len(layers) - 1:
            h = np.maximum(h, 0.0)
    return h

# Temperature applied to the classifier's logits. One model, three
# difficulties: flat sampling blunders, sharp sampling plays the oracle.
DIFFICULTY = {
    "easy":   {"temperature": 6.0,  "sample": True},
    "medium": {"temperature": 0.75, "sample": True},
    "hard":   {"temperature": 0.0,  "sample": False},
}


class Model(object):
    def __init__(self, path=None):
        path = path or os.path.join(HERE, "model.npz")
        z = np.load(path)
        self.layers = []
        i = 0
        while ("W%d" % i) in z:
            self.layers.append((z["W%d" % i], z["b%d" % i]))
            i += 1
        meta_path = os.path.join(HERE, "model.json")
        self.meta = {}
        if os.path.exists(meta_path):
            with open(meta_path) as fh:
                self.meta = json.load(fh)
        self.meta["layers"] = len(self.layers)
        self.meta["parameters"] = int(sum(W.size + b.size for W, b in self.layers))

    def logits(self, board):
        h = np.array(ttt.encode(board), dtype=np.float64)
        for i, (W, b) in enumerate(self.layers):
            h = h @ W + b
            if i < len(self.layers) - 1:
                h = np.maximum(h, 0.0)
        return h

    def probs(self, board, temperature=1.0):
        z = self.logits(board)
        mask = np.array([1.0 if board[c] == 0 else 0.0 for c in range(9)])
        t = max(float(temperature), 1e-6)
        zz = np.where(mask > 0, z / t, -1e4)
        zz = zz - zz.max()
        e = np.exp(zz) * mask
        return e / e.sum(), z

    def pick(self, board, difficulty, rng):
        cfg = DIFFICULTY[difficulty]
        p, raw = self.probs(board, cfg["temperature"] or 1.0)
        if cfg["sample"]:
            move = int(rng.choice(9, p=p))
        else:
            move = int(np.argmax(np.where(
                [board[c] == 0 for c in range(9)], raw, -1e4)))
        return move, p, raw


def board_from_str(s):
    s = (s or "").strip()
    if len(s) != 9 or any(ch not in "012" for ch in s):
        raise ValueError("board must be 9 chars of 0/1/2, got %r" % s)
    return tuple(int(ch) for ch in s)


def handle(req, model, rng):
    cmd = req.get("cmd", "move")
    if cmd == "ping":
        return {"ok": True, "model": model.meta,
                "difficulties": sorted(DIFFICULTY),
                "algos": list(ALGOS),
                "boards": available_boards(),
                "host": os.uname().nodename}
    if cmd in ("nmove", "nsearch", "nhybrid"):
        # Same two moves, on a board of any trained size. The oracle check is
        # optional here: on a large board it costs more than the move itself.
        n, k = int(req.get("n", 3)), int(req.get("k", 3))
        g, layers, meta = big(n, k)
        cells = tuple(int(c) for c in req.get("board", ""))
        if len(cells) != g.size or any(c not in (0, 1, 2) for c in cells):
            return {"ok": False, "error": "board must be %d digits" % g.size}
        done, w = g.terminal(cells)
        if done:
            return {"ok": False, "error": "position is already terminal",
                    "winner": w}
        if cmd == "nhybrid":
            t0 = time.time()
            move, score, st = hybrid_pick(
                g, layers, cells,
                depth=int(req.get("depth") or 2),
                top_k=int(req.get("top_k") or 4))
            return {"ok": True, "move": move, "nodes": int(st["nodes"]),
                    "search_ms": round((time.time() - t0) * 1000.0, 3),
                    "infer_ms": round((time.time() - t0) * 1000.0, 3),
                    "score": score, "player": "hybrid",
                    "depth": int(req.get("depth") or 2),
                    "top_k": int(req.get("top_k") or 4),
                    "n": n, "k": k, "board_cells": g.size}

        if cmd == "nmove":
            t0 = time.time()
            z = big_logits(g, layers, cells)
            mask = np.array([1.0 if cells[c] == 0 else 0.0 for c in range(g.size)])
            t = float(req.get("temperature", 0.0) or 0.0)
            if t > 0:
                zz = np.where(mask > 0, z / t, -1e4)
                zz -= zz.max()
                e = np.exp(zz) * mask
                p = e / e.sum()
                move = int(rng.choice(g.size, p=p))
            else:
                zz = np.where(mask > 0, z, -1e4)
                zz = zz - zz.max()
                e = np.exp(zz) * mask
                p = e / e.sum()
                move = int(np.argmax(np.where(mask > 0, z, -1e9)))
            ms = (time.time() - t0) * 1000.0
            return {"ok": True, "move": move, "nodes": 0,
                    "infer_ms": round(ms, 4),
                    "probs": [round(float(x), 5) for x in p],
                    "confidence": round(float(p[move]), 5),
                    "n": n, "k": k, "board_cells": g.size,
                    "heldout_top1": meta.get("heldout_top1")}
        algo = req.get("algo", "alphabeta")
        if algo not in ALGOS:
            return {"ok": False, "error": "unknown algo %r" % algo}
        depth = req.get("depth")
        depth = int(depth) if depth else None
        t0 = time.time()
        capped = False
        if algo == "random":
            move = int(rng.choice(g.legal(cells)))
            nodes, score = 0, None
        elif algo == "minimax":
            move, score, st = g.best_move_minimax(cells,
                                                  max_nodes=MINIMAX_NODE_CAP)
            nodes = st["nodes"]
            capped = st.get("capped", False)
        else:
            # an exhaustive search of an open large board never returns, so
            # full depth here means "as deep as it gets in AB_TIME_CAP_S"
            budget = None if depth else AB_TIME_CAP_S
            move, score, st = g.best_move_ab(cells, depth=depth,
                                             time_budget=budget)
            nodes = st["nodes"]
            capped = st.get("timeout", False)
        return {"ok": True, "move": int(move), "algo": algo, "depth": depth,
                "nodes": int(nodes), "score": score, "capped": bool(capped),
                "node_cap": MINIMAX_NODE_CAP, "time_cap_s": AB_TIME_CAP_S,
                "search_ms": round((time.time() - t0) * 1000.0, 3),
                "n": n, "k": k, "board_cells": g.size}

    board = board_from_str(req.get("board"))
    is_term, w = ttt.terminal(board)
    if is_term:
        return {"ok": False, "error": "position is already terminal",
                "winner": w}
    scores = ttt.move_scores(board)
    optimal = ttt.best_moves(board)

    if cmd == "search":
        # One move from a search baseline, with the work it took. This is
        # what makes the cost difference visible move by move.
        algo = req.get("algo", "alphabeta")
        if algo not in ALGOS:
            return {"ok": False, "error": "unknown algo %r" % algo}
        depth = req.get("depth")
        depth = int(depth) if depth else None
        t0 = time.time()
        capped = False
        if algo == "random":
            legal = ttt.legal_moves(board)
            move = int(rng.choice(legal))
            nodes, score = 0, None
        elif algo == "minimax":
            move, score, st = G3.best_move_minimax(board,
                                                   max_nodes=MINIMAX_NODE_CAP)
            nodes = st["nodes"]
            capped = st.get("capped", False)
        else:
            move, score, st = G3.best_move_ab(board, depth=depth)
            nodes = st["nodes"]
            capped = st.get("timeout", False)
        ms = (time.time() - t0) * 1000.0
        return {
            "ok": True, "move": int(move), "algo": algo, "depth": depth,
            "nodes": int(nodes), "search_ms": round(ms, 3),
            "capped": bool(capped), "node_cap": MINIMAX_NODE_CAP,
            "score": score, "optimal_moves": optimal,
            "was_optimal": int(move) in optimal,
            "to_move": ttt.player_to_move(board),
        }

    if cmd == "analyze":
        out = {"ok": True, "board": req.get("board"),
               "to_move": ttt.player_to_move(board),
               "minimax_scores": dict((str(k), v) for k, v in scores.items()),
               "optimal_moves": optimal, "views": {}}
        for name, cfg in sorted(DIFFICULTY.items()):
            p, _ = model.probs(board, cfg["temperature"] or 1.0)
            out["views"][name] = [round(float(x), 5) for x in p]
        return out

    diff = req.get("difficulty", "hard")
    if diff not in DIFFICULTY:
        return {"ok": False, "error": "unknown difficulty %r" % diff}
    t0 = time.time()
    move, p, raw = model.pick(board, diff, rng)
    return {
        "ok": True,
        "move": move,
        "difficulty": diff,
        "temperature": DIFFICULTY[diff]["temperature"],
        "probs": [round(float(x), 5) for x in p],
        "confidence": round(float(p[move]), 5),
        "optimal_moves": optimal,
        "was_optimal": move in optimal,
        "move_score": scores.get(move),
        "best_score": max(scores.values()),
        "to_move": ttt.player_to_move(board),
        "infer_ms": round((time.time() - t0) * 1000.0, 3),
    }


def main():
    seed = int(os.environ.get("TTT_SEED", "0")) or None
    rng = np.random.default_rng(seed)
    try:
        model = Model()
    except Exception as exc:  # noqa: BLE001
        sys.stdout.write(json.dumps({"ok": False, "error":
                                     "model not loaded: %s" % exc}) + "\n")
        sys.stdout.flush()
        return 1
    sys.stdout.write(json.dumps({"ok": True, "ready": True,
                                 "model": model.meta}) + "\n")
    sys.stdout.flush()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            if req.get("cmd") == "quit":
                break
            resp = handle(req, model, rng)
        except Exception as exc:  # noqa: BLE001
            resp = {"ok": False, "error": str(exc)}
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
