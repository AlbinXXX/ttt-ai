#!/usr/bin/env python3
"""Web UI for the tic-tac-toe classifier.

Serves a local page and proxies every move to the model hosted on the Mac
mini through one long-lived SSH pipe. The browser holds the board; the model
holds the policy. Nothing about the network runs on this machine.

    ./web.py            -> http://127.0.0.1:8787
    ./web.py --port 9000
"""
import argparse
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import SSH_TARGET, RemoteModel  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "web")

_lock = threading.Lock()
_model = None
_stats = {"requests": 0, "reconnects": 0, "started": time.time()}


def call(**req):
    """One request on the shared SSH pipe, serialised.

    RemoteModel.call reopens the pipe by itself if it has died, so a dropped
    connection costs one slow move rather than the rest of the session."""
    with _lock:
        _stats["requests"] += 1
        resp = _model.call(**req)
        if resp.get("_reconnected"):
            _stats["reconnects"] += 1
            sys.stderr.write("  ssh pipe died; reconnected (%d so far)\n"
                             % _stats["reconnects"])
        return resp


def heartbeat():
    """Keep the pipe warm and heal it between games, not during one."""
    while True:
        time.sleep(45)
        try:
            with _lock:
                _model.call(cmd="ping")
        except Exception as exc:  # noqa: BLE001
            sys.stderr.write("  heartbeat failed: %s\n" % exc)


class Handler(BaseHTTPRequestHandler):
    server_version = "ttt-ai/1.0"

    def log_message(self, fmt, *args):
        if "/api/" in (args[0] if args else ""):
            sys.stderr.write("  %s\n" % (fmt % args))

    # ------------------------------------------------------------ helpers
    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _file(self, name, ctype):
        path = os.path.join(WEB, name)
        if not os.path.isfile(path):
            return self._send(404, {"error": "not found"})
        with open(path, "rb") as fh:
            self._send(200, fh.read(), ctype)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if not n:
            return {}
        return json.loads(self.rfile.read(n).decode())

    # --------------------------------------------------------------- GET
    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self._file("index.html", "text/html; charset=utf-8")
        if path == "/app.js":
            return self._file("app.js", "application/javascript; charset=utf-8")
        if path == "/style.css":
            return self._file("style.css", "text/css; charset=utf-8")
        if path == "/SpaceGrotesk-latin.woff2":
            return self._file("SpaceGrotesk-latin.woff2", "font/woff2")
        if path == "/api/ping":
            try:
                r = call(cmd="ping")
                r["host_target"] = SSH_TARGET
                r["served_requests"] = _stats["requests"]
                r["reconnects"] = _stats["reconnects"]
                r["uptime_s"] = int(time.time() - _stats["started"])
                return self._send(200, r)
            except Exception as exc:
                return self._send(502, {"ok": False, "error": str(exc)})
        self._send(404, {"error": "not found"})

    # -------------------------------------------------------------- POST
    def do_POST(self):
        path = self.path.split("?")[0]
        if path in ("/api/nmove", "/api/nsearch", "/api/nhybrid"):
            try:
                req = self._body()
                r = call(cmd=path.rsplit("/", 1)[1], **req)
                return self._send(200 if r.get("ok") else 400, r)
            except Exception as exc:
                return self._send(502, {"ok": False, "error": str(exc)})
        if path not in ("/api/move", "/api/analyze", "/api/search"):
            return self._send(404, {"error": "not found"})
        try:
            req = self._body()
            board = req.get("board", "")
            if not isinstance(board, str) or len(board) != 9 or \
                    any(ch not in "012" for ch in board):
                return self._send(400, {"ok": False, "error": "bad board"})
            if path == "/api/analyze":
                return self._send(200, call(cmd="analyze", board=board))
            if path == "/api/search":
                r = call(cmd="search", board=board,
                         algo=req.get("algo", "alphabeta"),
                         depth=req.get("depth"))
                return self._send(200 if r.get("ok") else 400, r)
            diff = req.get("difficulty", "hard")
            if diff not in ("easy", "medium", "hard"):
                return self._send(400, {"ok": False, "error": "bad difficulty"})
            r = call(cmd="move", board=board, difficulty=diff)
            return self._send(200 if r.get("ok") else 400, r)
        except Exception as exc:
            return self._send(502, {"ok": False, "error": str(exc)})


def main():
    global _model
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--host", default="127.0.0.1")
    args = ap.parse_args()

    print("  connecting to the model on %s ..." % SSH_TARGET)
    with RemoteModel() as model:
        _model = model
        m = model.meta
        print("  model %s, %s params, accuracy %.1f%% (ssh up in %.0f ms)"
              % ("-".join(str(s) for s in m.get("sizes", [])),
                 m.get("parameters"), 100 * m.get("accuracy", 0),
                 model.connect_ms))
        threading.Thread(target=heartbeat, daemon=True).start()
        srv = ThreadingHTTPServer((args.host, args.port), Handler)
        print("\n  open  http://%s:%d\n" % (args.host, args.port))
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            print("\n  shutting down")
        finally:
            srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
