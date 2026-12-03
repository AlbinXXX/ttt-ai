"""Self-play learning for m,n,k games -- no teacher, so no ceiling.

Everything else in this project imitates alpha-beta, which means the best it
can ever do is draw alpha-beta. This file removes the teacher entirely, the
way chess and go engines did:

    1. one network, two heads -- a policy over moves and a value for the
       position, both from the mover's point of view;
    2. MCTS uses the policy to decide where to look and the value to judge
       what it finds, and comes out PLAYING BETTER than the raw policy did;
    3. that improved play is the training target, and the game's own result
       is the value target;
    4. repeat. Each round the network gets better, so the search gets better,
       so the targets get better.

Nothing outside the game's rules is consulted. Alpha-beta is used only as a
yardstick at evaluation time, never as a label.

    python3 zero.py train --n 6 --k 4 --iters 4 --games 150 --sims 80
    python3 zero.py eval  --n 6 --k 4 --games 60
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


def tag(n, k):
    return "%dx%d_k%d" % (n, n, k)


def paths(n, k):
    t = tag(n, k)
    return (os.path.join(HERE, "zero_%s.npz" % t),
            os.path.join(HERE, "zerometa_%s.json" % t))


# ===================================================================== net
class Net(object):
    """Trunk -> (policy logits, value). Plain numpy, manual gradients."""

    def __init__(self, g, hidden=(256, 256), seed=0):
        self.g = g
        rng = np.random.default_rng(seed)
        nin, nout = g.feat_size(), g.size
        sizes = (nin,) + tuple(hidden)
        self.W, self.b = [], []
        for a, c in zip(sizes[:-1], sizes[1:]):
            self.W.append(rng.normal(0, np.sqrt(2.0 / a), size=(a, c)))
            self.b.append(np.zeros(c))
        h = sizes[-1]
        self.Wp = rng.normal(0, np.sqrt(1.0 / h), size=(h, nout))
        self.bp = np.zeros(nout)
        self.Wv = rng.normal(0, np.sqrt(1.0 / h), size=(h, 1))
        self.bv = np.zeros(1)
        self._adam = None

    def params(self):
        return self.W + [self.Wp, self.Wv] + self.b + [self.bp, self.bv]

    def forward(self, X):
        acts = [X]
        h = X
        for W, b in zip(self.W, self.b):
            h = np.maximum(h @ W + b, 0.0)
            acts.append(h)
        logits = h @ self.Wp + self.bp
        value = np.tanh(h @ self.Wv + self.bv)
        return acts, logits, value

    def infer(self, board):
        """(policy over legal moves, value) for one position."""
        x = np.array(self.g.encode_feat(board), dtype=np.float64)[None, :]
        _, logits, value = self.forward(x)
        mask = np.array([1.0 if board[c] == 0 else 0.0 for c in range(self.g.size)])
        z = np.where(mask > 0, logits[0], -1e9)
        z = z - z.max()
        e = np.exp(z) * mask
        return e / max(e.sum(), 1e-12), float(value[0, 0])

    # ------------------------------------------------------------- saving
    def save(self, n, k, meta):
        flat = {}
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            flat["W%d" % i] = W
            flat["b%d" % i] = b
        flat.update(Wp=self.Wp, bp=self.bp, Wv=self.Wv, bv=self.bv)
        np.savez(paths(n, k)[0], **flat)
        with open(paths(n, k)[1], "w") as fh:
            json.dump(meta, fh, indent=2)

    @staticmethod
    def from_supervised(g, n, k):
        """Warm-start from the imitation model trained with the same encoding.

        Starting from random weights wasted the whole budget: MCTS with a few
        visits per move cannot improve on noise, so there was no signal to
        learn from. The supervised net already plays the tactics, so the
        search has something worth improving, and self-play can then push it
        PAST the teacher it came from -- which imitation alone can never do.

        The trunk is the same shape, so its layers transfer directly and only
        the value head starts fresh.
        """
        import bigboard as B
        net = Net(g)
        src = B.load_model(n, k)
        meta = json.load(open(B.paths(n, k)[2]))
        if meta.get("encoding") != "feat":
            raise SystemExit("supervised model must use the 'feat' encoding")
        (W0, b0), (W1, b1), (W2, b2) = src[0], src[1], src[2]
        net.W, net.b = [W0.copy(), W1.copy()], [b0.copy(), b1.copy()]
        net.Wp, net.bp = W2.copy(), b2.copy()
        print("warm-started from the supervised net: %s, held-out %.3f"
              % (meta["sizes"], meta["heldout_top1"]))
        return net

    @staticmethod
    def load(g, n, k):
        net = Net(g)
        z = np.load(paths(n, k)[0])
        net.W, net.b = [], []
        i = 0
        while ("W%d" % i) in z:
            net.W.append(z["W%d" % i])
            net.b.append(z["b%d" % i])
            i += 1
        net.Wp, net.bp, net.Wv, net.bv = z["Wp"], z["bp"], z["Wv"], z["bv"]
        return net


# ==================================================================== mcts
class MCTS(object):
    """PUCT search guided by the network. No rollouts: the value head judges.

    Every node keeps visit counts and action values. A move is chosen by
    Q + c_puct * P * sqrt(sum N) / (1 + N), so the policy decides where to
    look first and the value decides what is worth keeping.
    """

    def __init__(self, g, net, c_puct=1.4):
        self.g, self.net, self.c = g, net, c_puct
        self.P, self.N, self.W, self.legal = {}, {}, {}, {}

    def _expand(self, b):
        p, v = self.net.infer(b)
        legal = self.g.legal(b)
        self.legal[b] = legal
        pr = np.array([p[c] for c in legal])
        s = pr.sum()
        self.P[b] = pr / s if s > 0 else np.ones(len(legal)) / len(legal)
        self.N[b] = np.zeros(len(legal))
        self.W[b] = np.zeros(len(legal))
        return v

    def run(self, root, sims, noise=0.0, rng=None):
        if root not in self.P:
            self._expand(root)
        if noise > 0 and len(self.legal[root]) > 1:
            d = (rng or np.random).dirichlet([0.35] * len(self.legal[root]))
            self.P[root] = (1 - noise) * self.P[root] + noise * d
        for _ in range(sims):
            self._simulate(root)
        return self.N[root].copy(), self.legal[root]

    def _simulate(self, b):
        done, w = self.g.terminal(b)
        if done:
            # from the point of view of the player about to move here
            return 0.0 if w == 0 else -1.0
        if b not in self.P:
            return self._expand(b)
        N, W, P = self.N[b], self.W[b], self.P[b]
        tot = max(1.0, N.sum())
        Q = np.where(N > 0, W / np.maximum(N, 1), 0.0)
        u = Q + self.c * P * np.sqrt(tot) / (1.0 + N)
        i = int(np.argmax(u))
        c = self.legal[b][i]
        child = self.g.play(b, c, self.g.to_move(b))
        v = -self._simulate(child)          # child's value, from our side
        N[i] += 1
        W[i] += v
        return v


def mcts_move(g, net, b, sims, temperature=0.0, rng=None, tree=None):
    t = tree or MCTS(g, net)
    counts, legal = t.run(b, sims)
    if temperature <= 0:
        return legal[int(np.argmax(counts))]
    p = counts ** (1.0 / temperature)
    p = p / p.sum()
    return legal[int((rng or np.random).choice(len(legal), p=p))]


# =============================================================== self-play
def self_play(g, net, games, sims, temp_moves=8, seed=0):
    """Play the network against itself; keep the SEARCH's move distribution.

    The search is stronger than the bare policy, so its visit counts are a
    better move than the policy produced on its own. That gap is the entire
    learning signal -- it needs no outside opinion about the position.
    """
    rng = np.random.default_rng(seed)
    pyrng = random.Random(seed)
    boards, pis, movers, results = [], [], [], []
    for gi in range(games):
        tree = MCTS(g, net)
        b = g.empty
        hist = []
        ply = 0
        while True:
            done, w = g.terminal(b)
            if done:
                break
            counts, legal = tree.run(b, sims, noise=0.25, rng=rng)
            pi = np.zeros(g.size)
            if counts.sum() > 0:
                for i, c in enumerate(legal):
                    pi[c] = counts[i]
                pi /= pi.sum()
            hist.append((b, pi, g.to_move(b)))
            if ply < temp_moves:
                p = counts / counts.sum() if counts.sum() > 0 else None
                c = legal[int(rng.choice(len(legal), p=p))] if p is not None \
                    else pyrng.choice(legal)
            else:
                c = legal[int(np.argmax(counts))]
            b = g.play(b, c, g.to_move(b))
            ply += 1
        _, winner = g.terminal(b)
        for (bb, pi, mover) in hist:
            boards.append(bb)
            pis.append(pi)
            movers.append(mover)
            results.append(0.0 if winner == 0 else (1.0 if winner == mover else -1.0))
    return boards, np.array(pis), np.array(results)


# ================================================================ training
def symmetries(n):
    ident = [(r, c) for r in range(n) for c in range(n)]
    perms, seen = [], set()
    for flip in (False, True):
        pts = [(r, n - 1 - c) if flip else (r, c) for (r, c) in ident]
        for _ in range(4):
            pts = [(c, n - 1 - r) for (r, c) in pts]
            key = tuple(r * n + c for (r, c) in pts)
            if key not in seen:
                seen.add(key)
                perms.append(list(key))
    return perms


def build_batch(g, boards, pis, zs):
    """Every position in all 8 orientations -- the same free data trick."""
    perms = symmetries(g.n)
    X, PI, Z = [], [], []
    for b, pi, z in zip(boards, pis, zs):
        for P in perms:
            nb = [0] * g.size
            npi = [0.0] * g.size
            for src, dst in enumerate(P):
                nb[dst] = b[src]
                npi[dst] = pi[src]
            X.append(g.encode_feat(tuple(nb)))
            PI.append(npi)
            Z.append(z)
    return (np.array(X, dtype=np.float64), np.array(PI, dtype=np.float64),
            np.array(Z, dtype=np.float64))


def train_on(net, X, PI, Z, epochs=4, batch=256, lr=1e-3, seed=0):
    rng = np.random.default_rng(seed)
    ps = net.params()
    if net._adam is None:
        net._adam = ([np.zeros_like(p) for p in ps],
                     [np.zeros_like(p) for p in ps], [0])
    m, v, step = net._adam
    b1, b2, eps = 0.9, 0.999, 1e-8
    nL = len(net.W)
    last = (0.0, 0.0)
    for _ in range(epochs):
        order = rng.permutation(len(X))
        for s in range(0, len(order), batch):
            sel = order[s:s + batch]
            Xb, Pb, Zb = X[sel], PI[sel], Z[sel]
            acts, logits, value = net.forward(Xb)
            mask = (Xb[:, :net.g.size] > 0).astype(np.float64)   # empty plane
            zl = np.where(mask > 0, logits, -1e9)
            zl = zl - zl.max(axis=1, keepdims=True)
            e = np.exp(zl) * mask
            Pr = e / np.maximum(e.sum(axis=1, keepdims=True), 1e-12)
            nB = len(sel)
            dlogits = (Pr - Pb) / nB
            vflat = value[:, 0]
            dv = (2.0 * (vflat - Zb) * (1.0 - vflat ** 2) / nB)[:, None]
            last = (float(-np.sum(Pb * np.log(np.maximum(Pr, 1e-12))) / nB),
                    float(np.mean((vflat - Zb) ** 2)))

            h = acts[-1]
            gWp, gbp = h.T @ dlogits, dlogits.sum(axis=0)
            gWv, gbv = h.T @ dv, dv.sum(axis=0)
            dh = dlogits @ net.Wp.T + dv @ net.Wv.T
            gW, gb = [None] * nL, [None] * nL
            for i in range(nL - 1, -1, -1):
                dz = dh * (acts[i + 1] > 0)
                gW[i] = acts[i].T @ dz
                gb[i] = dz.sum(axis=0)
                dh = dz @ net.W[i].T
            grads = gW + [gWp, gWv] + gb + [gbp, gbv]
            step[0] += 1
            t = step[0]
            for j, (p, gr) in enumerate(zip(net.params(), grads)):
                m[j] = b1 * m[j] + (1 - b1) * gr
                v[j] = b2 * v[j] + (1 - b2) * gr * gr
                p -= lr * (m[j] / (1 - b1 ** t)) / (np.sqrt(v[j] / (1 - b2 ** t)) + eps)
    return last


# ============================================================== evaluation
def play_match(g, mover_a, mover_b, games, seed=5, random_plies=2):
    tally = {"win": 0, "draw": 0, "loss": 0}
    for gi in range(games):
        a_side = 1 if gi % 2 == 0 else 2
        # a pair of games shares an opening, sides swapped (int seed: 3.14+)
        rng = random.Random(seed * 100003 + gi // 2)
        b = g.empty
        for _ in range(random_plies):
            if g.terminal(b)[0]:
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
                c = rng.choice(g.legal(b))
            b = g.play(b, c, me)
    return tally


def pct(t, n):
    return "%.1f / %.1f / %.1f" % (100.0 * t["win"] / n, 100.0 * t["draw"] / n,
                                   100.0 * t["loss"] / n)


def evaluate(g, net, games=60, sims=80, depths=(1, 2, 4), label=""):
    raw = lambda b: int(np.argmax(net.infer(b)[0]))
    srch = lambda b: mcts_move(g, net, b, sims)
    out = {}
    print("\n%s%s -- win / draw / loss for US, %d games each"
          % (label, tag(g.n, g.k), games))
    print("  %-22s %-24s %s" % ("opponent", "policy alone (no search)",
                                "policy + MCTS (%d sims)" % sims))
    for d in depths:
        if d > g.size:
            continue
        ab = lambda b, _d=d: g.best_move_ab(b, depth=_d)[0]
        a = play_match(g, raw, ab, games)
        bq = play_match(g, srch, ab, games)
        out["ab_d%d" % d] = {"raw": a, "mcts": bq}
        print("  %-22s %-24s %s" % ("alpha-beta d%d" % d, pct(a, games), pct(bq, games)))
    rnd = lambda b: random.choice(g.legal(b))
    a = play_match(g, raw, rnd, games)
    bq = play_match(g, srch, rnd, games)
    out["random"] = {"raw": a, "mcts": bq}
    print("  %-22s %-24s %s" % ("random", pct(a, games), pct(bq, games)))
    return out


# =================================================================== main
def run_training(n, k, iters, games, sims, epochs, eval_games, warm=False):
    g = Game(n, k)
    p0 = paths(n, k)[0]
    if warm and not os.path.exists(p0):
        net = Net.from_supervised(g, n, k)
    elif os.path.exists(p0):
        net = Net.load(g, n, k)
    else:
        net = Net(g)
    print("  %.1f simulations per legal move at the opening"
          % (sims / float(len(g.legal(g.empty)))))
    print("self-play on %s: %d iterations x %d games x %d sims"
          % (tag(n, k), iters, games, sims))
    buf_b, buf_p, buf_z = [], [], []
    for it in range(1, iters + 1):
        t0 = time.time()
        bs, pis, zs = self_play(g, net, games, sims, seed=1000 + it)
        buf_b += bs
        buf_p = np.concatenate([buf_p, pis]) if len(buf_p) else pis
        buf_z = np.concatenate([buf_z, zs]) if len(buf_z) else zs
        # keep a sliding window of recent, stronger play
        cap = 20000
        if len(buf_b) > cap:
            buf_b, buf_p, buf_z = buf_b[-cap:], buf_p[-cap:], buf_z[-cap:]
        X, PI, Z = build_batch(g, buf_b, buf_p, buf_z)
        pl, vl = train_on(net, X, PI, Z, epochs=epochs, seed=it)
        print("  iter %d: %d positions (%d with symmetries), policy loss %.3f, "
              "value loss %.3f, %.0fs"
              % (it, len(buf_b), len(X), pl, vl, time.time() - t0))
        net.save(n, k, {"iters": it, "games": games, "sims": sims,
                        "positions": len(buf_b), "policy_loss": pl,
                        "value_loss": vl, "encoding": "feat"})
    evaluate(g, net, games=eval_games, sims=sims)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["train", "eval"])
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--iters", type=int, default=4)
    ap.add_argument("--games", type=int, default=150)
    ap.add_argument("--sims", type=int, default=80)
    ap.add_argument("--epochs", type=int, default=4)
    ap.add_argument("--eval-games", type=int, default=60, dest="eval_games")
    ap.add_argument("--warm", action="store_true",
                    help="start from the supervised feat model")
    a = ap.parse_args()
    if a.stage == "train":
        run_training(a.n, a.k, a.iters, a.games, a.sims, a.epochs,
                     a.eval_games, warm=a.warm)
    else:
        gg = Game(a.n, a.k)
        evaluate(gg, Net.load(gg, a.n, a.k), games=a.eval_games, sims=a.sims)
