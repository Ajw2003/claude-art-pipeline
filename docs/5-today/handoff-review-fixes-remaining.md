# Handoff: the review fixes that are still open

Written 2026-12-06 for the next session. Everything built so far is in the pull request from `ajsagent/affectionate-edison-ox0mbq` into `AjsAgent/standalone` (this repo has no `main`; `AjsAgent/standalone` is its default branch). Start a new branch from that pull request's branch, or from `AjsAgent/standalone` once it has merged.

## Where things stand

- The source is the whole-repo review in `docs/qa/review-claude-art-pipeline-2026-12-06/report.md`, with each reviewer's findings in `parts/batch-NN.md`. A finding is written `batch N, finding M`.
- Done: every high and medium finding that could be built and tested without Blender, Unity or Windows. `python3 plugins/art-pipeline/scripts/verify.py` passes 165 of 165 checks on Linux. The per-fix log is at the end of `handoff-ajsagent-affectionate-edison-ox0mbq.md`, and each fix has a line in `CHANGELOG.md`.
- Run `verify.py` in the background or with a timeout of 55 s or less; it takes about 40 s.
- Before any change, read `plugins/art-pipeline/scripts/hook.py` and `artlib.py`. Add a check to `verify.py` for each fix, then update `CHANGELOG.md`, `docs/5-today/Today.md` and a line in the older handoff.

## Not tested, and why

These were edited and syntax-checked only. Open each with Blender (4.2 to 4.5) or Unity (6, with the Unity CLI) and run it once before trusting it:

- `skills/angle-review-sheets/scripts/angle_sheets.py`: partial `--only` runs that merge with the existing index, clip-name file safety, the rig and armature checks, the font fallback, the frame rate, and the fix for yaw leaking from one clip file into the next.
- `skills/frame-sheet-compare/scripts/blender_frame_sheets.py`: the `--steps` checks, removing same-named takes before loading the clip file, removing lights and cameras from the model file, the missing-probe-bone message, the camera fingerprint.
- `skills/frame-sheet-compare/scripts/unity_frame_sheets.cs` and `.sh`: invariant-culture numbers, the no-entries and no-clips failures, the camera fingerprint line, input validation.
- `skills/model-build/scripts/render_views.py` and `setup_bpy.sh`: the private virtual environment, the pinned `bpy>=5.1,<5.4`, positive-number options.
- Windows: CRLF and `/dev/tty` behaviour are only simulated. The CI workflow in `.github/workflows/verify.yml` runs Ubuntu only.

## Still open

Items for you to build:

1. `verify.py` sections catch their own errors (batch 16, finding 22): wrap each section so one unexpected output reports a failed check and the run continues. Also batch 16, finding 25: UTF-8 `rd` and `wr` helpers instead of bare `open()`, the "Stdlib only" docstring (numpy and Pillow are imported), and rename `spec()` at about line 330, which shadows the module-level `spec`.
2. Stale rest-pose JSON (batch 21): the rest-pose gate should refuse a `<name>_rest.json` older than the clip file it covers.
3. MCP-tool matcher (batch 14): `hooks.json` matches only Bash, PowerShell and the file-edit tools, so an MCP tool that writes art is not checked. Today there is a README note only. Decide whether to add a matcher.
4. `.gitattributes` for approval folders (batch 15, finding 3a): a `docs/art/approvals/*.json text eol=lf` line. Hashing already ignores line endings, so this is tidiness; it would go in the README as a recommendation for projects that install the plugin.
5. Batch 15, finding 24 (housekeeping) and the low findings of batches 6 to 10: probe sampling, `+` in file names, the carry-row crop cause, and regenerating the four example JSON files after the next real Blender and Unity run.
6. `docs/5-today/Today.md` ordering and the tracked `.claude/house-rules-loop.json` ledger (should it be tracked?).
7. Batch 19, finding 11: the review says `model-build/SKILL.md` describes a forge and validator the plugin does not ship; check the wording against the code once more.

Decisions for aj, not for a session to make:

- Which LICENSE to use (there is none).
- `marketplace.json`: the duplicated description and the contact email.
- Whether to add a `windows-latest` job to CI.

## Things to know

- The autosave hook commits `wip: autosave` snapshots and once re-added three `.pyc` files; `.gitignore` covers `__pycache__/`. If `git ls-files | grep pyc` prints anything, run `git update-index --force-remove` on those paths.
- A PreToolUse hook refuses commands with no `timeout`, `git rm`, `rm -r` and any command that names the typed switch file `.claude/house-rules-mode.json`. Use `git update-index --force-remove` to untrack files.
- Ledger decisions for this work are in `docs/qa/art-pipeline-review-fixes/ledger.md`.
