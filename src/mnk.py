"""Generic m,n,k game: an n x n board where k in a row wins.

(3,3,3) is ordinary tic-tac-toe; (4,4,4) and (5,5,4) are the larger boards
used to find out which method actually wins when the tree stops being tiny.

Provides two exact baselines -- plain minimax and alpha-beta -- plus a
depth-limited alpha-beta with a heuristic evaluation for boards too large to
solve outright. Every search counts the nodes it visits so the comparison is
about work done, not just wall clock.
"""
import time

EMPTY, X, O = 0, 1, 2


class SearchAborted(Exception):
    """Raised when a search exceeds the node budget it was given."""


class Game(object):
    def __init__(self, n=3, k=3):
        self.n = n
        self.k = k
        self.size = n * n
        self.lines = self._lines()
        self.lines_through = [[] for _ in range(self.size)]
        for li, line in enumerate(self.lines):
            for c in line:
                self.lines_through[c].append(li)
        # search order: centre outwards, which prunes far better
        mid = (n - 1) / 2.0
        self.order = sorted(range(self.size),
                            key=lambda c: abs(c // n - mid) + abs(c % n - mid))
        self.empty = tuple([EMPTY] * self.size)

    def _lines(self):
        n, k, out = self.n, self.k, []
        for r in range(n):
            for c in range(n):
                if c + k <= n:
                    out.append(tuple(r * n + c + i for i in range(k)))
                if r + k <= n:
                    out.append(tuple((r + i) * n + c for i in range(k)))
                if r + k <= n and c + k <= n:
                    out.append(tuple((r + i) * n + c + i for i in range(k)))
                if r + k <= n and c - k + 1 >= 0:
                    out.append(tuple((r + i) * n + c - i for i in range(k)))
        return out

    # ------------------------------------------------------------- rules
    def legal(self, b):
        return [c for c in self.order if b[c] == EMPTY]

    def filled(self, b):
        return self.size - b.count(EMPTY)

    def to_move(self, b):
        return X if self.filled(b) % 2 == 0 else O

    def play(self, b, c, p):
        nb = list(b)
        nb[c] = p
        return tuple(nb)

    def wins_at(self, b, c):
        """Did the stone just placed on c complete a line?"""
        p = b[c]
        if not p:
            return False
        for li in self.lines_through[c]:
            for cell in self.lines[li]:
                if b[cell] != p:
                    break
            else:
                return True
        return False

    def winner(self, b):
        for line in self.lines:
            v = b[line[0]]
            if v and all(b[c] == v for c in line):
                return v
        return 0

    def terminal(self, b):
        w = self.winner(b)
        if w:
            return True, w
        if EMPTY not in b:
            return True, 0
        return False, 0

    # ------------------------------------------------------ cheap tactics
    def threat_cells(self, b, p):
        """Empty cells where p would complete a line immediately."""
        out = []
        for c in self.legal(b):
            if self.wins_at(self.play(b, c, p), c):
                out.append(c)
        return out

    def fork_cells(self, b, p):
        """Moves for p that create TWO immediate threats at once.

        Only meaningful when neither side can win on this move; the caller
        checks that. Under that condition a fork is a forced win and not a
        heuristic: the opponent can answer only one of the two threats, and
        placing a stone can never create a threat for them.

        Computed incrementally. Playing on c can only change the lines that
        run through c, so the new threats are read off those lines instead of
        rescanning the board for every candidate move.
        """
        q = O if p == X else X
        out = []
        for c in self.legal(b):
            made = set()
            for li in self.lines_through[c]:
                line = self.lines[li]
                mine = theirs = 0
                empty = []
                for cell in line:
                    v = b[cell]
                    if v == p:
                        mine += 1
                    elif v == q:
                        theirs += 1
                    elif cell != c:
                        empty.append(cell)
                # c itself becomes ours, so the line needs k-1 of ours
                # already, none of theirs, and exactly one other gap
                if theirs == 0 and mine == self.k - 2 and len(empty) == 1:
                    made.add(empty[0])
            if len(made) >= 2:
                out.append(c)
        return out

    # -------------------------------------------------------- evaluation
    def evaluate(self, b, me):
        """Heuristic for depth-limited search: who owns more open windows.

        A length-k window counts only if the opponent is absent from it; its
        value grows steeply with how many of our stones are already in it."""
        them = O if me == X else X
        score = 0
        for line in self.lines:
            mine = theirs = 0
            for c in line:
                v = b[c]
                if v == me:
                    mine += 1
                elif v == them:
                    theirs += 1
            if mine and theirs:
                continue
            if mine:
                score += 10 ** (mine - 1)
            elif theirs:
                score -= 10 ** (theirs - 1)
        return score

    # ----------------------------------------------------------- searches
    def minimax(self, b, stats=None, _depth=None, max_nodes=None):
        """Exact, no pruning. The expensive baseline.

        max_nodes exists because an unpruned search of an open board larger
        than 3x3 does not finish in any practical time; without a ceiling it
        simply hangs whatever called it."""
        if stats is None:
            stats = {"nodes": 0, "capped": False}
        stats["nodes"] += 1
        if max_nodes and stats["nodes"] > max_nodes:
            stats["capped"] = True
            raise SearchAborted()
        w = self.winner(b)
        if w:
            return -(self.size + 1 - self.filled(b)), stats
        if EMPTY not in b:
            return 0, stats
        me = self.to_move(b)
        best = -10 ** 9
        for c in self.legal(b):
            v, _ = self.minimax(self.play(b, c, me), stats, max_nodes=max_nodes)
            best = max(best, -v)
        return best, stats

    def alphabeta(self, b, depth=None, alpha=-10 ** 9, beta=10 ** 9,
                  stats=None, tt=None, deadline=None,
                  order_fn=None, order_min_depth=2):
        """Exact when depth is None, otherwise depth-limited with the
        heuristic. Returns (score, stats).

        order_fn(board, moves) -> reordered moves. Ordering CANNOT change the
        value alpha-beta returns -- it only changes how early the cutoffs
        happen -- so this is a pure speedup, unlike pruning to a top-k. It is
        applied only near the root (depth >= order_min_depth), because down in
        the tree the nodes are cheap and the hint is not worth its own cost."""
        if stats is None:
            stats = {"nodes": 0, "cutoffs": 0, "tt_hits": 0, "timeout": False}
        if tt is None:
            tt = {}
        stats["nodes"] += 1

        w = self.winner(b)
        if w:
            return -(self.size + 1 - self.filled(b)), stats
        if EMPTY not in b:
            return 0, stats
        if depth is not None and depth <= 0:
            return self.evaluate(b, self.to_move(b)), stats
        # Checked at every node: sampling it (every Nth node) lets the
        # unchecked nodes keep recursing, which ignores the budget entirely.
        if deadline is not None and time.time() > deadline:
            stats["timeout"] = True
            return self.evaluate(b, self.to_move(b)), stats

        key = (b, depth)
        hit = tt.get(key)
        if hit is not None:
            flag, val = hit
            if flag == "exact":
                stats["tt_hits"] += 1
                return val, stats
            if flag == "lower" and val >= beta:
                stats["tt_hits"] += 1
                return val, stats
            if flag == "upper" and val <= alpha:
                stats["tt_hits"] += 1
                return val, stats

        me = self.to_move(b)
        a0 = alpha
        best = -10 ** 9
        moves = self.legal(b)
        if (order_fn is not None and depth is not None
                and depth >= order_min_depth):
            moves = order_fn(b, moves)
        for c in moves:
            child = self.play(b, c, me)
            v, _ = self.alphabeta(child, None if depth is None else depth - 1,
                                  -beta, -alpha, stats, tt, deadline,
                                  order_fn, order_min_depth)
            v = -v
            if v > best:
                best = v
            if best > alpha:
                alpha = best
            if alpha >= beta:
                stats["cutoffs"] += 1
                break
        flag = "exact"
        if best <= a0:
            flag = "upper"
        elif best >= beta:
            flag = "lower"
        tt[key] = (flag, best)
        return best, stats

    # --------------------------------------------------- move selection
    def best_move_ab(self, b, depth=None, time_budget=None, tt=None):
        """The move alpha-beta would play, with its node count."""
        stats = {"nodes": 0, "cutoffs": 0, "tt_hits": 0, "timeout": False}
        if tt is None:
            tt = {}
        deadline = time.time() + time_budget if time_budget else None
        me = self.to_move(b)
        best, best_c, alpha = -10 ** 9, None, -10 ** 9
        for c in self.legal(b):
            v, _ = self.alphabeta(self.play(b, c, me),
                                  None if depth is None else depth - 1,
                                  -10 ** 9, -alpha, stats, tt, deadline)
            v = -v
            if v > best:
                best, best_c = v, c
                alpha = max(alpha, v)
            if deadline and time.time() > deadline:
                stats["timeout"] = True
                break
        return best_c, best, stats

    def best_move_timed(self, b, time_budget, max_depth=None,
                        order_fn=None, order_min_depth=2):
        """Iterative deepening under a wall-clock budget.

        best_move_ab(depth=None, time_budget=X) is NOT this: it starts one
        unbounded search and aborts it, so when the clock runs out it has
        examined only the first root move and effectively returns the first
        move in centre-out order. That makes it a near-constant player whose
        strength does not improve with more time, which is exactly what the
        earlier equal-time results showed.

        A real engine under a clock searches depth 1, then 2, then 3, and
        plays the best move from the last depth that *finished*. The previous
        depth's best move is searched first, which is also what makes the
        pruning pay.
        """
        deadline = time.time() + time_budget
        legal = self.legal(b)
        if not legal:
            return None, 0, {"nodes": 0, "depth": 0}
        stats = {"nodes": 0, "cutoffs": 0, "tt_hits": 0,
                 "timeout": False, "depth": 0}
        tt = {}
        me = self.to_move(b)
        best_c, best_v = legal[0], 0
        cap = max_depth or self.size
        for d in range(1, cap + 1):
            if time.time() > deadline:
                break
            # search the previous best first: better ordering, better pruning
            ranked = order_fn(b, legal) if order_fn is not None else legal
            order = [best_c] + [c for c in ranked if c != best_c]
            was_timeout = stats["timeout"]
            local_best, local_c, alpha = -10 ** 9, None, -10 ** 9
            aborted = False
            for c in order:
                if time.time() > deadline:
                    aborted = True
                    break
                v, _ = self.alphabeta(self.play(b, c, me), d - 1,
                                      -10 ** 9, -alpha, stats, tt, deadline,
                                      order_fn, order_min_depth)
                v = -v
                if v > local_best:
                    local_best, local_c = v, c
                    alpha = max(alpha, v)
            # a depth that ran out of clock is not trustworthy -- discard it
            if aborted or (stats["timeout"] and not was_timeout):
                break
            if local_c is not None:
                best_c, best_v, stats["depth"] = local_c, local_best, d
        return best_c, best_v, stats

    def best_move_minimax(self, b, max_nodes=None):
        """Returns (move, score, stats). If the node budget runs out, the best
        move found so far is returned and stats["capped"] is True -- which is
        itself the point: this is what pruning buys you."""
        stats = {"nodes": 0, "capped": False}
        me = self.to_move(b)
        best, best_c = -10 ** 9, None
        for c in self.legal(b):
            try:
                v, _ = self.minimax(self.play(b, c, me), stats,
                                    max_nodes=max_nodes)
            except SearchAborted:
                if best_c is None:
                    best_c = c
                break
            if -v > best:
                best, best_c = -v, c
        return best_c, best, stats

    def optimal_moves(self, b, depth=None):
        """Every move that ties the best exact score."""
        me = self.to_move(b)
        tt = {}
        scored = {}
        for c in self.legal(b):
            v, _ = self.alphabeta(self.play(b, c, me),
                                  None if depth is None else depth - 1,
                                  -10 ** 9, 10 ** 9, None, tt)
            scored[c] = -v
        top = max(scored.values())
        return sorted(c for c, v in scored.items() if v == top), scored

    # ------------------------------------------------------------ encoding
    def encode(self, b):
        me = self.to_move(b)
        f = [0.0] * (3 * self.size)
        for i, v in enumerate(b):
            if v == EMPTY:
                f[i] = 1.0
            elif v == me:
                f[self.size + i] = 1.0
            else:
                f[2 * self.size + i] = 1.0
        return f

    def encode_feat(self, b):
        """Board occupancy PLUS the line structure around every cell.

        The plain encoding is three one-hot planes, so a fully connected net
        has to rediscover what a line even IS, separately for each of the
        board's lines, from a few thousand samples of a 10^17 state space.
        Nothing it learns in one corner transfers anywhere else.

        Here every cell also carries, for each side, how many lines through it
        already hold j of that side's stones and none of the other's, for
        j = 1..k-1. "Two of mine and a clear run" means the same thing
        wherever it appears, so a pattern learned in one place now applies
        across the board. It is the structure of the game, not the answer:
        nothing here says win, block or fork.
        """
        me = self.to_move(b)
        them = O if me == X else X
        size, k = self.size, self.k
        f = [0.0] * (3 * size)
        for i, v in enumerate(b):
            if v == EMPTY:
                f[i] = 1.0
            elif v == me:
                f[size + i] = 1.0
            else:
                f[2 * size + i] = 1.0
        mine_p = [0.0] * ((k - 1) * size)
        their_p = [0.0] * ((k - 1) * size)
        for c in range(size):
            for li in self.lines_through[c]:
                mine = theirs = 0
                for cell in self.lines[li]:
                    v = b[cell]
                    if v == me:
                        mine += 1
                    elif v == them:
                        theirs += 1
                if theirs == 0 and 1 <= mine <= k - 1:
                    mine_p[(mine - 1) * size + c] += 0.25
                elif mine == 0 and 1 <= theirs <= k - 1:
                    their_p[(theirs - 1) * size + c] += 0.25
        return f + mine_p + their_p

    def feat_size(self):
        return 3 * self.size + 2 * (self.k - 1) * self.size

    def render(self, b, marks=(".", "X", "O")):
        return "\n".join(" ".join(marks[b[r * self.n + c]] for c in range(self.n))
                         for r in range(self.n))
