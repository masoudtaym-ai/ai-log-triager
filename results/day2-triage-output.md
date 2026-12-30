# Day 2 triage output — qwen4-35b via Strata (local)

Input: test.log (7 SSH lines — 6 failed root logins from 10.0.0.5, 1 deploy login from 10.0.0.9)

---

## Summary

A single internal host, **10.0.0.5**, attempted SSH password authentication as **root** six times between 09:00:01 and 09:00:14 (all failures). Roughly two minutes later, a *different* internal host, **10.0.0.9**, logged a successful password auth as **deploy**.

## Key finding: no evidence of compromise

The six failures are **not followed by an `Accepted password for root` line**. So this looks like a failed attempt — or at most, a log excerpt that stops before a success. The 09:02:11 `deploy` login is on a different source IP and a different account, so on this data it's most likely **unrelated** to the root attempts, not a successful follow-up.

## Flagged items

1. **Repetitive root auth attempts from one source (moderate).** Six attempts in 13 seconds from a single IP. The ~2–3 second cadence is fairly slow for a brute-force tool, so this is as consistent with a misconfigured automation job, a script with a stale password, or a human retrying a typo as with an attack. Don't treat it as confirmed malicious on this evidence alone.
2. **Root password login appears to be permitted.** Direct `root` password auth suggests `PermitRootLogin yes` (or `prohibit-password` isn't enforced against passwords). That's a hardening gap worth flagging regardless of intent.
3. **Both sources are internal RFC1918 addresses.** Internal-only traffic. If 10.0.0.5 is not a known admin/automation host, an internal host generating repeated failed auths is a classic lateral-movement or compromised-workstation indicator.
4. **Password auth succeeded for `deploy`.** Key-based auth is usually preferred; a password login means credentials were transmitted and are reusable. Also worth confirming `deploy` is a human or a CI service.

## What's missing from this log (needed before you can close it)

- **No `Accepted` line for root** — confirm whether one exists outside this excerpt. This is the single most important question.
- No `Connection closed by authenticating user`, `Disconnected`, or PAM lines — these tell you whether the client disconnected after failure (script) or kept retrying.
- No `sudo`/`su` entries — if root logged in successfully, you want to see what it did next.
- No identification of 10.0.0.5 or 10.0.0.9 (hostname, owner, whether it's a NAT/jump host that masks other sources).
- Only one hostname, one service, ~2 minutes of data. This sample is too small to characterize activity.

## Recommended next steps

```
# Did root ever succeed?
grep -E "Accepted|Failed" /var/log/auth.log | grep root
journalctl -u sshd --since "2024-01-10 08:30" --until "2024-01-10 10:00"

# Any other usernames targeted (username enumeration)?
grep "Failed password" /var/log/auth.log | awk '{print $(NF-5)}' | sort | uniq -c | sort -rn

# Identify the sources
host 10.0.0.5; host 10.0.0.9   # plus your DHCP/asset records

# Is the deploy login scheduled/expected?
Check CI config, cron, and whether 10.0.0.9 is a known build/jump host.
```

Then check for post-login activity (new users, added SSH keys in `authorized_keys`, cron additions, outbound connections) if any root or deploy session succeeded.

**Suggested initial severity: Low-to-Medium (informational unless root succeeded).** Escalate to Medium/High if root auth succeeded, if 10.0.0.5 is an unmanaged endpoint, or if other usernames appear in the wider log.