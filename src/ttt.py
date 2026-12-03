"""Tic-tac-toe core: game rules, minimax oracle, and dataset generation.

Board is a tuple of 9 ints: 0 = empty, 1 = X, 2 = O. Cell order:
    0 1 2
    3 4 5
    6 7 8
"""

LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # cols
    (0, 4, 8), (2, 4, 6),              # diagonals
)

EMPTY = (0,) * 9


def winner(board):
    """Return 1 or 2 if that player has a line, else 0."""
    for a, b, c in LINES:
        v = board[a]
        if v and v == board[b] and v == board[c]:
            return v
    return 0


def legal_moves(board):
    return [i for i in range(9) if board[i] == 0]


def filled(board):
    return 9 - board.count(0)


def player_to_move(board):
    """X (1) moves on even plies, O (2) on odd plies."""
    return 1 if filled(board) % 2 == 0 else 2


def play(board, cell, player):
    nb = list(board)
    nb[cell] = player
    return tuple(nb)


def terminal(board):
    """Return (is_terminal, winner) where winner 0 means draw/ongoing."""
    w = winner(board)
    if w:
        return True, w
    if board.count(0) == 0:
        return True, 0
    return False, 0


# ---------------------------------------------------------------- minimax

_memo = {}


def negamax(board):
    """Score of `board` for the player about to move.

    +(10 - plies) for a win, -(10 - plies) for a loss, 0 for a draw, so
    faster wins and slower losses score better.
    """
    cached = _memo.get(board)
    if cached is not None:
        return cached
    w = winner(board)
    if w:
        # the player to move is the one who did NOT just win
        score = -(10 - filled(board))
    elif board.count(0) == 0:
        score = 0
    else:
        me = player_to_move(board)
        score = max(-negamax(play(board, c, me)) for c in legal_moves(board))
    _memo[board] = score
    return score


def move_scores(board):
    """{cell: score for the player to move, after playing cell}."""
    me = player_to_move(board)
    return dict((c, -negamax(play(board, c, me))) for c in legal_moves(board))


def best_moves(board):
    scores = move_scores(board)
    top = max(scores.values())
    return sorted(c for c, s in scores.items() if s == top)


# ---------------------------------------------------------------- encoding

def encode(board):
    """27 floats, from the perspective of the player to move:
    [empty x9, mine x9, theirs x9]."""
    me = player_to_move(board)
    f = [0.0] * 27
    for i, v in enumerate(board):
        if v == 0:
            f[i] = 1.0
        elif v == me:
            f[9 + i] = 1.0
        else:
            f[18 + i] = 1.0
    return f


def canonical_key(board):
    """Perspective-invariant key: positions that are the same game problem
    for the mover collapse together (X-to-move and the colour-swapped
    O-to-move position are one training example)."""
    me = player_to_move(board)
    return tuple(0 if v == 0 else (1 if v == me else 2) for v in board)


# ---------------------------------------------------------------- dataset

def all_positions():
    """Every non-terminal position reachable from the empty board."""
    seen = set()
    out = []
    stack = [EMPTY]
    while stack:
        b = stack.pop()
        if b in seen:
            continue
        seen.add(b)
        is_term, _ = terminal(b)
        if is_term:
            continue
        out.append(b)
        me = player_to_move(b)
        for c in legal_moves(b):
            stack.append(play(b, c, me))
    return out


def dataset(beta=0.6):
    """Training set: features, soft target distribution, legality mask.

    The target is a softmax over legal moves of `beta * minimax score`, so
    the argmax is always an optimal move while weaker moves keep a slice of
    probability proportional to how bad they are. That is what makes one
    classifier able to serve three difficulties by temperature alone.
    """
    import math
    X, Y, M, boards = [], [], [], []
    by_key = {}
    for b in all_positions():
        k = canonical_key(b)
        if k in by_key:
            continue
        by_key[k] = True
        scores = move_scores(b)
        mask = [1.0 if c in scores else 0.0 for c in range(9)]
        logits = [beta * scores[c] if c in scores else 0.0 for c in range(9)]
        mx = max(l for l, m in zip(logits, mask) if m)
        exps = [math.exp(l - mx) if m else 0.0 for l, m in zip(logits, mask)]
        tot = sum(exps)
        X.append(encode(b))
        Y.append([e / tot for e in exps])
        M.append(mask)
        boards.append(b)
    return X, Y, M, boards


def render(board, marks=(".", "X", "O")):
    rows = []
    for r in range(3):
        rows.append(" ".join(marks[board[r * 3 + c]] for c in range(3)))
    return "\n".join(rows)
