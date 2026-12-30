# ai-log-triager

Local-LLM log triager: reads a log file, sends the contents to a local model
(via an OpenAI-compatible API), and asks it to flag suspicious activity —
while documenting what the model gets right and wrong.

**Why:** first-year cybersecurity student learning how AI assists SOC triage.
**Status:** Day 2 — first triage test complete, output preserved.

## How it works

1. Reads a log file using `pathlib` (anchored to the script's own location,
   so it works regardless of the working directory).
2. Sends the log contents to a local model served by Strata at
   `http://127.0.0.1:47831/v1` (OpenAI-compatible API, no cloud, no API key).
3. Prompt: "You are a SOC analyst. Summarize what happened in these logs and
   flag anything suspicious."
4. Prints the model's analysis.

**Constraints discovered:** the local GPU serves one client at a time — the
triager and any chat interface take turns using the model (HTTP 409 if
both try simultaneously). This mirrors capacity planning in production.

## Files

- `triage.py` — the triager script
- `test.log` — sample SSH log used for testing
- `results/` — preserved model outputs from each test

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

## What I've learned so far

- Relative paths resolve against the process's working directory, not the
  code's location — verify with `os.getcwd()` before blaming the file.
- Local model serving has hard VRAM constraints; clients take turns.
- The model's uncertainty ("probably unrelated") was more trustworthy than
  a confident wrong answer would have been — evaluating AI output matters
  more than trusting it.
- Push rejected? `git pull --rebase`, resolve, push again. (First rep done.)

## Planned next steps

- Filter log lines before sending (handle larger logs).
- Chunk long inputs and report token usage (`resp.usage`).
- Prompt-injection experiment (OWASP LLM Top 10).
- Accept the log file as a command-line argument (`sys.argv`).
