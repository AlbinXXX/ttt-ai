#!/usr/bin/env python3
"""Tic-tac-toe against a neural move classifier hosted on the Mac mini.

The model never runs locally. One long-lived SSH process hosts it and this
client exchanges one JSON line per move with it.

    ./play.py                 # menu
    ./play.py -d hard -s O    # straight into a game
    ./play.py --ping          # check the remote model
"""
import argparse
import json
import os
import random
import subprocess
import sys
import time

SSH_TARGET = os.environ.get("TTT_SSH_TARGET", "user@your-host")
SSH_OPTS = os.environ.get(
    "TTT_SSH_OPTS",
    "-o ConnectTimeout=10"
    " -o ServerAliveInterval=30 -o ServerAliveCountMax=3").split()
REMOTE_DIR = os.environ.get("TTT_REMOTE_DIR", "~/ttt-ai")

LINES = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6),
         (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))
DIFFS = ("easy", "medium", "hard")

C = {
    "reset": "\033[0m", "dim": "\033[2m", "bold": "\033[1m",
    "x": "\033[96m", "o": "\033[95m", "win": "\033[92m",
    "warn": "\033[93m", "bad": "\033[91m", "head": "\033[94m",
}
if not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
    C = dict((k, "") for k in C)


def c(key, text):
    return "%s%s%s" % (C[key], text, C["reset"]) if C[key] else str(text)


# --------------------------------------------------------------- transport

class RemoteModel(object):
    """A persistent `ssh host python3 serve.py` pipe."""

    def __init__(self, target=SSH_TARGET, opts=SSH_OPTS, remote_dir=REMOTE_DIR):
        self.cmd = (["ssh", "-T"] + opts + [target] +
                    ["python3 -u %s/serve.py" % remote_dir])
        self.target = target
        self.proc = None
        self.meta = {}
        self.host = target
        self.connect_ms = 0.0
        self.reconnects = 0
        self.last_error = None

    # ------------------------------------------------------------ lifecycle
    def _spawn(self):
        t0 = time.time()
        self.proc = subprocess.Popen(
            self.cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, universal_newlines=True, bufsize=1)
        line = self.proc.stdout.readline()
        if not line:
            err = self.proc.stderr.read()
            raise RuntimeError("remote model did not start:\n%s" % err.strip())
        hello = json.loads(line)
        if not hello.get("ok"):
            raise RuntimeError("remote model error: %s" % hello.get("error"))
        self.meta = hello.get("model", {})
        self.connect_ms = (time.time() - t0) * 1000.0

    def _kill(self):
        if not self.proc:
            return
        try:
            if self.proc.poll() is None:
                self.proc.kill()
                self.proc.wait(timeout=5)
        except Exception:
            pass
        self.proc = None

    def reconnect(self):
        """Drop a dead pipe and open a new one."""
        self._kill()
        self._spawn()
        self.reconnects += 1

    @property
    def alive(self):
        return bool(self.proc) and self.proc.poll() is None

    def __enter__(self):
        self._spawn()
        return self

    def __exit__(self, *exc):
        try:
            if self.alive:
                self.proc.stdin.write(json.dumps({"cmd": "quit"}) + "\n")
                self.proc.stdin.flush()
                self.proc.wait(timeout=5)
        except Exception:
            self._kill()
        return False

    # ---------------------------------------------------------------- calls
    def _call_once(self, req):
        if not self.alive:
            raise BrokenPipeError("ssh process is not running")
        t0 = time.time()
        self.proc.stdin.write(json.dumps(req) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            err = ""
            try:
                err = self.proc.stderr.read()
            except Exception:
                pass
            raise BrokenPipeError("lost the SSH pipe to the model %s" % err.strip())
        resp = json.loads(line)
        resp["_rtt_ms"] = round((time.time() - t0) * 1000.0, 1)
        return resp

    def call(self, **req):
        """One request, reopening the SSH pipe once if it has died.

        An idle pipe can be dropped by the network or by the Mac sleeping, and
        the first casualty would otherwise be a move mid-demo."""
        try:
            return self._call_once(req)
        except (BrokenPipeError, OSError, ValueError) as exc:
            self.last_error = str(exc)
            self.reconnect()
            resp = self._call_once(req)
            resp["_reconnected"] = True
            return resp


# ------------------------------------------------------------------- rules

def winner_line(board):
    for a, b, d in LINES:
        if board[a] and board[a] == board[b] == board[d]:
            return board[a], (a, b, d)
    return 0, None


def terminal(board):
    w, line = winner_line(board)
    if w:
        return True, w, line
    if 0 not in board:
        return True, 0, None
    return False, 0, None


def to_str(board):
    return "".join(str(v) for v in board)


# ---------------------------------------------------------------- printing

GLYPH = {0: None, 1: "X", 2: "O"}


def board_lines(board, highlight=(), win_line=None):
    out = []
    for r in range(3):
        cells = []
        for q in range(3):
            i = r * 3 + q
            v = board[i]
            if v == 0:
                cells.append(c("dim", " %d " % (i + 1)))
            else:
                g = GLYPH[v]
                style = "win" if win_line and i in win_line else (
                    "warn" if i in highlight else ("x" if v == 1 else "o"))
                cells.append(c(style, " %s " % g))
        out.append("|".join(cells))
        if r < 2:
            out.append(c("dim", "---+---+---"))
    return out


def heat_lines(probs, board):
    out = []
    for r in range(3):
        cells = []
        for q in range(3):
            i = r * 3 + q
            if board[i] != 0:
                cells.append(c("dim", "  -  "))
                continue
            p = probs[i] * 100.0
            style = "win" if p >= 50 else ("warn" if p >= 10 else "dim")
            cells.append(c(style, "%4.1f%%" % p))
        out.append(" ".join(cells))
        if r < 2:
            out.append("")
    return out


def show(board, probs=None, label="", highlight=(), win_line=None,
         prob_board=None):
    left = board_lines(board, highlight, win_line)
    if probs is None:
        print()
        for ln in left:
            print("   " + ln)
        print()
        return
    # the map belongs to the position the model actually reasoned about,
    # so the cell it chose still shows its own probability
    right = heat_lines(probs, prob_board if prob_board is not None else board)
    head = c("dim", "model probabilities" + ((" (%s)" % label) if label else ""))
    print()
    print("   %-13s   %s" % ("", head))
    for i, ln in enumerate(left):
        print("   %s      %s" % (ln, right[i] if i < len(right) else ""))
    print()


def bar(p, width=22):
    n = int(round(p * width))
    return "#" * n + c("dim", "." * (width - n))


# ------------------------------------------------------------------- game

def ask_difficulty():
    print(c("bold", "\n  difficulty"))
    blurb = {
        "easy": "temperature 6.0  - samples wide, blunders about half its moves",
        "medium": "temperature 0.75 - punishes mistakes, still losable",
        "hard": "argmax           - proven unbeatable, best you get is a draw",
    }
    for i, d in enumerate(DIFFS, 1):
        print("   %d) %-7s %s" % (i, d, c("dim", blurb[d])))
    while True:
        s = input("\n  choose [1-3]: ").strip().lower()
        if s in ("1", "2", "3"):
            return DIFFS[int(s) - 1]
        if s in DIFFS:
            return s


def ask_side():
    while True:
        s = input("  play as X (first) or O (second)? [X/o/r]: ").strip().lower()
        if s in ("", "x"):
            return 1
        if s == "o":
            return 2
        if s == "r":
            return random.choice((1, 2))


def ask_move(board):
    while True:
        s = input("  your move [1-9, a=analyse, q=quit]: ").strip().lower()
        if s in ("q", "quit"):
            return "quit"
        if s in ("a", "analyse", "analyze"):
            return "analyze"
        if s.isdigit() and 1 <= int(s) <= 9:
            i = int(s) - 1
            if board[i] == 0:
                return i
            print(c("bad", "  cell %s is taken" % s))
        else:
            print(c("dim", "  pick an empty cell 1-9"))


def print_analysis(resp):
    scores = resp["minimax_scores"]
    print("\n  " + c("bold", "position analysis") + c(
        "dim", "   (minimax: + good for the player to move)"))
    print("  %-5s %-9s %-24s %-24s %s"
          % ("cell", "minimax", "easy", "medium", "hard"))
    for cell in sorted(int(k) for k in scores):
        row = []
        for d in DIFFS:
            p = resp["views"][d][cell]
            row.append("%5.1f%% %s" % (p * 100, bar(p, 14)))
        tag = c("win", "%+d" % scores[str(cell)]) if cell in resp["optimal_moves"] \
            else "%+d" % scores[str(cell)]
        print("  %-5d %-9s %s" % (cell + 1, tag, "  ".join(row)))
    print(c("dim", "  optimal: %s\n" % ", ".join(
        str(m + 1) for m in resp["optimal_moves"])))


def play_one(model, difficulty, human):
    board = [0] * 9
    ai = 2 if human == 1 else 1
    moves = 0
    stats = {"ai_moves": 0, "ai_blunders": 0, "rtt": []}
    print(c("head", "\n  you are %s, the model is %s, difficulty %s"
            % (GLYPH[human], GLYPH[ai], difficulty)))
    show(board)
    while True:
        done, w, line = terminal(board)
        if done:
            show(board, win_line=line)
            if w == 0:
                print(c("warn", "  draw."))
                res = "draw"
            elif w == human:
                print(c("win", "  you win."))
                res = "win"
            else:
                print(c("bad", "  the model wins."))
                res = "loss"
            if stats["rtt"]:
                print(c("dim", "  %d model moves, %d not optimal, median SSH "
                               "round trip %.0f ms"
                        % (stats["ai_moves"], stats["ai_blunders"],
                           sorted(stats["rtt"])[len(stats["rtt"]) // 2])))
            return res, stats
        turn = 1 if moves % 2 == 0 else 2
        if turn == human:
            mv = ask_move(board)
            if mv == "quit":
                return "quit", stats
            if mv == "analyze":
                resp = model.call(cmd="analyze", board=to_str(board))
                if resp.get("ok"):
                    print_analysis(resp)
                else:
                    print(c("bad", "  " + str(resp.get("error"))))
                continue
            board[mv] = human
            moves += 1
            show(board, highlight=(mv,))
            continue
        before = list(board)
        resp = model.call(cmd="move", board=to_str(board), difficulty=difficulty)
        if not resp.get("ok"):
            raise RuntimeError(resp.get("error"))
        mv = resp["move"]
        board[mv] = ai
        moves += 1
        stats["ai_moves"] += 1
        stats["rtt"].append(resp["_rtt_ms"])
        if not resp["was_optimal"]:
            stats["ai_blunders"] += 1
        show(board, probs=resp["probs"], label=difficulty, highlight=(mv,),
             prob_board=before)
        verdict = c("win", "optimal") if resp["was_optimal"] else c(
            "bad", "blunder (best was %s)" % ", ".join(
                str(m + 1) for m in resp["optimal_moves"]))
        print("  model plays %s  %s  %s" % (
            c("bold", mv + 1),
            c("dim", "p=%.1f%%  T=%.2f" % (resp["confidence"] * 100,
                                           resp["temperature"])),
            verdict))
        print(c("dim", "  %s on %s: %.1f ms inference, %.0f ms round trip"
                % (difficulty, model.host, resp["infer_ms"], resp["_rtt_ms"])))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-d", "--difficulty", choices=DIFFS)
    ap.add_argument("-s", "--side", choices=("X", "O", "x", "o", "r"))
    ap.add_argument("--ping", action="store_true",
                    help="report the remote model and exit")
    ap.add_argument("--evaluate", action="store_true",
                    help="run the strength + unbeatability suite on the host")
    ap.add_argument("--train", action="store_true",
                    help="retrain the classifier on the host")
    args = ap.parse_args()

    if args.evaluate or args.train:
        script = "train.py" if args.train else "evaluate.py"
        print(c("dim", "  running %s on %s ...\n" % (script, SSH_TARGET)))
        return subprocess.call(["ssh", "-T"] + SSH_OPTS + [SSH_TARGET] +
                               ["cd %s && python3 -u %s" % (REMOTE_DIR, script)])

    print(c("bold", "\n  tic-tac-toe  ") + c("dim", "classifier hosted on %s"
                                             % SSH_TARGET))
    try:
        with RemoteModel() as model:
            m = model.meta
            model.host = m.get("host") or SSH_TARGET.split("@")[-1]
            print(c("dim", "  model %s, %s params, trained on %s positions, "
                           "optimal-move accuracy %.1f%%  (ssh up in %.0f ms)"
                    % ("-".join(str(s) for s in m.get("sizes", [])),
                       m.get("parameters", "?"), m.get("positions", "?"),
                       100 * m.get("accuracy", 0), model.connect_ms)))
            if args.ping:
                print(json.dumps(model.call(cmd="ping"), indent=2))
                return 0
            score = {"win": 0, "draw": 0, "loss": 0}
            difficulty = args.difficulty
            side = {"x": 1, "o": 2, "r": random.choice((1, 2))}.get(
                (args.side or "").lower())
            while True:
                d = difficulty or ask_difficulty()
                h = side or ask_side()
                res, _ = play_one(model, d, h)
                if res == "quit":
                    break
                score[res] += 1
                print(c("dim", "  session: %d won, %d drawn, %d lost"
                        % (score["win"], score["draw"], score["loss"])))
                again = input("\n  another? [Y/n/d=change difficulty]: "
                              ).strip().lower()
                if again in ("n", "q", "no"):
                    break
                if again == "d":
                    difficulty = ask_difficulty()
                side = None
            print()
    except (KeyboardInterrupt, EOFError):
        print("\n  bye\n")
    except Exception as exc:
        print(c("bad", "\n  %s\n" % exc))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
