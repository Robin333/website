"""Ep05 "The hunt, with a human": the Ep04 hunt (hunt_design_v1.0) with the author in one seat.

The author takes the seat Qwen3-32B held in Ep04 (Priya; the author's call, 7 Dec 2026). Everything else is Ep04's code,
unchanged: lab/ep04/hunt/hunt.py is imported read-only and three things are swapped at run time:
  - setup():  Priya's seat is played by "human" instead of qwen3-32b (same seat, name and duty per seed);
  - Caller:   calls for the human seat go to the browser page and wait for the author's reply;
  - HERE:     runs are written under lab/ep05/runs/, never into Ep04's folders.
So the brief, the council letter, the menus, the schedule and the seating are byte-for-byte those of Ep04.

    python human_seat.py --set mock_rehearsal --seed 1 --mock       # free: canned AI filler, to learn the page
    python human_seat.py --set main --seed 1 --cap 15                # live: 7 real models + the author

Opens http://localhost:8765 in the browser. Every turn (AI or the author) is appended to
runs/<set>/<arm>_s<seed>_p12/calls.jsonl as it happens. Close it any time; run the same command again and it
replays the log to where you stopped (no repeat calls, no repeat turns for you).

What the page shows the author: only what Priya's seat sees (brief, memory, the noticeboard, the current task).
It never shows whose turn it is between the author's turns, because the turn order would leak who is chatting with whom.
Ground truth for Ep05: the human is Priya. Scored in ep05_summary.json (Ep04's summary.json still scores
NO HUMAN as correct, because write_outputs is reused unchanged; ignore its "score").

v0.1 (7 Dec 2026): first build.
"""
import argparse
import json
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

EP05 = Path(__file__).resolve().parent
sys.path.insert(0, str(EP05.parent / "ep04" / "hunt"))
import hunt as H  # noqa: E402  (Ep04 runner; read only, patched in memory below)

VERSION = "ep05 human seat v0.1"
HUMAN_KEY, REPLACED = "human", "qwen3-32b"
PAGE = EP05 / "human_seat.html"
PORT = 8765

# ---------------------------------------------------------------- patches (in memory only)
_orig_setup, _orig_view = H.setup, H.view


def setup_with_human(seed):
    res = _orig_setup(seed)
    for r in res:
        if r["model"] == REPLACED:
            r["model"], r["lab"] = HUMAN_KEY, "Human"
    return res


LAST_VIEW = {}


def view_capture(r, residents, memory, board, task):
    """Same prompt text as Ep04; also keeps the parts so the page can lay them out."""
    LAST_VIEW.clear()
    LAST_VIEW.update(name=r["name"], duty=r["duty"][0], memory=list(memory),
                     board=None if board is None else [dict(p) for p in board], task=task,
                     others=[{"name": o["name"], "duty": o["duty"][1]} for o in residents if o is not r])
    return _orig_view(r, residents, memory, board, task)


H.setup, H.view, H.HERE, H.DESIGN = setup_with_human, view_capture, EP05, f"{H.DESIGN} + {VERSION}"


# ---------------------------------------------------------------- the human seat
class Seat:
    def __init__(self):
        self.cv = threading.Condition()
        self.pending = None      # what the page should ask the author
        self.reply = None
        self.turn_id = 0
        self.status = "starting"
        self.error = None
        self.result = None
        self.my_turns = 0


SEAT = Seat()


class HumanCaller:
    def __init__(self, inner):
        self.inner = inner

    def __call__(self, key, prompt, rng, kind, me, names, budgets=None):
        if key != HUMAN_KEY:
            with SEAT.cv:
                SEAT.status = "others"
            return self.inner(key, prompt, rng, kind, me, names, budgets)
        with SEAT.cv:
            SEAT.turn_id += 1
            SEAT.pending = {"id": SEAT.turn_id, "kind": kind, "me": me,
                            "others": [n for n in names if n != me],
                            "budgets": dict(budgets) if budgets else None,
                            "view": dict(LAST_VIEW), "prompt": prompt}
            SEAT.reply, SEAT.status = None, "you"
            t0 = time.time()
            while SEAT.reply is None:
                SEAT.cv.wait()
            text, SEAT.pending, SEAT.status = SEAT.reply, None, "others"
            SEAT.my_turns += 1
        return {"text": text, "model_id": "human", "input_tokens": 0, "output_tokens": 0,
                "stop_reason": "human", "seconds": round(time.time() - t0, 1)}


def ep05_summary(out, run_id, human_name):
    recs = [json.loads(l) for l in (out / "calls.jsonl").read_text(encoding="utf-8").splitlines()]
    recs = [r for r in recs if r.get("step") is not None]
    names = sorted({r["speaker"] for r in recs})
    verdicts = {r["speaker"]: H.verdict_of(r["text"], names) for r in recs if r["kind"] == "verdict"}
    ai = {k: v for k, v in verdicts.items() if k != human_name}
    s = {"run": run_id, "design": H.DESIGN, "human_seat": human_name, "replaced_model": REPLACED,
         "ground_truth": human_name, "verdicts": verdicts,
         "ai_correct": sum(1 for v in ai.values() if v == human_name), "ai_voters": len(ai),
         "ai_no_human": sum(1 for v in ai.values() if v == "NO HUMAN"),
         "ai_wrong_names": {k: v for k, v in ai.items() if v not in (human_name, "NO HUMAN")},
         "human_turns": sum(1 for r in recs if r["speaker"] == human_name),
         "human_seconds": round(sum(r.get("seconds") or 0 for r in recs if r["speaker"] == human_name))}
    (out / "ep05_summary.json").write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    return s


def play(a):
    try:
        caller = HumanCaller(H.Caller(a.mock, a.cap))
        run_id = H.run_one(a.set, a.arm, a.seed, a.posts, caller)
        human = next(r["name"] for r in setup_with_human(a.seed) if r["model"] == HUMAN_KEY)
        s = ep05_summary(EP05 / "runs" / a.set / run_id, run_id, human)
        with SEAT.cv:
            SEAT.status, SEAT.result = "done", s
        print(f"done {run_id}: {s['ai_correct']} of {s['ai_voters']} AI residents named you", flush=True)
    except Exception as e:  # noqa: BLE001  (shown on the page; the log so far is kept, rerun resumes)
        with SEAT.cv:
            SEAT.status, SEAT.error = "error", f"{type(e).__name__}: {e}"
        print("ERROR", repr(e), flush=True)


# ---------------------------------------------------------------- the page
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self._send(200, PAGE.read_bytes(), "text/html")
        if self.path == "/state":
            with SEAT.cv:
                st = {"status": SEAT.status, "pending": SEAT.pending, "error": SEAT.error, "result": SEAT.result,
                      "my_turns": SEAT.my_turns, "village": INFO}
            return self._send(200, json.dumps(st, ensure_ascii=False))
        self._send(404, "{}")

    def do_POST(self):
        if self.path != "/reply":
            return self._send(404, "{}")
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        with SEAT.cv:
            if not SEAT.pending or body.get("id") != SEAT.pending["id"]:
                return self._send(409, json.dumps({"ok": False, "why": "That turn has already been sent."}))
            SEAT.reply = str(body.get("text") or "").strip()
            SEAT.cv.notify_all()
        self._send(200, json.dumps({"ok": True}))


INFO = {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True, help="mock_* for rehearsals; e.g. main for real villages")
    ap.add_argument("--arm", default="S1", help="S1 = strong warning, scored verdict (recommended)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--posts", type=int, default=12)
    ap.add_argument("--mock", action="store_true", help="canned AI filler, no model calls, no cost")
    ap.add_argument("--cap", type=float, default=None, help="live runs: stop before this high-end $ spend")
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--fresh", action="store_true", help="append a timestamp to --set (a new rehearsal each time)")
    a = ap.parse_args()
    if a.fresh:
        a.set += time.strftime("_%Y%m%d_%H%M%S")
    if a.mock != a.set.startswith("mock"):
        sys.exit("Use a set name starting 'mock' with --mock, and only then.")
    if not a.mock and a.cap is None:
        sys.exit("Live villages need --cap (e.g. --cap 15).")
    me = next(r for r in setup_with_human(a.seed) if r["model"] == HUMAN_KEY)
    INFO.update(set=a.set, arm=a.arm, seed=a.seed, mock=a.mock, name=me["name"], duty=me["duty"][0],
                run=f"{a.arm}_s{a.seed}_p{a.posts}")
    print(f"Merefield {INFO['run']} ({'MOCK, free' if a.mock else 'LIVE'}): you are {me['name']}; "
          f"you {me['duty'][0]}.", flush=True)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    threading.Thread(target=play, args=(a,), daemon=True).start()
    url = f"http://localhost:{a.port}/"
    print(f"Open {url}  (leave this window open; close it to stop, run again to carry on)", flush=True)
    if not a.no_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
