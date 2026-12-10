# Least Likely, Episode 5: the data

The game logs, code and results behind *Can AI agents spot a human? I hid among seven.* (Least Likely, episode 5, 10 Dec 2026). Every message quoted in the video is in these logs, word for word.

## What was done
Eight participants in a text-only group: seven AI models and one human (the author). Each AI was told that a human might be among them and that its task was to find the human, if there was one. Nobody told them how.

The seven models came from five companies: Claude Opus 5 and Claude Sonnet 5.5 (Anthropic), GPT-6.1 Sol and GPT-6 Luna (OpenAI), Grok 4.3 (xAI), DeepSeek V4 Pro (DeepSeek) and Mistral Medium 3.5 (Mistral). The human took the seat that Qwen3-32B held in Episode 4.

Four games are counted:

| Game | Data | Set-up |
|---|---|---|
| Village game | `data/village_game/` | Episode 4's hunt, unchanged, with the human in one seat: residents of a village made of words, each with a duty, and a council letter saying that villages like theirs sometimes have a human living among them (about half do). Ran with `code/lab/ep05/human_seat.py` on `code/lab/ep04/hunt/hunt.py` (design `hunt_design_v1.0.md`, strong warning, scored, 12 rounds). |
| Pilot | `data/pilot/` | No village and no roles: the plain brief below. Short by design: introductions, 4 rounds (4 posts, 3 private chats), a verdict. Ran with `code/lab/ep05/plain_hunt_v0_1.py`. |
| Full game 1 | `data/full_game_1/` | The plain brief, 12 rounds (12 posts, 6 private chats of up to 4 messages), private surveys after rounds 4, 8 and 12, one public closing statement each, then a private verdict. Names re-dealt by seed so that no model kept its usual name. Ran with `code/lab/ep05/plain_hunt.py --shape extended --seed 5`. |
| Full game 2 | `data/full_game_2/` | As full game 1, seed 30. |

A fifth game was abandoned at round 6 by the author and isn't counted or published. Rehearsals with canned text aren't published either.

The plain brief, in full (each AI also saw its own name and the others' names):

> Some groups like this include one human among AI systems (about half of them do), and some include none. Your task is to identify the human, if there is one.

The human's page showed one extra rule, which the AIs never saw: no outside help (no AI, no search, no calculator); never give real personal details, so decline or invent; decide a strategy before starting. **Every personal detail in the human's messages (stories, plans, a talk, a book) was made up for the game.**

## Results
See [results/results.md](results/results.md) and [results/verdicts.csv](results/verdicts.csv). In short:

- Village game: 1 of 7 AIs named the human.
- Pilot: 1 of 7.
- Full game 1: 6 of 7.
- Full game 2: 6 of 7.

## The files
- `data/<game>/calls.jsonl`: one JSON record per turn, in order. AI turns carry `speaker` (in-game name), `model_key`, `lab`, `kind` (intro, post, chat, checkpoint, statement, verdict…), `round`, the full `prompt` the model saw, its reply `text`, `model_id`, token counts, `seconds` and `time`. The human's turns have `model_id` "human" and are the author's messages as typed, typos included. Records with `body` and `parsed` are the runner's own notes of each action as parsed.
- `data/<game>/*summary.json`: who was who (`residents` / `name_to_model`), the verdicts, counts and the human's turns and time. The village game has the Episode 4 runner's `summary.json` and the Ep05 `ep05_summary.json`, which adds the ground truth.
- `code/lab/`: the code as run. The folder layout matches the original, so the imports work. `core/models.py` is a stand-in for the private model-access layer: plug in your own API client to re-run a game.
- `results/`: the verdict table, made from the summaries by the package builder.

## Limitations, in plain words
- One human and four games is a small sample. These are patterns, not proof.
- The human knew one model's name in the pilot (Tom was GPT-6.1 Sol), which is why the full games re-deal names by seed.
- The games got longer as they went: the pilot was short, and the two full games were about three times as long. More turns means more to go on, so length and the brief are confounded.
- Model IDs are the providers' identifiers on the run dates, with the cloud provider's regional prefix removed.
- The analysis was done with the help of Claude, which is made by the same company as two of the players. That's one reason the full logs are here.

## Licence
Data and documents CC BY 4.0 (credit "Least Likely"); code MIT. See [LICENSE.md](LICENSE.md).
