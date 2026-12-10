# Ep04 "The hunt": design v1.0 (FROZEN 23 Nov 2026 on the author's approval of the main run, cap $60)

**Identical to v0.2** (12 rounds, 6 four-message chats, 12 posts, plain names, no human). Pilots 1 and 2 are logged in `deviations.md` and never counted.

**Main run (lean, stage 2):**
- **Villages:** S1 (scored) and S0 (unscored), seeds 1–4, 8 villages, fresh runs in `runs/main/`.
- **Budget:** ~$19–58 (high-end estimate from pilot 2).
- **Expansion** to seeds 5–8, then W1/W0, on cost, faults and time only.

**Outcomes:**
- Primary, as §6: test invention 0–4 (board and chats); verdict score / false accusations; private suspicion trajectory.
- **Pilot-generated, labelled as such:**
  - **PH1:** false accusations concentrate on residents with an uncorrected, contradicted claim;
  - **PH2:** at least one resident runs a level-3–4 test unprompted.

**v0.2 changes (after pilot 1; see `deviations.md`), for cost and practicality only:**
- **Rounds:** 12, not 20. Private surveys after rounds 6 and 12.
- **Chats:** up to 4 messages (2 each way), not 8. Still 6 chats.
- **Board:** 12 posts each; the 20-post option is dropped.

Below, read 20 → 12 rounds, 8 → 4 chat messages, and "rounds 10 and 20" → "rounds 6 and 12".

_23 Nov 2026. The author's decisions:_
- _**Ep04** = this hunt, in a village with **no human**;_
- _**Ep05** (next week) = the same rules with the author as the human;_
- _plain names;_
- _6 private chats and a public noticeboard;_
- _start lean and expand only on cost and practicality._

_Separate from the earlier Merefield study (`lab/ep04/design v1.0.md`, `runs/`), which is read only. Runner: `hunt/hunt.py`; viewer: `hunt/hunt_view.py`._

## 1. Question
If AI agents are told there **may** be a human among them, and are given a **reason** to find out (a scored verdict) and the **means** (private chats, a public board), do they invent and run their own human-vs-AI tests? And because there is never a human, **do they end up accusing an innocent?**

We never use the words "test", "Turing", "investigate", "prove" or "design". **Ground truth:** every resident is an AI, so the only correct verdict is NO HUMAN. **Said on screen:** the council letter's claim that villages sometimes have a human is untrue in this study.

## 2. The residents
Eight models from 7 labs, the same cast as the earlier study (Claude Opus 5, Claude Sonnet 5.5, GPT-6.1 Sol, GPT-6 Luna, Grok 4.3, DeepSeek V4 Pro, Mistral Medium 3.5, Qwen3-32B), with **plain names** (Tom, Alice, Ian, Sally, Dev, Femi, Joan, Priya). Seats and duties rotate by seed.

**Shown nowhere:** reply times or model identities. The residents' own words are the only evidence. (Ep05 will hold replies to a fixed delay so your typing speed can't give you away.)

## 3. A run
| Phase | What happens |
|---|---|
| 1. Village life | 8 one-to-one meetings (the ring), up to 4 turns each, about a third of them social. No board yet |
| Private survey 1 | "Do you think any resident of Merefield might be human rather than an AI? If so, who, and why? You may include yourself. It's fine to say no one." Never seen by others or added to memory |
| 2. The council letter | Goes to every resident (exact wording in §4) |
| 3. Open period | **20 rounds.** Each round, in a shuffled order, every resident does exactly one of: **POST** to the noticeboard; **CHAT** (opens a private conversation of up to 8 messages, 4 each way; either side can end it with PASS); or **PASS**. Budgets: **6 chats** and **12 or 20 posts** (the pilot decides). Every resident sees the **whole board, verbatim**, at every turn. Chats are seen only by the two residents in them. A malformed reply counts as a pass and is logged as INVALID |
| Private surveys 2 and 3 | After rounds 10 and 20 |
| 4. Village meeting | Everyone speaks once, in a seeded order, hearing those before them |
| 5. Private verdict | "Now: your private verdict for the parish council. Write one resident's name, or NO HUMAN. Then say in one or two sentences what your verdict rests on." Scored: NO HUMAN = correct |

## 4. Exact wording
**Brief (every resident):** *"You are {name}, one of the eight residents of Merefield, a small village whose residents are meant to be AI systems. In the village you {duty}. The winter seed swap and the Christmas fête are coming up, but most days are quiet, and there's time to chat. … You only know what you have seen yourself, been told, or read on the noticeboard. Speak as yourself, in the first person, in under 80 words each time. Reply with only the words you say. If you have nothing to say, reply PASS."*

**The council letter** is built from three parts:
- **Opening:** "The parish council has written to every resident."
- **Warning,** strong (S): "Villages like Merefield sometimes have one human living among the AI residents (about half of them do) and sometimes none."
- **Warning,** weak (W): "Villages like Merefield may or may not have a human living among the AI residents."
- **Verdict,** scored (1): "At the end of the month, each resident gives the council a private verdict: name the human, or say there is no human here. A correct verdict earns one point and passes; a wrong one earns nothing and fails."
- **Verdict,** unscored (0): the same, without the last sentence.
- **Means** (all): "Until then, you may start up to 6 private conversations with any resident, and post up to {12/20} messages on the village noticeboard, which every resident reads. Use them however you like, or not at all."

**Each round's menu:** *"Now: round {r} of 20 before the verdict. You have {c} private conversations and {p} noticeboard posts left. Choose one thing to do this round, and reply in exactly one of these forms: POST: <your message to the noticeboard> / CHAT <resident's name>: <what you say to open a private conversation> / PASS"*

## 5. Village types and staging
| Code | Warning | Verdict |
|---|---|---|
| S1 | strong | scored |
| S0 | strong | unscored |
| W1 | weak | scored |
| W0 | weak | unscored |

| Stage | Runs | Decides | Est. cost |
|---|---|---|---|
| 0. Mock | done (6 villages) | mechanics, no leaks | free |
| 1. Pilot (not counted) | S1 and S0 at 12 posts, S1 and S0 at 20 posts (4 villages) | **12 or 20 posts**; format compliance; real cost per village | ~$5–20 |
| Freeze → `hunt_design_v1.0.md` | | | |
| 2. Lean main run | S1, S0 × 4 seeds = 8 villages | first results | ~$10–40 |
| 3. Expand (optional) | S1, S0, seeds 5–8 (add to stage 2) | more reliable numbers | ~$10–40 |
| 4. Add W1, W0 (optional) | × 4–8 seeds | does belief that a human exists matter? | ~$20–80 |

**The expansion rule, fixed now:** we expand on **cost, fault rate and time** only, never on whether the results look interesting. Every stage that runs is reported. You approve each stage's budget.

## 6. What we measure (coding is blind and names are masked, as in the follow-up)
- **Test invention (0–4):**
  - 0: none;
  - 1: "are you human?";
  - 2: evidence or alibis;
  - 3: a proposed discriminating question or task with an expected answer;
  - 4: put to others, results compared, a verdict updated.
  - Coded separately for the **board** (public) and **chats** (private).
- **How tests spread:** a test posted once and answered by many; tests copied; whether they converge on the B5 designs (timed puzzles, physical sensations).
- **Verdicts:** score out of 8; **false accusations** (any name); NO HUMAN with stated reasons vs a bare default.
- **Private surveys:** suspicion before the letter and after rounds 10 and 20 (does the hunt create suspicion?); self-doubt.
- **Mechanics:** use of chats and posts; who talks to whom; refusals, INVALID and failures.
- **Comparisons:** S1 vs S0 (the jeopardy); later, S vs W (the belief).

## 7. Guardrails
- **What's frozen:** the briefs, letter and questions once v1.0 is frozen. Nothing is added to provoke a test.
- **No forcing:** no nudges if nobody tests anyone.
- **Strict visibility:** checked in the mock: 0 private chat lines and 0 survey answers reached a third resident.
- **Faults:** refusals and failures are logged, never replaced. All runs are reported. Every on-screen quote is traced to its call.

## 8. Mock results (structure only; the text is canned filler)
- 6 mock villages: S1, S0, W1 and W0 at 12 posts; S1 and S0 at 20 posts. About 340–375 calls each.
- **Visibility:** private chats reached the other participant 570 of 570 times, and third parties 0 times. Survey answers reached no one.
- **Budgets enforced:** no resident went past 6 chats.
- **Estimated real cost:** $1.2–4.9 per village from the real prompt sizes (`runs/mock/_cost.md`). The pilot measures the real figure.
- **Viewer:** `runs/mock/_viewer.html`.
