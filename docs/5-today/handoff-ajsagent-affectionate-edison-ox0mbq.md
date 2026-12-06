# Handoff: building the whole-repo review fixes (branch ajsagent/affectionate-edison-ox0mbq)

## What the work is for

The whole-repo review on branch AjsAgent/focused-edison-2jh620 (report merged into this branch at `docs/qa/review-claude-art-pipeline-2026-12-06/report.md`) proposed fixes. The user asked to build them with the highest priority first.

## Where it stands

Every high and medium finding in the review that this session could build and test has been built; `verify.py` passes 165 of 165 and each fix has a `CHANGELOG.md` line (the log at the end of this note lists them in order). The Blender, Unity C# and `setup_bpy.sh` changes are only syntax-checked.

## The next step

What is left is small and mostly aj's call:

- LICENSE choice, the `marketplace.json` description duplicate and contact email (aj decides).
- A `.gitattributes` for approval folders (review batch 15, finding 3a): hashing already ignores line endings, so this is only tidiness for projects that install the plugin.
- An MCP-tool matcher beyond the README note (batch 14), `verify.py` sections that catch their own errors and use UTF-8 helpers (batch 16, 22 and 25), and the stale rest-pose JSON check (batch 21).
- Low example and documentation findings from batches 6 to 10 (probe sampling, `+` in file names, regenerating example JSON).

## What is unverified

- Anything needing Unity, Windows or a real CI run.
- Running `verify.py` regenerates tracked `.pyc` files, which are left uncommitted; a hook refused reverting them.
- The remaining review findings are code reading by the reviewers, not re-run here.

## Issue numbers

None opened.

- Git failures are announced, with a 20 s timeout (review 6). (verify.py: 136 checks)

- Top-level art folders gated, config validated, exclude entries are folders (review 7, 13, 21). (verify.py: 139 checks)

- status no-ledger and UTF-8 output fixed (review 9, 14). (verify.py: 141 checks)

- Empty repo start tracks first commits (review 10). (verify.py: 142 checks)

- Batch 14 plugin fixes: timeouts, PowerShell, run.sh messages, Stop cap, reviewer prompt. (verify.py: 145 checks)

- CI installs numpy and Pillow, pins Python, .gitignore added and .pyc untracked. (verify.py: 145 checks)

- run_all.py and review_page.py stop reporting success on typos, empty renders and failed pages. (verify.py: 147 checks)

- Review sheet CR staleness, unsupported references, angle_sheets zero-clip and ffmpeg checks. (verify.py: 149 checks)

- Frame-sheet gates stop passing on nothing; Unity and Blender script hardening (C# and Blender parts untested). (verify.py: 154 checks)

- Model-build scripts stop mixing old and new views; rest-pose gate refuses 0 compared bones. (verify.py: 155 checks)

- Rest-pose gate refuses a loosened --max-deg. (verify.py: 156 checks)

- Ledger lock for Read bursts; quoted-shell producers refused (review 11, 12). (verify.py: 158 checks)

- Approval question must match approve.py exactly; overnight.sh asks for --yes; start saves a bare ledger first. (verify.py: 160 checks)

- Docs batch from review committed. (verify.py: 160 checks)

- Quarantine restores the session-start baseline. (verify.py: 161 checks)

- seen records in the sheet's own repo too. (verify.py: 162 checks)

- grant survives a bad ledger and says to commit. (verify.py: 163 checks)

- verify.py isolated from user git config. (verify.py: 163 checks)

- angle-review-sheets partial runs and SKILL.md commands. (verify.py: 163 checks)

- angle_sheets rig, font and fps checks. (verify.py: 163 checks)

- Batch 18 skill pages and frame-sheet script checks. (verify.py: 163 checks)

- Frame sheets carry a camera fingerprint. (verify.py: 164 checks)

- review.py --seen-file and reviewer-agent page. (verify.py: 165 checks)

- verify.py timing and fail-open guards. (verify.py: 165 checks)

- frame_sheet_pages exit codes and stale page note. (verify.py: 165 checks)

- Example sheets downscaled. (verify.py: 165 checks)

- Handoff refreshed. (verify.py: 165 checks)

- Handoff for the remaining review fixes written. (verify.py: 165 checks)
