"""Prove the search baselines agree before trusting any comparison.

Alpha-beta must return exactly what plain minimax returns -- it prunes
branches that cannot affect the result, so the value and the set of best
moves have to match. Separately, the m,n,k engine's 3x3 answers must match
the original standalone oracle in ttt.py, which was written independently.
"""
import random
import sys
import os

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.abspath(__file__)), os.pardir, "src"))
import ttt
from mnk import Game

FAILS = []


def check(label, expected, actual):
    if expected != actual:
        FAILS.append("%s: expected %r, got %r" % (label, expected, actual))
        return False
    return True


def random_position(g, rng, max_stones):
    b = g.empty
    for _ in range(rng.randrange(max_stones + 1)):
        done, _ = g.terminal(b)
        if done:
            break
        b = g.play(b, rng.choice(g.legal(b)), g.to_move(b))
    return b


def main():
    rng = random.Random(1)

    # --- 1. alpha-beta == minimax, value and best-move set, on 3x3 --------
    g = Game(3, 3)
    tested = 0
    for _ in range(400):
        b = random_position(g, rng, 6)
        if g.terminal(b)[0]:
            continue
        tested += 1
        mm_c, mm_v, mm_st = g.best_move_minimax(b)
        ab_c, ab_v, ab_st = g.best_move_ab(b)
        check("3x3 value at %s" % (b,), mm_v, ab_v)
        # the chosen cell may differ between equally good moves, but the
        # value of the chosen cell must be the best available
        best, scored = g.optimal_moves(b)
        check("3x3 ab picked a best move at %s" % (b,), True, ab_c in best)
        check("3x3 minimax picked a best move at %s" % (b,), True, mm_c in best)
    print("1. alpha-beta vs plain minimax on %d 3x3 positions: %s"
          % (tested, "same value and best move" if not FAILS else "MISMATCH"))

    # --- 2. the m,n,k engine agrees with the original ttt.py oracle -------
    agree = 0
    checked = 0
    for _ in range(400):
        b = random_position(g, rng, 7)
        if g.terminal(b)[0]:
            continue
        checked += 1
        mnk_best, _ = g.optimal_moves(b)
        ttt_best = ttt.best_moves(tuple(b))
        if set(mnk_best) == set(ttt_best):
            agree += 1
        else:
            FAILS.append("oracle disagreement at %s: mnk %s vs ttt %s"
                         % (b, mnk_best, ttt_best))
    print("2. m,n,k engine vs the original ttt.py oracle: %d/%d positions agree"
          % (agree, checked))

    # --- 3. pruning must not change the answer on 4x4 either --------------
    g4 = Game(4, 4)
    tested4 = 0
    for _ in range(60):
        b = random_position(g4, rng, 11)
        if g4.terminal(b)[0] or b.count(0) > 7:
            continue
        tested4 += 1
        mm_c, mm_v, mm_st = g4.best_move_minimax(b)
        ab_c, ab_v, ab_st = g4.best_move_ab(b)
        check("4x4 value at %s" % (b,), mm_v, ab_v)
        best, _ = g4.optimal_moves(b)
        check("4x4 ab picked a best move", True, ab_c in best)
    print("3. alpha-beta vs plain minimax on %d 4x4 endgames: %s"
          % (tested4, "same value" if not FAILS else "MISMATCH"))

    # --- 4. pruning really is cheaper ------------------------------------
    b = g.empty
    _, _, mm_st = g.best_move_minimax(b)
    _, _, ab_st = g.best_move_ab(b)
    print("4. nodes to solve an empty 3x3: minimax %d, alpha-beta %d (%.0fx fewer)"
          % (mm_st["nodes"], ab_st["nodes"], mm_st["nodes"] / ab_st["nodes"]))

    # --- 5. the fast win check agrees with the full board scan -----------
    # wins_at(b, c) asks whether the stone on c completes a line, which is
    # not the same question as "does this player have a line somewhere".
    # The two correct properties are implication and existence.
    bad = 0
    for _ in range(3000):
        b = random_position(g4, rng, 12)
        w = g4.winner(b)
        hits = [c for c in range(g4.size) if b[c] and g4.wins_at(b, c)]
        for c in hits:
            if w != b[c]:
                bad += 1           # claimed a line that the scan cannot see
        if w and not any(b[c] == w for c in hits):
            bad += 1               # scan sees a line the fast check missed
    print("5. fast win check vs full board scan: %d disagreements" % bad)
    if bad:
        FAILS.append("win detection mismatch")

    print()
    if FAILS:
        print("FAILED (%d):" % len(FAILS))
        for f in FAILS[:8]:
            print("  " + f)
        return 1
    print("all search baselines verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
