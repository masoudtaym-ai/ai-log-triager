# ai-log-triager
Local-LLM log triager: filters log lines, asks a local model to flag suspicious activity, and documents what the model gets right and wrong.

**Why:** first-year cybersecurity student learning how AI assists SOC triage.

**Status:** Day 1: hello world — local LLM API call working

### Day 2: first log triage test
- **Test:** fake SSH log — 6 failed root logins from 10.0.0.5 in 13 seconds,
  then 1 successful `deploy` login from 10.0.0.9.
- **Model:** qwen4-35b (local, via Strata), prompt: "You are a SOC analyst..."
- **Result:** The model correctly identified the repeated failures, noted the
  deploy login was likely unrelated (different IP + account), flagged internal
  RFC1918 addressing, and suggested follow-up grep/journalctl commands.

### Failures and fixes along the way
- **FileNotFoundError despite the file existing:** `open("test.log")` resolves
  against the working directory, not the script's folder. Fix: switched to
  `pathlib` — `Path(__file__).parent.joinpath("test.log")` anchors the path
  to the script itself.

### What I learned
- Relative paths resolve against the process's working directory, not the
  code's location.
- The model's uncertainty ("probably unrelated") was more trustworthy than
  a confident wrong answer would have been; evaluating AI output matters
