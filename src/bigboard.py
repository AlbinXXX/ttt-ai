"""Larger-board experiment: classifier against minimax and alpha-beta.

Three stages, run on the host:

    python3 bigboard.py data  --n 4 --k 4 --depth 6 --samples 24000
    python3 bigboard.py train --n 4 --k 4
    python3 bigboard.py eval  --n 4 --k 4 --games 300

The oracle is alpha-beta at a fixed depth, applied identically to every
sampled position. The classifier is trained to imitate it, then both are put
in the same games under the same conditions. On a board this size the
positions are sampled rather than enumerated, so for the first time there is
a genuine held-out test set.
"""
import argparse
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
np.seterr(all="ignore")
from mnk import Game

HERE = os.path.dirname(os.path.abspath(__file__))

# Which input encoding to use. "plain" = 3 one-hot planes, "feat" = those plus
# the per-cell line structure (see Game.encode_feat).
ENC = "plain"


def enc(g, b):
    return g.encode_feat(b) if ENC == "feat" else g.encode(b)


def tag(n, k):
    return "%dx%d_k%d" % (n, n, k)


def paths(n, k, suffix=""):
    t = tag(n, k)
    return (os.path.join(HERE, "data_%s.npz" % t),
            os.path.join(HERE, "model_%s%s.npz" % (t, suffix)),
            os.path.join(HERE, "meta_%s%s.json" % (t, suffix)))


# ===================================================================== data
def sample_positions(g, count, seed=11, max_stones=None):
    """Positions reached by semi-random play: a mix of random moves and
    greedy ones, so the set is not all nonsense nor all one opening."""
    rng = random.Random(seed)
    seen = set()
    out = []
    cap = max_stones if max_stones is not None else g.size - 1
    # a small board can simply run out of distinct positions, so stop asking
    stale = 0
    while len(out) < count and stale < 3000:
        before = len(out)
        b = g.empty
        while True:
            done, _ = g.terminal(b)
            if done or g.filled(b) > cap:
                break
            if b not in seen and g.filled(b) > 0:
                seen.add(b)
                out.append(b)
                if len(out) >= count:
                    break
            me = g.to_move(b)
            legal = g.legal(b)
            # 25% of moves are "sensible" (block or extend), rest random,
            # which keeps the distribution close to real play
            if rng.random() < 0.25:
                best, bc = -10 ** 9, legal[0]
                for c in legal:
                    v = g.evaluate(g.play(b, c, me), me)
                    if v > best:
                        best, bc = v, c
                c = bc
            else:
                c = rng.choice(legal)
            b = g.play(b, c, me)
        stale = 0 if len(out) > before else stale + 1
    if len(out) < count:
        print("  board exhausted at %d distinct positions (asked for %d)"
              % (len(out), count))
    return out


def build_data(n, k, depth, samples, beta=0.6):
    g = Game(n, k)
    data_p, _, _ = paths(n, k)
    print("sampling %d positions on %s ..." % (samples, tag(n, k)))
    pos = sample_positions(g, samples)
    print("  %d distinct positions" % len(pos))

    X, Y, M = [], [], []
    t0 = time.time()
    nodes = 0
    for i, b in enumerate(pos):
        best, scored = g.optimal_moves(b, depth=depth)
        mask = [1.0 if c in scored else 0.0 for c in range(g.size)]
        vals = np.array([scored.get(c, 0.0) for c in range(g.size)], dtype=np.float64)
        # scores can be large on a heuristic scale; standardise per position
        legal_vals = vals[np.array(mask) > 0]
        spread = legal_vals.max() - legal_vals.min()
        if spread > 0:
            vals = (vals - legal_vals.min()) / spread
        z = np.where(np.array(mask) > 0, beta * 6.0 * vals, -1e4)
        z = z - z.max()
        e = np.exp(z) * np.array(mask)
        X.append(enc(g, b))
        Y.append((e / e.sum()).tolist())
        M.append(mask)
        if (i + 1) % 2000 == 0:
            print("  labelled %6d / %d  (%.0fs)" % (i + 1, len(pos), time.time() - t0))
    print("  labelling took %.0fs" % (time.time() - t0))

    X = np.array(X, dtype=np.float32)
    Y = np.array(Y, dtype=np.float32)
    M = np.array(M, dtype=np.float32)
    boards = np.array([list(b) for b in pos], dtype=np.int8)
    rng = np.random.default_rng(3)
    idx = rng.permutation(len(X))
    cut = int(len(X) * 0.85)
    np.savez_compressed(data_p, X=X, Y=Y, M=M, boards=boards,
                        train=idx[:cut], test=idx[cut:],
                        n=n, k=k, depth=depth)
    print("wrote %s  (%d train, %d held out)" % (data_p, cut, len(X) - cut))


# ================================================= repair the tactical labels
def repair_targets(n, k):
    """Teach the ladder a strong human player uses, in order of force.

    build_data min-max normalises each position to [0,1] before the softmax,
    which throws away the difference between "this move wins the game" and
    "this move is slightly nicer". On 6x6 that left a winning move holding 15%
    of the mass among ~30 quiet moves, and the network duly learned to ignore
    it.

        1 WIN       complete a line now
        2 BLOCK     they can complete one and we cannot, so the cell is forced
        3 FORK      make two threats at once -- they can only answer one
        4 ANTI-FORK take the square they would have forked on

    1 to 3 are theorems. A fork is a forced win because the opponent has no
    immediate threat at that point (step 2 already excluded it) and a stone
    can never create a threat for them; checked against exact minimax on 3x3,
    174 fork moves, 0 that were not optimal. Step 4 is the standard human rule
    and is NOT proven optimal, so it is applied only when nothing above fires
    and is reported separately.

    Everything here is decided from the rules alone, so no oracle call is
    needed: rewriting Y costs seconds, re-labelling would cost hours.
    """
    g = Game(n, k)
    data_p = paths(n, k)[0]
    d = dict(np.load(data_p))
    boards = [tuple(int(v) for v in r) for r in d["boards"]]
    Y = d["Y"].astype(np.float64)
    counts = {"win": 0, "block": 0, "fork": 0, "antifork": 0, "left": 0}
    for i, b in enumerate(boards):
        if g.terminal(b)[0]:
            continue
        me = g.to_move(b)
        them = 2 if me == 1 else 1
        cells = g.threat_cells(b, me)
        kind = "win"
        if not cells:
            cells = g.threat_cells(b, them)
            kind = "block"
        if not cells:
            cells = g.fork_cells(b, me)
            kind = "fork"
        if not cells:
            cells = g.fork_cells(b, them)
            kind = "antifork"
        if not cells:
            counts["left"] += 1
            continue
        row = np.zeros(g.size)
        row[cells] = 1.0 / len(cells)
        Y[i] = row
        counts[kind] += 1
    d["Y"] = Y.astype(np.float32)
    np.savez_compressed(data_p, **d)
    print("repaired %s of %d rows: %d win, %d block, %d fork, %d anti-fork, "
          "%d left to the oracle"
          % (tag(n, k), len(boards), counts["win"], counts["block"],
             counts["fork"], counts["antifork"], counts["left"]))


# ================================= learn where THIS opponent cannot see
def make_target(g, b, depth, beta=0.6):
    """The same soft target build_data uses, at a chosen search depth."""
    _, scored = g.optimal_moves(b, depth=depth)
    mask = np.array([1.0 if c in scored else 0.0 for c in range(g.size)])
    vals = np.array([scored.get(c, 0.0) for c in range(g.size)], dtype=np.float64)
    legal = vals[mask > 0]
    spread = legal.max() - legal.min()
    if spread > 0:
        vals = (vals - legal.min()) / spread
    z = np.where(mask > 0, beta * 6.0 * vals, -1e4)
    z = z - z.max()
    e = np.exp(z) * mask
    return e / e.sum(), mask


def ladder_cells(g, b):
    """Win / block / fork / anti-fork, or None if none of them applies."""
    me = g.to_move(b)
    them = 2 if me == 1 else 1
    for cells in (g.threat_cells(b, me), g.threat_cells(b, them),
                  g.fork_cells(b, me), g.fork_cells(b, them)):
        if cells:
            return cells
    return None


def collect_vs(n, k, opp_depth=2, label_depth=4, games=60, temp=0.6, seed=17):
    """Positions from real games against alpha-beta, labelled by a DEEPER search.

    Two separate ideas, both deliberate:

    1. Distribution. The training set was sampled from semi-random play, which
       is not the distribution the model actually faces. These positions come
       out of games against the opponent it is judged against.

    2. Horizon. A depth-2 search cannot see a threat three moves out. Labelling
       these positions at a greater depth teaches the model exactly the things
       that opponent is blind to.

    This is openly opponent-specific: it should help most against the depth it
    was collected against, so the evaluation reports other depths too.
    """
    g = Game(n, k)
    layers = load_model(n, k)
    rng = random.Random(seed)
    nprng = np.random.default_rng(seed)
    seen, pos = set(), []
    for gi in range(games):
        net_side = 1 if gi % 2 == 0 else 2
        b = g.empty
        for _ in range(2):                       # varied openings
            if g.terminal(b)[0]:
                break
            b = g.play(b, rng.choice(g.legal(b)), g.to_move(b))
        while True:
            if g.terminal(b)[0]:
                break
            me = g.to_move(b)
            if me == net_side:
                if b not in seen:
                    seen.add(b)
                    pos.append(b)
                c = net_move(g, layers, b, rng=nprng, temperature=temp)
            else:
                c = g.best_move_ab(b, depth=opp_depth)[0]
            if c is None or b[c] != 0:
                c = rng.choice(g.legal(b))
            b = g.play(b, c, me)
    print("%s: %d distinct positions from %d games vs alpha-beta d%d"
          % (tag(n, k), len(pos), games, opp_depth))

    t0 = time.time()
    X, Y, M, B = [], [], [], []
    for i, b in enumerate(pos):
        cells = ladder_cells(g, b)
        if cells:
            y = np.zeros(g.size)
            y[cells] = 1.0 / len(cells)
            m = np.array([1.0 if b[c] == 0 else 0.0 for c in range(g.size)])
        else:
            y, m = make_target(g, b, label_depth)
        X.append(enc(g, b))
        Y.append(y)
        M.append(m)
        B.append(list(b))
        if (i + 1) % 400 == 0:
            print("  labelled %5d / %d at depth %d  (%.0fs)"
                  % (i + 1, len(pos), label_depth, time.time() - t0))

    base_p = os.path.join(HERE, "data_%s.ladder.npz" % tag(n, k))
    src = base_p if os.path.exists(base_p) else paths(n, k)[0]
    d = dict(np.load(src))
    nX = np.concatenate([d["X"], np.array(X, dtype=np.float32)])
    nY = np.concatenate([d["Y"], np.array(Y, dtype=np.float32)])
    nM = np.concatenate([d["M"], np.array(M, dtype=np.float32)])
    nB = np.concatenate([d["boards"], np.array(B, dtype=np.int8)])
    base = len(d["X"])
    # the new rows are training material only; the held-out split is untouched
    tr = np.concatenate([d["train"], np.arange(base, base + len(X))])
    np.savez_compressed(paths(n, k)[0], X=nX, Y=nY, M=nM, boards=nB,
                        train=tr, test=d["test"], n=n, k=k, depth=d["depth"])
    print("  merged: %d + %d = %d train rows, %d held out (unchanged)"
          % (len(d["train"]), len(X), len(tr), len(d["test"])))


def reencode(n, k):
    """Rebuild the network inputs from the boards already stored.

    The labels do not change, only how the position is presented, so this
    costs seconds instead of the hours a re-label would."""
    g = Game(n, k)
    data_p = paths(n, k)[0]
    d = dict(np.load(data_p))
    boards = [tuple(int(v) for v in r) for r in d["boards"]]
    t0 = time.time()
    d["X"] = np.array([enc(g, b) for b in boards], dtype=np.float32)
    np.savez_compressed(data_p, **d)
    print("re-encoded %s as '%s': %d rows, %d inputs each (%.0fs)"
          % (tag(n, k), ENC, len(boards), d["X"].shape[1], time.time() - t0))


# ============================================ free data: the board's symmetries
def symmetries(n):
    """The 8 maps of the dihedral group, as index permutations.

    A rotated or mirrored position is the same position, and its best move is
    the same move carried along. Labelling costs 0.3 s per 6x6 position, so
    this is the only way to get more training data for nothing.
    """
    ident = [(r, c) for r in range(n) for c in range(n)]
    perms, seen = [], set()
    for flip in (False, True):
        pts = [(r, n - 1 - c) if flip else (r, c) for (r, c) in ident]
        for _ in range(4):
            pts = [(c, n - 1 - r) for (r, c) in pts]          # rotate 90
            key = tuple(r * n + c for (r, c) in pts)
            if key not in seen:
                seen.add(key)
                perms.append(list(key))
    return perms


def augment(n, k):
    """Expand the TRAIN split by every symmetry. The test split is left alone,
    so held-out numbers stay honest and no rotation of a test position can
    leak into training."""
    g = Game(n, k)
    data_p = paths(n, k)[0]
    d = dict(np.load(data_p))
    boards, Y, M = d["boards"], d["Y"], d["M"]
    tr, te = list(d["train"]), list(d["test"])
    perms = symmetries(n)
    print("%s: %d symmetries, %d train rows in" % (tag(n, k), len(perms), len(tr)))

    test_keys = set(tuple(int(v) for v in boards[i]) for i in te)
    nb, nY, nM, new_tr = [], [], [], []
    seen = set()
    for i in tr:
        b0 = [int(v) for v in boards[i]]
        for P in perms:
            b = [0] * (n * n)
            y = [0.0] * (n * n)
            m = [0.0] * (n * n)
            for src, dst in enumerate(P):
                b[dst] = b0[src]
                y[dst] = float(Y[i][src])
                m[dst] = float(M[i][src])
            key = tuple(b)
            # a symmetry of a held-out position must never enter training
            if key in seen or key in test_keys:
                continue
            seen.add(key)
            new_tr.append(len(nb))
            nb.append(b)
            nY.append(y)
            nM.append(m)
    base = len(nb)
    for i in te:                       # keep the test rows, unrotated
        nb.append([int(v) for v in boards[i]])
        nY.append([float(v) for v in Y[i]])
        nM.append([float(v) for v in M[i]])
    new_te = list(range(base, len(nb)))
    X = np.array([enc(g, tuple(b)) for b in nb], dtype=np.float32)
    np.savez_compressed(data_p, X=X, Y=np.array(nY, dtype=np.float32),
                        M=np.array(nM, dtype=np.float32),
                        boards=np.array(nb, dtype=np.int8),
                        train=np.array(new_tr), test=np.array(new_te),
                        n=n, k=k, depth=d["depth"])
    print("  -> %d train rows out (%.1fx), %d held out, unrotated"
          % (len(new_tr), len(new_tr) / float(len(tr)), len(new_te)))


# ==================================================================== train
def masked_softmax(z, mask):
    z = np.where(mask > 0, z, -1e4)
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z) * mask
    return e / e.sum(axis=1, keepdims=True)



def agree_with_oracle(P, Y, tol=1e-6):
    """Share of positions where the model's pick is one of the oracle's best.

    Several moves often tie for best, so comparing against a single argmax of
    the target would mark an equally optimal choice as wrong."""
    best = Y.max(axis=1, keepdims=True)
    optimal = Y >= best - tol
    picks = P.argmax(axis=1)
    return float(np.mean(optimal[np.arange(len(P)), picks]))


def forward(params, Xb):
    acts = [Xb]
    h = Xb
    for i, (W, b) in enumerate(params):
        z = h @ W + b
        h = np.maximum(z, 0.0) if i < len(params) - 1 else z
        acts.append(h)
    return acts


def train(n, k, hidden=(256, 256), epochs=600, lr=2e-3, batch=512, seed=7,
          suffix=""):
    data_p, model_p, meta_p = paths(n, k, suffix)
    d = np.load(data_p)
    X, Y, M = d["X"].astype(np.float64), d["Y"].astype(np.float64), d["M"].astype(np.float64)
    tr, te = d["train"], d["test"]
    size = n * n
    sizes = (X.shape[1],) + tuple(hidden) + (size,)
    rng = np.random.default_rng(seed)
    params = [[rng.normal(0, np.sqrt(2.0 / a), size=(a, b)), np.zeros(b)]
              for a, b in zip(sizes[:-1], sizes[1:])]
    state = [[np.zeros_like(W), np.zeros_like(b), np.zeros_like(W), np.zeros_like(b)]
             for W, b in params]
    b1, b2, eps = 0.9, 0.999, 1e-8
    step = 0
    print("training %s: %s, %d params, %d train rows"
          % (tag(n, k), "-".join(map(str, sizes)),
             sum(W.size + b.size for W, b in params), len(tr)))
    t0 = time.time()
    for ep in range(1, epochs + 1):
        order = rng.permutation(tr)
        for s in range(0, len(order), batch):
            sel = order[s:s + batch]
            Xb, Yb, Mb = X[sel], Y[sel], M[sel]
            acts = forward(params, Xb)
            P = masked_softmax(acts[-1], Mb)
            g = (P - Yb) / len(sel)
            step += 1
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
                W -= lr * (mW / (1 - b1 ** step)) / (np.sqrt(vW / (1 - b2 ** step)) + eps)
                b -= lr * (mb / (1 - b1 ** step)) / (np.sqrt(vb / (1 - b2 ** step)) + eps)
        if ep % 50 == 0 or ep == 1:
            accs = []
            for name, sel in (("train", tr), ("held-out", te)):
                P = masked_softmax(forward(params, X[sel])[-1], M[sel])
                accs.append("%s %.4f" % (name, agree_with_oracle(P, Y[sel])))
            print("  epoch %4d  %s" % (ep, "  ".join(accs)))
    flat = {}
    for i, (W, b) in enumerate(params):
        flat["W%d" % i] = W
        flat["b%d" % i] = b
    np.savez(model_p, **flat)
    P = masked_softmax(forward(params, X[te])[-1], M[te])
    acc = agree_with_oracle(P, Y[te])
    with open(meta_p, "w") as fh:
        json.dump({"sizes": list(sizes), "encoding": ENC, "heldout_top1": acc,
                   "params": int(sum(W.size + b.size for W, b in params)),
                   "train_rows": int(len(tr)), "test_rows": int(len(te)),
                   "depth": int(d["depth"]), "trained_s": round(time.time() - t0, 1)},
                  fh, indent=2)
    print("done in %.0fs -- held-out top-1 agreement %.4f" % (time.time() - t0, acc))


def load_model(n, k, suffix=""):
    _, model_p, _ = paths(n, k, suffix)
    z = np.load(model_p)
    layers, i = [], 0
    while ("W%d" % i) in z:
        layers.append((z["W%d" % i], z["b%d" % i]))
        i += 1
    return layers


def net_move(g, layers, b, rng=None, temperature=0.0):
    h = np.array(enc(g, b), dtype=np.float64)
    for i, (W, bb) in enumerate(layers):
        h = h @ W + bb
        if i < len(layers) - 1:
            h = np.maximum(h, 0.0)
    mask = np.array([1.0 if b[c] == 0 else 0.0 for c in range(g.size)])
    if temperature <= 0:
        return int(np.argmax(np.where(mask > 0, h, -1e9)))
    z = np.where(mask > 0, h / temperature, -1e4)
    z -= z.max()
    e = np.exp(z) * mask
    return int(rng.choice(g.size, p=e / e.sum()))


# ===================================================================== eval
def play_match(g, mover_a, mover_b, games, seed=5, random_plies=2):
    """mover_* are fn(board) -> cell. Sides alternate. Result is for A.

    Both players are deterministic, so without a randomised opening every
    game would be one of only two scripts. Each game therefore starts from a
    different random opening, which is how engines are normally compared."""
    tally = {"win": 0, "draw": 0, "loss": 0}
    for gi in range(games):
        a_side = 1 if gi % 2 == 0 else 2
        # consecutive games share an opening with the sides swapped, so
        # neither player can win on the luck of the draw
        rng = random.Random((seed, gi // 2))
        b = g.empty
        for _ in range(random_plies):
            done, _ = g.terminal(b)
            if done:
                break
            b = g.play(b, rng.choice(g.legal(b)), g.to_move(b))
        while True:
            done, w = g.terminal(b)
            if done:
                tally["draw" if w == 0 else ("win" if w == a_side else "loss")] += 1
                break
            me = g.to_move(b)
            c = (mover_a if me == a_side else mover_b)(b)
            if c is None or b[c] != 0:
                c = rng.choice(g.legal(b))  # a search with no time left
            b = g.play(b, c, me)
    return tally


def pct(t, games):
    return "%.1f / %.1f / %.1f" % (100.0 * t["win"] / games,
                                   100.0 * t["draw"] / games,
                                   100.0 * t["loss"] / games)


def timed(fn, boards):
    t0 = time.time()
    nodes = 0
    for b in boards:
        r = fn(b)
        if isinstance(r, tuple):
            nodes += r[1]
    return (time.time() - t0) / len(boards) * 1000.0, nodes / len(boards)


def evaluate(n, k, games=300, depth=None):
    g = Game(n, k)
    data_p, _, meta_p = paths(n, k)
    meta = json.load(open(meta_p))
    depth = depth or meta["depth"]
    layers = load_model(n, k)
    d = np.load(data_p)
    nb = 220 if n <= 4 else 90
    boards = [tuple(int(v) for v in row) for row in d["boards"][d["test"]][:nb]]
    rng = np.random.default_rng(4)
    print("\n%s -- classifier %s, held-out top-1 %.3f, oracle = alpha-beta depth %d"
          % (tag(n, k), "-".join(map(str, meta["sizes"])), meta["heldout_top1"], depth))

    # ---- speed and work per move, on identical positions ----------------
    print("\nCOST OF ONE MOVE (mean over %d held-out positions)" % len(boards))
    net_ms, _ = timed(lambda b: net_move(g, layers, b), boards)
    print("  %-34s %9.4f ms   %12s nodes" % ("classifier (forward pass)", net_ms, "0"))
    rows = [("classifier", net_ms, 0.0)]
    cost_depths = (2, 4, 6, 8) if n <= 4 else (2, 4)
    for dd in cost_depths:
        if dd > g.size:
            continue
        t0 = time.time()
        nodes = 0
        for b in boards:
            _, _, st = g.best_move_ab(b, depth=dd)
            nodes += st["nodes"]
        ms = (time.time() - t0) / len(boards) * 1000.0
        print("  %-34s %9.4f ms   %12.0f nodes" % ("alpha-beta depth %d" % dd, ms, nodes / len(boards)))
        rows.append(("alpha-beta d%d" % dd, ms, nodes / len(boards)))
    # Plain minimax explodes factorially, so time it only where it can
    # finish at all: positions with at most 8 empty cells.
    sub = [b for b in boards if b.count(0) <= 8][:25]
    if sub:
        t0 = time.time()
        nodes = 0
        for b in sub:
            _, _, st = g.best_move_minimax(b)
            nodes += st["nodes"]
        mm_ms = (time.time() - t0) / len(sub) * 1000.0
        print("  %-34s %9.4f ms   %12.0f nodes   (%d positions, <=8 empty)"
              % ("plain minimax, no pruning", mm_ms, nodes / len(sub), len(sub)))
        rows.append(("minimax (exact, <=8 empty)", mm_ms, nodes / len(sub)))
        same = [b for b in sub]
        t0 = time.time()
        nodes = 0
        for b in same:
            _, _, st = g.best_move_ab(b, depth=None)
            nodes += st["nodes"]
        ab_ms = (time.time() - t0) / len(same) * 1000.0
        print("  %-34s %9.4f ms   %12.0f nodes   (same positions)"
              % ("alpha-beta exact, same positions", ab_ms, nodes / len(same)))
        rows.append(("alpha-beta (exact, same positions)", ab_ms, nodes / len(same)))
    else:
        print("  plain minimax: no position with <=8 empty cells to time")

    # ---- strength, full search ------------------------------------------
    print("\nGAMES, %d per matchup, sides alternating (win / draw / loss for the classifier)" % games)
    net = lambda b: net_move(g, layers, b)
    results = {}
    play_depths = (1, 2, 4, 6) if n <= 4 else (1, 2, 4)
    for dd in play_depths:
        if dd > g.size:
            continue
        ab = lambda b, _d=dd: g.best_move_ab(b, depth=_d)[0]
        t = play_match(g, net, ab, games)
        results["vs_ab_d%d" % dd] = t
        print("  vs alpha-beta depth %-2d           %s" % (dd, pct(t, games)))
    rnd = lambda b: random.choice(g.legal(b))
    t = play_match(g, net, rnd, games)
    results["vs_random"] = t
    print("  vs random                        %s" % pct(t, games))

    # ---- the fair fight: equal time per move ----------------------------
    tg = max(60, games // 4)
    print("\nSAME TIME BUDGET PER MOVE (%.4f ms, what the classifier costs)"
          "  -- %d games each" % (net_ms, tg))
    budget = max(net_ms, 0.005) / 1000.0
    for mult, label in ((1, "same"), (10, "10x"), (100, "100x")):
        ab_m = lambda b, _m=mult: g.best_move_ab(b, depth=None,
                                                 time_budget=budget * _m)[0]
        t = play_match(g, net, ab_m, tg)
        results["vs_ab_%s_time" % label] = t
        print("  vs alpha-beta, %-5s the time    %s" % (label, pct(t, tg)))

    out = os.path.join(HERE, "bigresults_%s.json" % tag(n, k))
    with open(out, "w") as fh:
        json.dump({"board": tag(n, k), "meta": meta, "cost_rows": rows,
                   "games": games, "results": results,
                   "classifier_ms": net_ms}, fh, indent=2)
    print("\nwrote %s" % out)



# ================================== the equal-time comparison, done properly
def timed_compare(n, k, games=60, mults=(1, 10, 100, 1000)):
    """Re-run the equal-time matches against a search that really uses its clock.

    The first version aimed a single unbounded search at a deadline, which
    returns the first root move when the clock runs out. Here the same budget
    drives iterative deepening, and both opponents are reported side by side
    so the size of my own mistake is visible.
    """
    g = Game(n, k)
    layers = load_model(n, k)
    d = np.load(paths(n, k)[0])
    nb = 220 if n <= 4 else 90
    boards = [tuple(int(v) for v in r) for r in d["boards"][d["test"]][:nb]]
    net = lambda b: net_move(g, layers, b)
    net_ms, _ = timed(lambda b: net_move(g, layers, b), boards)
    budget = max(net_ms, 0.005) / 1000.0
    print("\n%s -- equal time per move, classifier costs %.4f ms" % (tag(n, k), net_ms))
    print("win / draw / loss for the CLASSIFIER, %d games each\n" % games)
    print("  %-8s %-26s %-26s %s" % ("budget", "vs aborted search (old)",
                                     "vs iterative deepening", "depth it reached"))
    rows = {}
    for m in mults:
        old = lambda b, _m=m: g.best_move_ab(b, depth=None, time_budget=budget * _m)[0]
        new_ = lambda b, _m=m: g.best_move_timed(b, budget * _m)[0]
        t_old = play_match(g, net, old, games)
        t_new = play_match(g, net, new_, games)
        depths = []
        for b in boards[:40]:
            depths.append(g.best_move_timed(b, budget * m)[2]["depth"])
        md = sum(depths) / float(len(depths))
        rows["%dx" % m] = {"old": t_old, "new": t_new, "mean_depth": round(md, 2),
                           "budget_ms": round(budget * m * 1000.0, 4)}
        print("  %-8s %-26s %-26s %.2f ply"
              % ("%dx" % m, pct(t_old, games), pct(t_new, games), md))
    out = os.path.join(HERE, "timedresults_%s.json" % tag(n, k))
    with open(out, "w") as fh:
        json.dump({"board": tag(n, k), "classifier_ms": net_ms,
                   "games": games, "rows": rows}, fh, indent=2)
    print("\nwrote %s" % out)


# ======================= can the policy make the SEARCH better at equal time?
def policy_order_fn(g, layers, cache=None):
    """Rank the legal moves by the network, highest first. Nothing is dropped.

    One forward pass costs about what one search node costs, so consulting the
    network at every node very nearly cancels the nodes it saves. Positions
    repeat heavily inside one search (transpositions), so the ranking is cached
    per board -- that is what decides whether the ordering pays for itself.
    """
    stats = {"calls": 0, "hits": 0}

    def order(b, moves):
        if cache is not None:
            hit = cache.get(b)
            if hit is not None:
                stats["hits"] += 1
                return [c for c in hit if c in set(moves)]
        stats["calls"] += 1
        h = np.array(enc(g, b), dtype=np.float64)
        for i, (W, bb) in enumerate(layers):
            h = h @ W + bb
            if i < len(layers) - 1:
                h = np.maximum(h, 0.0)
        ranked = sorted(moves, key=lambda c: -h[c])
        if cache is not None:
            cache[b] = ranked
        return ranked

    order.stats = stats
    return order


def equal_time_race(n, k, games=60, budgets_ms=(1.0, 5.0, 20.0), order_min=2,
                    suffix=""):
    """Plain iterative deepening vs the SAME search with policy move ordering.

    Ordering cannot change what alpha-beta returns at a given depth, so any
    difference here is earned purely by reaching greater depth inside the same
    clock. This is the one way the network can make the search stronger rather
    than weaker: it discards nothing.
    """
    g = Game(n, k)
    layers = load_model(n, k, suffix)
    meta_p = paths(n, k, suffix)[2]
    shape = json.load(open(meta_p))["sizes"] if os.path.exists(meta_p) else "?"
    pcache = {}
    order = policy_order_fn(g, layers, cache=pcache)
    d = np.load(paths(n, k)[0])
    nb = 60 if n <= 4 else 40
    boards = [tuple(int(v) for v in r) for r in d["boards"][d["test"]][:nb]]

    # ---- soundness: ordering must not change the value at a fixed depth ---
    bad = 0
    for b in boards[:30]:
        for dd in (2, 3):
            v1, _ = g.alphabeta(b, dd, -10 ** 9, 10 ** 9, None, {})
            v2, _ = g.alphabeta(b, dd, -10 ** 9, 10 ** 9, None, {}, None, order, 1)
            if v1 != v2:
                bad += 1
    print("\n%s -- policy ORDERING (nothing discarded), order_min_depth=%d"
          % (tag(n, k), order_min))
    print("ordering net: %s" % (shape,))
    print("soundness: %d / 60 fixed-depth values changed by reordering "
          "(must be 0)" % bad)

    rows = {}
    print("\n%-10s %-22s %-10s %-10s %s"
          % ("budget", "ordered vs plain", "plain ply", "ordered ply", "nodes to depth 3"))
    for ms in budgets_ms:
        bud = ms / 1000.0
        plain = lambda b, _s=bud: g.best_move_timed(b, _s)[0]
        guided = lambda b, _s=bud: g.best_move_timed(
            b, _s, order_fn=order, order_min_depth=order_min)[0]
        t = play_match(g, guided, plain, games)
        dp = [g.best_move_timed(b, bud)[2]["depth"] for b in boards]
        dg = [g.best_move_timed(b, bud, order_fn=order,
                                order_min_depth=order_min)[2]["depth"]
              for b in boards]
        mp, mg = sum(dp) / float(len(dp)), sum(dg) / float(len(dg))
        # nodes needed for the same fixed depth, which is the mechanism
        np_, ng_ = 0, 0
        for b in boards:
            st = {"nodes": 0, "cutoffs": 0, "tt_hits": 0, "timeout": False}
            g.alphabeta(b, 3, -10 ** 9, 10 ** 9, st, {})
            np_ += st["nodes"]
            st = {"nodes": 0, "cutoffs": 0, "tt_hits": 0, "timeout": False}
            g.alphabeta(b, 3, -10 ** 9, 10 ** 9, st, {}, None, order, 1)
            ng_ += st["nodes"]
        rows["%gms" % ms] = {"result": t, "games": games,
                             "plain_ply": round(mp, 2), "ordered_ply": round(mg, 2),
                             "nodes_d3_plain": np_ / len(boards),
                             "nodes_d3_ordered": ng_ / len(boards)}
        st = order.stats
        hit_rate = 100.0 * st["hits"] / max(1, st["hits"] + st["calls"])
        rows["%gms" % ms]["cache_hit_pct"] = round(hit_rate, 1)
        print("  %-8s %-22s %-10.2f %-10.2f %.0f -> %.0f   cache %.0f%%"
              % ("%gms" % ms, pct(t, games), mp, mg,
                 np_ / float(len(boards)), ng_ / float(len(boards)), hit_rate))

    out = os.path.join(HERE, "raceresults_%s_om%d%s.json"
                       % (tag(n, k), order_min, suffix))
    with open(out, "w") as fh:
        json.dump({"board": tag(n, k), "soundness_mismatches": bad,
                   "order_min_depth": order_min, "ordering_net": shape,
                   "games": games, "rows": rows}, fh, indent=2)
    print("\nwin / draw / loss for the POLICY-ORDERED search")
    print("wrote %s" % out)


# ============================================ beating the search outright
# Imitation caps the network at its teacher. The way past that ceiling is to
# stop using the network as the player and start using it as the thing that
# tells a search where to look: order the root moves by the policy, search
# only the few it likes, and spend the saved nodes on depth.

def hybrid_move(g, layers, b, depth=2, top_k=4, stats=None):
    """Policy-ordered, policy-pruned alpha-beta.

    The network ranks the legal moves; only its top_k are searched, in that
    order, so pruning starts from a good guess instead of a positional one.
    """
    if stats is None:
        stats = {"nodes": 0, "cutoffs": 0, "tt_hits": 0, "timeout": False}
    me = g.to_move(b)
    h = np.array(enc(g, b), dtype=np.float64)
    for i, (W, bb) in enumerate(layers):
        h = h @ W + bb
        if i < len(layers) - 1:
            h = np.maximum(h, 0.0)
    legal = g.legal(b)
    ranked = sorted(legal, key=lambda c: -h[c])
    cands = ranked[:max(1, top_k)]
    tt = {}
    best, best_c, alpha = -10 ** 9, cands[0], -10 ** 9
    for c in cands:
        v, _ = g.alphabeta(g.play(b, c, me), depth - 1, -10 ** 9, -alpha,
                           stats, tt, None)
        v = -v
        if v > best:
            best, best_c = v, c
            alpha = max(alpha, v)
    return int(best_c), best, stats


def compare_hybrid(n, k, games=120, depth=2, top_k=4, depths=None,
                   cost_boards=None, deep_games=None):
    """Network alone, plain search, and the two combined -- same conditions.

    depths      which plain alpha-beta opponents to face. Fixed at (2,4,6) in
                the first version, which cannot run on 6x6: one depth-4 move
                there costs 698 ms, and depth 6 does not finish at all.
    cost_boards how many held-out positions to time each method on.
    deep_games  games to play against opponents deeper than 2. The deep
                opponents dominate the wall clock, so they get fewer games;
                the count actually used is printed and stored with the result.
    """
    g = Game(n, k)
    layers = load_model(n, k)
    d = np.load(paths(n, k)[0])
    if depths is None:
        depths = (2, 4, 6) if n <= 5 else (2, 4)
    depths = tuple(dd for dd in depths if dd <= g.size)
    if cost_boards is None:
        cost_boards = 120 if n <= 5 else 40
    boards = [tuple(int(v) for v in r) for r in d["boards"][d["test"]][:cost_boards]]

    net = lambda b: net_move(g, layers, b)
    hyb = lambda b: hybrid_move(g, layers, b, depth=depth, top_k=top_k)[0]

    def cost(fn):
        t0 = time.time()
        nodes = 0
        st = {"nodes": 0}
        for b in boards:
            if fn is hyb:
                _, _, s = hybrid_move(g, layers, b, depth=depth, top_k=top_k)
                nodes += s["nodes"]
            else:
                fn(b)
        return (time.time() - t0) / len(boards) * 1000.0, nodes / len(boards)

    print("\n%s -- can the network beat the search it copied?" % tag(n, k))
    print("hybrid = policy orders the moves, searches only its top %d, depth %d"
          % (top_k, depth))

    net_ms, _ = cost(net)
    hyb_ms, hyb_nodes = cost(hyb)
    print("\nCOST PER MOVE (mean over %d held-out positions)" % len(boards))
    print("  %-26s %8.4f ms  %8s nodes" % ("classifier alone", net_ms, "0"))
    print("  %-26s %8.4f ms  %8.0f nodes" % ("policy + search", hyb_ms, hyb_nodes))
    cost_rows = [("classifier alone", net_ms, 0.0),
                 ("policy + search", hyb_ms, hyb_nodes)]
    for dd in depths:
        t0 = time.time()
        nodes = 0
        for b in boards:
            _, _, st = g.best_move_ab(b, depth=dd)
            nodes += st["nodes"]
        ms = (time.time() - t0) / len(boards) * 1000.0
        print("  %-26s %8.4f ms  %8.0f nodes"
              % ("plain alpha-beta d%d" % dd, ms, nodes / len(boards)))
        cost_rows.append(("plain alpha-beta d%d" % dd, ms, nodes / len(boards)))

    print("\nHEAD TO HEAD (win / draw / loss for the first named)")
    results = {}
    for dd in depths:
        gm = games if (dd <= 2 or deep_games is None) else deep_games
        ab = lambda b, _d=dd: g.best_move_ab(b, depth=_d)[0]
        t0 = time.time()
        t = play_match(g, net, ab, gm)
        results["net_vs_ab_d%d" % dd] = dict(t, games=gm)
        print("  classifier alone   vs alpha-beta d%-2d   %s   (%d games)"
              % (dd, pct(t, gm), gm))
        t = play_match(g, hyb, ab, gm)
        results["hyb_vs_ab_d%d" % dd] = dict(t, games=gm)
        print("  policy + search    vs alpha-beta d%-2d   %s   (%d games, %.0fs)"
              % (dd, pct(t, gm), gm, time.time() - t0))
    t = play_match(g, hyb, net, games)
    results["hyb_vs_net"] = dict(t, games=games)
    print("  policy + search    vs classifier alone  %s   (%d games)"
          % (pct(t, games), games))

    out = os.path.join(HERE, "hybridresults_%s_top%d_d%d.json"
                       % (tag(n, k), top_k, depth))
    with open(out, "w") as fh:
        json.dump({"board": tag(n, k), "top_k": top_k, "search_depth": depth,
                   "depths": list(depths), "cost_boards": len(boards),
                   "cost_rows": cost_rows, "results": results}, fh, indent=2)
    print("\nwrote %s" % out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["data", "train", "eval", "hybrid", "timed", "race", "repair", "augment", "oppdata", "reencode"])
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--depth", type=int, default=6)
    ap.add_argument("--samples", type=int, default=24000)
    ap.add_argument("--games", type=int, default=300)
    ap.add_argument("--epochs", type=int, default=600)
    ap.add_argument("--top-k", type=int, default=4, dest="top_k")
    ap.add_argument("--search-depth", type=int, default=2, dest="search_depth")
    ap.add_argument("--depths", default="", help="e.g. 2,4 -- opponents to face")
    ap.add_argument("--cost-boards", type=int, default=0, dest="cost_boards")
    ap.add_argument("--deep-games", type=int, default=0, dest="deep_games")
    ap.add_argument("--order-min", type=int, default=2, dest="order_min")
    ap.add_argument("--hidden", default="", help="e.g. 32 or 64,64")
    ap.add_argument("--suffix", default="")
    ap.add_argument("--opp-depth", type=int, default=2, dest="opp_depth")
    ap.add_argument("--enc", default="plain", choices=["plain", "feat"])
    a = ap.parse_args()
    ENC = a.enc
    if a.stage == "data":
        build_data(a.n, a.k, a.depth, a.samples)
    elif a.stage == "train":
        train(a.n, a.k, epochs=a.epochs, suffix=a.suffix,
              hidden=tuple(int(x) for x in a.hidden.split(",")) if a.hidden
              else (256, 256))
    elif a.stage == "reencode":
        reencode(a.n, a.k)
    elif a.stage == "oppdata":
        collect_vs(a.n, a.k, opp_depth=a.opp_depth, label_depth=a.depth,
                   games=a.games)
    elif a.stage == "augment":
        augment(a.n, a.k)
    elif a.stage == "repair":
        repair_targets(a.n, a.k)
    elif a.stage == "race":
        equal_time_race(a.n, a.k, games=a.games, order_min=a.order_min,
                        suffix=a.suffix)
    elif a.stage == "timed":
        timed_compare(a.n, a.k, games=a.games)
    elif a.stage == "hybrid":
        compare_hybrid(a.n, a.k, games=a.games,
                       depth=a.search_depth, top_k=a.top_k,
                       depths=tuple(int(x) for x in a.depths.split(",")) if a.depths else None,
                       cost_boards=a.cost_boards or None,
                       deep_games=a.deep_games or None)
    else:
        evaluate(a.n, a.k, games=a.games)
