"""Does the classifier take a win when one is sitting there?

Checks two tactics that need no search at all:
  WIN   -- a legal move that completes a line right now
  BLOCK -- the opponent has such a move and we do not, so we must take the cell

Also reports what the TRAINING TARGET said about those moves, because if the
label never insisted on the win, the network was never taught to take it.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.abspath(__file__)), os.pardir, "src"))
np.seterr(all="ignore")
from mnk import Game, EMPTY
import bigboard as B


def winning_cells(g, b, who):
    return [c for c in g.legal(b) if g.wins_at(g.play(b, c, who), c)]


def report(n, k, limit=4000):
    g = Game(n, k)
    try:
        layers = B.load_model(n, k)
        d = np.load(B.paths(n, k)[0])
        # Use the input encoding the model was trained with (week 10 added
        # "feat"); serve.py does the same, see _enc_of().
        with open(B.paths(n, k)[2]) as fh:
            B.ENC = json.load(fh).get("encoding", "plain")
    except Exception as e:
        print("  %s: %s" % (B.tag(n, k), e))
        return
    boards = [tuple(int(v) for v in r) for r in d["boards"]][:limit]
    Y = d["Y"][:limit]

    win_tot = win_hit = 0
    blk_tot = blk_hit = 0
    frk_tot = frk_hit = 0
    af_tot = af_hit = 0
    tgt_on_win = []
    for i, b in enumerate(boards):
        if g.terminal(b)[0]:
            continue
        me = g.to_move(b)
        them = 2 if me == 1 else 1
        mine = winning_cells(g, b, me)
        if mine:
            win_tot += 1
            pick = B.net_move(g, layers, b)
            if pick in mine:
                win_hit += 1
            tgt_on_win.append(float(max(Y[i][c] for c in mine)))
            continue                      # a win outranks a block
        theirs = winning_cells(g, b, them)
        if theirs:
            blk_tot += 1
            if B.net_move(g, layers, b) in theirs:
                blk_hit += 1
            continue
        forks = g.fork_cells(b, me)
        if forks:
            frk_tot += 1
            if B.net_move(g, layers, b) in forks:
                frk_hit += 1
            continue
        theirforks = g.fork_cells(b, them)
        if theirforks:
            af_tot += 1
            if B.net_move(g, layers, b) in theirforks:
                af_hit += 1
    print("  %-9s win %5d taken %5.1f%%  |  block %5d made %5.1f%%  |  fork %5d taken %5.1f%%"
          % (B.tag(n, k), win_tot, 100.0 * win_hit / max(1, win_tot),
             blk_tot, 100.0 * blk_hit / max(1, blk_tot),
             frk_tot, 100.0 * frk_hit / max(1, frk_tot)))
    print("  %-9s   anti-fork: %5d positions, stopped %5.1f%%   <- the weak rung"
          % ("", af_tot, 100.0 * af_hit / max(1, af_tot)))



if __name__ == "__main__":
    print("\nImmediate tactics, measured on the sampled positions\n")
    for n, k in ((3, 3), (4, 4), (5, 4), (6, 4)):
        report(n, k)
    print()
