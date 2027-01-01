# ai-log-triager

Local-LLM log triager: reads a log file, sends the contents to a local model
(via an OpenAI-compatible API), and asks it to flag suspicious activity —
while documenting what the model gets right and wrong.

**Why:** first-year cybersecurity student learning how AI assists SOC triage.
**Status:** Day 3 — prompt structure hardened (system/user split), dependencies documented.

## How it works

1. Reads a log file using `pathlib` (anchored to the script's own location,
   so it works regardless of the working directory).
2. Sends the log contents to a local model served by Strata at
   `http://127.0.0.1:47831/v1` (OpenAI-compatible API, no cloud, no API key).
3. Prompt structure: a `system` message defines the analyst role, and the
   log data goes in an untrusted `user` message — separating instructions
   from data, which matters for prompt-injection resistance.
4. Prints the model's analysis.

## Run it

1. Install dependencies: `pip install -r requirements.txt`
2. Have a local OpenAI-compatible model server running (tested with Strata
   at http://127.0.0.1:47831/v1).
3. `python triage.py`

## Files

- `triage.py` — the triager script
- `test.log` — sample SSH log used for testing
- `results/` — preserved model outputs from each test
- `requirements.txt` — what is required to run

## Progress log

### Day 1 — hello world
- First API call against the local Strata endpoint with qwen4-35b. Working.
- Debugged: package installed into the wrong Python interpreter
  (fixed with `<python-path> -m pip install openai`), and an HTTP 409
  conflict caused by another client holding the model slot.

### Day 2 — first log triage test
- **Test:** fake SSH log — 6 failed root logins from 10.0.0.5 in 13 seconds,
  then 1 successful `deploy` login from 10.0.0.9.
- **Result:** the model correctly identified the repeated failures, judged
  the deploy login likely unrelated (different IP + account), flagged
  internal RFC1918 addressing, and suggested follow-up grep/journalctl
  commands. Full output preserved in `results/day2-triage-output.md`.
- **Failure fixed:** `FileNotFoundError` despite the file existing —
  `open("test.log")` resolves against the working directory, not the
  script's folder. Fixed by switching to `pathlib`:
  `Path(__file__).parent.joinpath("test.log").read_text()`.

### Day 3 — prompt structure hardening
- Split the single user message into a `system` instruction and an
  untrusted `user` data message — the standard pattern for separating
  instructions from data, which matters for prompt-injection resistance.
- Added `requirements.txt` and run instructions so the project can be
  reproduced by someone else.
- **Failure fixed:** during a `git pull --rebase`, a staged edit to
  `triage.py` was dropped from the committed history while the working-tree
  edit survived. Lesson: after any rebase or conflict resolution, run
  `git status` and `git diff --staged` before concluding work is lost —
  "up to date with origin" + "changes to be committed" means edits are
  waiting, not gone.

## What I've learned so far

- Relative paths resolve against the process's working directory, not the
  code's location — verify with `os.getcwd()` before blaming the file.
- Local model serving has hard VRAM constraints; clients take turns.
- The model's uncertainty ("probably unrelated") was more trustworthy than
  a confident wrong answer would have been — evaluating AI output matters
  more than trusting it.
- Push rejected? `git pull --rebase`, resolve, push again.

## Planned next steps

- Filter log lines before sending (handle larger logs).
- Chunk long inputs and report token usage (`resp.usage`).
- Prompt-injection experiment (OWASP LLM Top 10).
- Accept the log file as a command-line argument (`sys.argv`).