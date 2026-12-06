# Handoff: building the whole-repo review fixes (branch ajsagent/affectionate-edison-ox0mbq)

## What the work is for

The whole-repo review on branch AjsAgent/focused-edison-2jh620 (report merged into this branch at `docs/qa/review-claude-art-pipeline-2026-12-06/report.md`) proposed fixes. The user asked to build them with the highest priority first.

## Where it stands

Four fixes are committed and pushed (the last two, the switch-file protection and the per-segment `git` guard, are in `hook.py`; `verify.py` passes 132 of 132). The first two: the session ledger survives `resume` and `compact` starts (`plugins/art-pipeline/scripts/hook.py`), and `approve.py grant` opens `/dev/tty` for read and write separately. `verify.py` passes 131 of 131 checks, including two new ones. `CHANGELOG.md` has a line for each.

## The next step

Follow the batch 15 commit plan in the report: realpath handling for symlinked paths (`hook.py` around the `rel.startswith("../")` early return), then CRLF-safe approval hashes (`artlib.py` sha and `human_granted`), then the git-failure announcement.

## What is unverified

- Anything needing Unity, Windows or a real CI run.
- Running `verify.py` regenerates tracked `.pyc` files, which are left uncommitted; a hook refused reverting them.
- The remaining review findings are code reading by the reviewers, not re-run here.

## Issue numbers

None opened.
