"""Evaluate the trained classifier: strength per difficulty + a proof that
`hard` cannot lose, by walking every game the opponent could possibly play.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttt
from serve import DIFFICULTY, Model

GAMES = 2000


def model_move(model, board, diff, rng):
    move, _, _ = model.pick(board, diff, rng)
    return move


def random_move(board, rng):
    return int(rng.choice(ttt.legal_moves(board)))


def perfect_move(board, rng):
    best = ttt.best_moves(board)
    return int(best[rng.integers(len(best))])


def play_game(model, diff, rng, opponent, model_player):
    board = ttt.EMPTY
    while True:
        is_term, w = ttt.terminal(board)
        if is_term:
            if w == 0:
                return "draw"
            return "win" if w == model_player else "loss"
        me = ttt.player_to_move(board)
        if me == model_player:
            c = model_move(model, board, diff, rng)
        else:
            c = opponent(board, rng)
        board = ttt.play(board, c, me)


def series(model, diff, opponent, label, rng):
    tally = {"win": 0, "draw": 0, "loss": 0}
    for g in range(GAMES):
        r = play_game(model, diff, rng, opponent, 1 if g % 2 == 0 else 2)
        tally[r] += 1
    print("  %-6s vs %-8s  win %5.1f%%  draw %5.1f%%  loss %5.1f%%"
          % (diff, label, 100.0 * tally["win"] / GAMES,
             100.0 * tally["draw"] / GAMES, 100.0 * tally["loss"] / GAMES))
    return tally


def exhaustive_hard(model, model_player):
    """Every possible opponent line against greedy argmax play."""
    out = {"win": 0, "draw": 0, "loss": 0, "nodes": 0}
    rng = np.random.default_rng(0)

    def walk(board):
        out["nodes"] += 1
        is_term, w = ttt.terminal(board)
        if is_term:
            if w == 0:
                out["draw"] += 1
            elif w == model_player:
                out["win"] += 1
            else:
                out["loss"] += 1
            return
        me = ttt.player_to_move(board)
        if me == model_player:
            walk(ttt.play(board, model_move(model, board, "hard", rng), me))
        else:
            for c in ttt.legal_moves(board):
                walk(ttt.play(board, c, me))

    walk(ttt.EMPTY)
    return out


def main():
    model = Model()
    print("model: %s" % model.meta)
    rng = np.random.default_rng(11)
    print("\n%d games per matchup, sides alternating:" % GAMES)
    for diff in ("easy", "medium", "hard"):
        series(model, diff, random_move, "random", rng)
    for diff in ("easy", "medium", "hard"):
        series(model, diff, perfect_move, "perfect", rng)

    print("\nblunder rate (sampled moves that are not minimax-optimal):")
    positions = [b for b in ttt.all_positions()]
    sample = [positions[i] for i in
              np.random.default_rng(3).choice(len(positions), 3000)]
    for diff in ("easy", "medium", "hard"):
        bad = 0
        for b in sample:
            opt = set(ttt.best_moves(b))
            if model_move(model, b, diff, rng) not in opt:
                bad += 1
        print("  %-6s %5.1f%%  (temperature %.2f)"
              % (diff, 100.0 * bad / len(sample), DIFFICULTY[diff]["temperature"]))

    print("\nexhaustive check of `hard` against every possible opponent line:")
    total_losses = 0
    for p in (1, 2):
        r = exhaustive_hard(model, p)
        total_losses += r["loss"]
        print("  as %s: %d wins, %d draws, %d losses (%d nodes)"
              % ("X" if p == 1 else "O", r["win"], r["draw"], r["loss"],
                 r["nodes"]))
    print("RESULT: %s" % ("hard is unbeatable" if total_losses == 0
                          else "hard LOSES %d lines" % total_losses))
    return 0 if total_losses == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
