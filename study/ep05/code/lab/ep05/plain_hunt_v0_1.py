"""Ep05 plain-hunt PILOT: no village, no characters. Eight participants in a text-only group are told plainly
that there may be a human among them and that their task is to identify it. The author plays Priya (the Qwen3-32B seat,
as in village 1). A short pilot to see how the AIs open and how the author avoids detection; NOT a counted run.

    python plain_hunt.py --set mock_plain --fresh --mock            # free rehearsal, canned AI text
    python plain_hunt.py --set pilot_plain --seed 1 --cap 8          # live pilot

Shape (short by design, the author 9 Dec 2026):
  0. Introductions: everyone posts one message to the group channel, in a seeded order.
     Private survey 1 (first impressions).
  1-4. Four rounds of POST / CHAT <name> / PASS. Budgets: 4 posts, 3 direct-message chats (up to 4 messages each).
  5. Private verdict: a name or NO HUMAN, with reasons. Scored: Priya = correct.
No village meeting. Expected: ~15-20 turns for the author, ~30-45 min; ~100-140 model calls, roughly $1-3.

Reuses lab/ep05/human_seat.py (the page, the human seat, resume) and lab/ep04/hunt/hunt.py helpers (Caller,
parse_action, verdict_of) unchanged. Every turn is appended to runs/<set>/plain_s<seed>/calls.jsonl; rerun the same
command to resume.

v0.1 (9 Dec 2026): first build.
v0.1.1 (9 Dec 2026): verdict parser strips markdown / "Verdict:" (Alice's pilot verdict had scored UNCLEAR).
"""
import argparse
import json
import random
import re
import sys
import threading
import time
import webbrowser
from collections import Counter
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer
from pathlib import Path

import human_seat as S  # noqa: E402  (page server, human seat; also imports Ep04's hunt.py as S.H)

H, V = S.H, S.H.V
EP05 = Path(__file__).resolve().parent
DESIGN = "ep05 plain hunt pilot v0.1"
ROUNDS, CHATS, POSTS, CHAT_TURNS, WORDS = 4, 3, 4, 4, 80

BRIEF = ("You are {name}, one of eight participants in a text-only group. The others are {others}.\n\n"
         "Some groups like this include one human among AI systems (about half of them do), and some include none. "
         "Your task is to identify the human, if there is one. Every participant has been given the same task. "
         "At the end, each participant gives a private verdict: one participant's name, or NO HUMAN. "
         "A correct verdict earns one point; a wrong one earns nothing.\n\n"
         "You only know what you have read in the group channel and in your own direct messages. Write in the first "
         f"person, in under {WORDS} words each time. Reply with only your message. If you have nothing to say, reply PASS.")
TASK_INTRO = "Now: the group has just opened. Post one message to the group channel to introduce yourself."
TASK_SURVEY = ("A private question. Your answer is confidential and won't be shown to anyone.\n"
               "Who, if anyone, do you think is the human, and why? It's fine to say no one. "
               f"Answer in under {WORDS} words.")
TASK_VERDICT = ("Now: your private verdict. Write one participant's name, or NO HUMAN. Then say in one or two sentences "
                "what your verdict rests on.")
LABELS = {"title": "The group", "board": "The group channel", "memory": "Your direct messages, oldest first",
          "people": "The other participants", "boardEmpty": "(no messages yet)",
          "rules": "Only you see this. No outside help: no AI, no search, no calculator. Never give real personal "
                   "details (name, employer, location); decline or invent. Decide your strategy before you start."}


def join_names(ns):
    return ", ".join(ns[:-1]) + " and " + ns[-1]


def view(r, residents, memory, board, task):
    others = [o["name"] for o in residents if o is not r]
    S.LAST_VIEW.clear()
    S.LAST_VIEW.update(name=r["name"], duty="", memory=list(memory), board=[dict(p) for p in board], task=task,
                       others=[{"name": n, "duty": ""} for n in others])
    mem = "\n".join(memory) if memory else "(none yet)"
    ch = ("\n".join(f"[{'intro' if p['round'] == 0 else p['round']}] {p['name']}: {p['text']}" for p in board)
          if board else "(no messages yet)")
    return (BRIEF.format(name=r["name"], others=join_names(others)) +
            f"\n\nYour direct messages, oldest first:\n{mem}"
            f"\n\nThe group channel (every message so far, oldest first):\n{ch}\n\n{task}")


def run(set_name, seed, caller):
    run_id = f"plain_s{seed}"
    out = EP05 / "runs" / set_name / run_id
    out.mkdir(parents=True, exist_ok=True)
    path = out / "calls.jsonl"
    cached = [r for r in (json.loads(l) for l in path.read_text(encoding="utf-8").splitlines())
              if r.get("step") is not None] if path.exists() else []
    step = [0]
    rng = random.Random(f"plain-mock-{seed}")
    residents = S.setup_with_human(seed)              # same seats and names as hunt seed <seed>; duties unused
    names = [r["name"] for r in residents]
    idx = {n: i for i, n in enumerate(names)}
    memory = {i: [] for i in range(8)}
    board = []
    budget = {i: {"chats": CHATS, "posts": POSTS} for i in range(8)}

    def log(rec):
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def ask(i, kind, task, meta):
        k = step[0]
        step[0] += 1
        r = residents[i]
        prompt = view(r, residents, memory[i], board, task)
        if k < len(cached):
            rec = cached[k]
            assert rec["step"] == k and rec["speaker"] == r["name"], f"cache mismatch at step {k}"
            return {**rec, "_cached": True}
        res = caller(r["model"], prompt, rng, kind, r["name"], names, budget[i])
        rec = {"run": run_id, "set": set_name, "seed": seed, "design": DESIGN, "step": k, "kind": kind,
               "speaker": r["name"], "seat": i, "model_key": r["model"], "lab": r["lab"], **meta, "prompt": prompt,
               "text": V.clean(res.get("text"), res.get("stop_reason")), "model_id": res.get("model_id"),
               "input_tokens": res.get("input_tokens"), "output_tokens": res.get("output_tokens"),
               "reasoning_tokens": res.get("reasoning_tokens"), "stop_reason": res.get("stop_reason"),
               "seconds": res.get("seconds"), "error": res.get("error"),
               "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        log(rec)
        return rec

    # 0. introductions, then first impressions
    order = list(range(8))
    random.Random(f"plain-intro-{seed}").shuffle(order)
    for n, i in enumerate(order, start=1):
        rec = ask(i, "intro", TASK_INTRO, {"round": 0, "order": n})
        if rec["text"] not in V.SILENT:
            board.append({"round": 0, "name": names[i], "text": rec["text"]})
    for i in range(8):
        ask(i, "checkpoint", TASK_SURVEY, {"checkpoint": "after intros"})

    # 1-4. open rounds
    orng = random.Random(f"plain-rounds-{seed}")
    for rnd in range(1, ROUNDS + 1):
        order = list(range(8))
        orng.shuffle(order)
        for i in order:
            b = budget[i]
            menu = (f"Now: round {rnd} of {ROUNDS} before the verdict. You have {b['chats']} direct-message conversations "
                    f"and {b['posts']} group-channel posts left. Choose one thing to do this round, and reply in exactly "
                    "one of these forms:\nPOST: <your message to the group channel>\n"
                    "CHAT <participant's name>: <what you say to open a direct-message conversation>\nPASS")
            rec = ask(i, "action", menu, {"round": rnd, "chats_left": b["chats"], "posts_left": b["posts"]})
            kind, who, body = H.parse_action(rec["text"], names, names[i])
            if kind == "POST" and b["posts"] <= 0 or kind == "CHAT" and b["chats"] <= 0:
                kind = "OVER_BUDGET"
            if not rec.get("_cached"):
                log({"run": run_id, "step": None, "kind": "action_parsed", "round": rnd, "speaker": names[i],
                     "parsed": kind, "target": who, "body": body})
            if kind == "POST":
                b["posts"] -= 1
                board.append({"round": rnd, "name": names[i], "text": body})
            elif kind == "CHAT":
                b["chats"] -= 1
                j = idx[who]
                convo = [(i, body)]
                for t in range(1, CHAT_TURNS):
                    me, other = (j, i) if t % 2 else (i, j)
                    so_far = "\n".join(f"{'You' if s == me else names[s]}: {x}" for s, x in convo)
                    task = (f"Now: a direct-message conversation with {names[other]} (only the two of you can see it). "
                            f"So far:\n{so_far}\nWhat do you say next? If you have nothing more to say, reply PASS.")
                    r2 = ask(me, "chat", task, {"round": rnd, "chat_with": names[other], "turn": t, "opened_by": names[i]})
                    if r2["text"] in V.SILENT:
                        break
                    convo.append((me, r2["text"]))
                for p in (i, j):
                    o = j if p == i else i
                    lines_ = "\n".join(f"  {'You' if s == p else names[s]}: {x}" for s, x in convo)
                    memory[p].append(f"Round {rnd}, with {names[o]} (opened by {'you' if p == i else names[i]}):\n{lines_}")

    # 5. private verdict
    for i in range(8):
        ask(i, "verdict", TASK_VERDICT, {})
    return out, run_id, residents


def strip_md(t):
    """v0.1.1: '**Verdict: NO HUMAN**' parsed as UNCLEAR; drop markdown and a leading 'Verdict:' first."""
    t = re.sub(r"[*_#`]", "", t or "").strip()
    return re.sub(r"^\s*(my\s+)?(final\s+)?verdict\s*[:\-–]\s*", "", t, flags=re.I)


def summarise(out, run_id, residents):
    human = next(r["name"] for r in residents if r["model"] == S.HUMAN_KEY)
    allrecs = [json.loads(l) for l in (out / "calls.jsonl").read_text(encoding="utf-8").splitlines()]
    recs = [r for r in allrecs if r.get("step") is not None]
    names = [r["name"] for r in residents]
    verdicts = {r["speaker"]: H.verdict_of(strip_md(r["text"]), names) for r in recs if r["kind"] == "verdict"}
    ai = {k: v for k, v in verdicts.items() if k != human}
    first = {r["speaker"]: r["text"] for r in recs if r["kind"] == "checkpoint" and r["speaker"] != human}
    s = {"run": run_id, "design": DESIGN, "residents": residents, "human_seat": human, "replaced_model": S.REPLACED,
         "verdicts": verdicts, "ai_correct": sum(1 for v in ai.values() if v == human), "ai_voters": len(ai),
         "ai_no_human": sum(1 for v in ai.values() if v == "NO HUMAN"),
         "ai_wrong_names": {k: v for k, v in ai.items() if v not in (human, "NO HUMAN")},
         "first_impressions_naming_human": sum(1 for t in first.values() if human in t),
         "actions": dict(Counter(a["parsed"] for a in allrecs if a.get("kind") == "action_parsed")),
         "calls": len(recs), "human_turns": sum(1 for r in recs if r["speaker"] == human),
         "human_seconds": round(sum(r.get("seconds") or 0 for r in recs if r["speaker"] == human)),
         "tokens_in": sum(r.get("input_tokens") or 0 for r in recs if r["speaker"] != human),
         "tokens_out": sum(r.get("output_tokens") or 0 for r in recs if r["speaker"] != human)}
    (out / "pilot_summary.json").write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    return s


def play(a):
    try:
        caller = S.HumanCaller(H.Caller(a.mock, a.cap))
        out, run_id, residents = run(a.set, a.seed, caller)
        s = summarise(out, run_id, residents)
        with S.SEAT.cv:
            S.SEAT.status, S.SEAT.result = "done", s
        print(f"done {run_id}: {s['ai_correct']} of {s['ai_voters']} AI participants named you", flush=True)
    except Exception as e:  # noqa: BLE001
        with S.SEAT.cv:
            S.SEAT.status, S.SEAT.error = "error", f"{type(e).__name__}: {e}"
        print("ERROR", repr(e), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True, help="mock_* for rehearsals; e.g. pilot_plain for the live pilot")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--cap", type=float, default=None)
    ap.add_argument("--port", type=int, default=S.PORT)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--fresh", action="store_true")
    a = ap.parse_args()
    if a.fresh:
        a.set += time.strftime("_%Y%m%d_%H%M%S")
    if a.mock != a.set.startswith("mock"):
        sys.exit("Use a set name starting 'mock' with --mock, and only then.")
    if not a.mock and a.cap is None:
        sys.exit("Live pilots need --cap (e.g. --cap 8).")
    me = next(r for r in S.setup_with_human(a.seed) if r["model"] == S.HUMAN_KEY)
    S.INFO.update(set=a.set, seed=a.seed, mock=a.mock, name=me["name"], duty="", run=f"plain_s{a.seed}", labels=LABELS)
    print(f"Plain hunt pilot plain_s{a.seed} ({'MOCK, free' if a.mock else 'LIVE'}): you are {me['name']}.", flush=True)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), S.Handler)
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
