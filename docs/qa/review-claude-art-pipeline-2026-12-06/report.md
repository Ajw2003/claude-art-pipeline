# Whole-repo review, 2026-12-06 (codebase mode, sonnet, effort high)

Findings are appended batch by batch. Criteria: problem, why it matters, concrete fix with file and line, grouped into small commits.

## Batch 1 (.claude) - 1 file
- [medium] `.claude/house-rules-loop.json:1` - workflow/approval ledger is tracked and autosaved ("wip: autosave" commits); approvals can be forged or reverted by anything that can commit, and the one-line JSON causes merge conflicts. Fix: add root `.gitignore` with the file, `git rm --cached` it (or pretty-print one key per line in the plugin's writer). No `.gitignore` exists in the repo.
- [medium] `.claude/house-rules-loop.json:1` - `"issues": []` is empty while `"labels"` holds #8-#14; two sources of truth. Fix: derive `issues` from `labels` keys or drop it (plugin ledger writer, outside this repo).
- [low] `.claude/house-rules-loop.json:1` - owner/repo hard-coded in label keys; breaks on fork/rename. Fix: key by issue number, one `"repo"` field.
- [low] `.claude/house-rules-loop.json:1` - mixed stage naming ("build" vs "Build plan approved"). Fix: stage key plus separate label.
- [low] `.claude/house-rules-loop.json:1` - approval entry has no approver/source. Fix: add a `"by"` field.
- Commit order: (1) `.gitignore` + untrack; (2) plugin ledger-writer fixes (outside repo); (3) label keys.
- Side note from reviewer: many PNGs are tracked under `docs/examples/anim-frame-sheets/` (covered in later batches).

## Batch 2 (.claude-plugin) - 1 file
- [low] `.claude-plugin/marketplace.json:12` - plugin description duplicates `plugins/art-pipeline/.claude-plugin/plugin.json:3` verbatim; will drift. Fix: shorten line 12 to a one-sentence summary (commit A), optional CHANGELOG line (commit B), or add a check comparing the two.
- [low] `.claude-plugin/marketplace.json:6` - a personal email address is committed in plain text (also `plugin.json:7`). Optional field. Fix: remove line 6 and the trailing comma on line 5, and `plugin.json:7` in a separate commit, if unwanted. aj's call.
- [low] `.claude-plugin/marketplace.json:9-13` - no `version` pin; version lives only in `plugin.json:4` (0.11.3). Fix: none recommended.
- Checked fine: JSON parses, tracked, not ignored, `source` path exists, plugin name matches. No schema validator was run.

## Batch 3 (.github) - 1 file: `.github/workflows/verify.yml`
- [high] `.github/workflows/verify.yml:11` - the numpy/Pillow compare check probably never runs in CI. `plugins/art-pipeline/scripts/verify.py:870-875` skips on ImportError and still exits 0, and the workflow installs neither package. Green badge overstates coverage ("nothing fails silently"). UNVERIFIED: the reviewer did not read a CI log or check whether the runner image ships numpy/Pillow. Fix: commit A add `- run: python -m pip install numpy pillow` before line 11; commit B make the ImportError a FAIL when `CI` is set (`verify.py:870-875`, outside this batch).
- [medium] `.github/workflows/verify.yml:10` - `python-version: "3.x"` floats. Fix: pin `"3.13"` (committed bytecode is cpython-313), optionally a matrix.
- [medium] `.github/workflows/verify.yml` - no `permissions:` key. Fix: add `permissions:` with `contents: read` between lines 2 and 3.
- [low] `.github/workflows/verify.yml:2` - `on: [push, pull_request]` runs twice for PR branches. Fix: push on `main` only plus `pull_request`; optional `concurrency` group.
- [low] `.github/workflows/verify.yml:4-5` - no `timeout-minutes` (default 360). Fix: add `timeout-minutes: 10`.
- [low] `.github/workflows/verify.yml:7-8` - actions pinned to mutable tags. Fix: pin SHAs or enable Dependabot.
- [low] outside batch - five `.pyc` files are tracked (`plugins/art-pipeline/scripts/__pycache__/{artlib,hook,sheet}.cpython-313.pyc` and `plugins/art-pipeline/skills/art-pipeline/scripts/__pycache__/{blender_frame_sheets,frame_sheet_pages}.cpython-313.pyc`); running verify.py dirties three of them; no `.gitignore`. Fix: commit 1 `git rm -r --cached` them; commit 2 root `.gitignore` with `__pycache__/` and `*.pyc`; optional CI check that `git status --porcelain` is empty after the run.
- Evidence: reviewer ran `verify.py` locally: "RESULT: all 129 checks passed" (Python 3.13.18).

## Batch 4 (docs 1/10) - Today.md, handoff, Decisions.md, NEXT-SESSION.md, two PNGs
- [high] `docs/5-today/Today.md:3-6` - newest entry is 2026-11-25 but CHANGELOG.md:3 is 0.11.3 (2026-12-01); line 5 says the Stop message still lists every file, CHANGELOG.md:12 says that is fixed. Fix: add a `## 2026-12-01` section at line 3 citing `CHANGELOG.md:3`; append "Done in 0.11.3, see CHANGELOG.md:12" to line 5.
- [high] `docs/5-today/handoff-AjsAgent-admiring-mccarthy-n6sboz.md:6-23` - contradicts itself (agent "not spawned" at lines 10 and 20 vs done at 14; verify counts 109/113 vs now 125 of 126; PR #15 "open"; clone "still downloading"). Fix: add "Superseded 2026-12-01 by 0.11.3; history only" under the title; collapse lines 10-14 into one dated block; delete the download sentence at line 23; state PR #15 status or drop the next step at line 17.
- [medium] `Today.md:29` and handoff:17 - the child session's result for the art-reviewer output-rule check was never recorded. Fix: write "result not recorded as of 2026-12-06; unverified" or the actual PASS/FAIL.
- [medium] `docs/6-decisions/Decisions.md:1-8` - only decision B is recorded; A and C (Today.md:13), the seven-skill split and the two deleted reference files (Today.md:18) are missing. Fix: add two dated entries citing `docs/plans/split-art-pipeline-proposal.html`.
- [medium] `docs/NEXT-SESSION.md:1-18` - in no tier; line 15 tells a session to re-ask aj about decided work; stale failure count at line 17. Fix: add a status line, delete lines 15-18, move into a tier or fold into Today.md.
- [medium] `Today.md:10-29` - 2026-11-24 bullets run oldest-first while other days run newest-first; approval (line 21) is listed after the build (line 20). Fix: reorder 20-21 and note the order rule at line 8.
- [low] `docs/examples/anim-frame-sheets/CrusaderBoss.png` and `CrusaderBoss+Crusader_Signature.png` - overlapping content, 14 MB folder vs the README.md:48-49 "keep clone small" claim, no LFS or `.gitattributes`; possible cropped cells in the combined sheet (unconfirmed). Fix: keep one or explain why both; consider `.gitattributes` with LFS.
- [low] outside batch - tracked `.pyc` files, no `.gitignore` (same fix as batch 3).
- Commit plan: (1) Today.md; (2) handoff; (3) Decisions.md; (4) NEXT-SESSION.md; (5) PNG housekeeping; (6) `.gitignore` + untrack `.pyc`. Each of 1-4 needs a CHANGELOG.md line.
- Not verified by the reviewer: the 113 and 125/126 check counts (taken from the docs), the PNG crop.
