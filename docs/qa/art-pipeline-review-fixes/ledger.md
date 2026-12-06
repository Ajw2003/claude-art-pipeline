# Design review loop: deviations and parked decisions

Every change from the approved build plan, and every question parked instead of asked. Each row says what the plan said, what was done, why, and how to undo it. aj reviews this on the QA page.

## Choices

| # | Step | Choice made | Assumption | Why | How to undo |
|---|---|---|---|---|---|
| K1 | 3 | protect the switch file from agent writes only; keep reading the repo-level switch | aj's typed 'unattended on' still writes the repo-level file through house-rules, so removing that read would break the documented per-folder switch | closes the agent self-disable hole without changing behaviour for typed switches | drop the SETTINGS and BASH_GUARDED additions in hook.py |
| K2 | 4 | hook timeouts: doc check 20 s, Stop 90 s, SessionStart 30 s | the audit asked to time a large repo first; none is available here, so longer timeouts only delay a failure | the in-code timeout now fires before the host kills the hook | revert hooks.json and DOC_TIMEOUT |

## Deviations

| # | Step | The plan said | What was done | Why | How to undo |
|---|---|---|---|---|---|

## Parked decisions

| # | Step | Question | Default taken for now | What it affects | How to answer |
|---|---|---|---|---|---|
