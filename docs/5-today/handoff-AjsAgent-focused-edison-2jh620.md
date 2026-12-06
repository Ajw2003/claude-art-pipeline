# Handoff: whole-repo review (branch AjsAgent/focused-edison-2jh620)

## What the work is for

The user asked for a project-wide critique of this repo with proposed changes and fixes. The method is the house-rules review command in codebase mode, which splits the repo into 24 batches and runs one reviewer per batch.

## Where it stands

Batches 1 to 20 are reviewed and saved as one file each in `docs/qa/review-claude-art-pipeline-2026-12-06/parts/` (batches 1 to 4 are in `report.md`). Batch 21 (rig-and-clips skill) was running in the background. Batches 22 to 24 (the rest of `plugins/` and `CHANGELOG.md` with `README.md`) have not started. The strongest findings so far are in batches 14 and 15: the art gate's ledger is wiped on compaction or resume, `approve.py grant` cannot open a terminal on Linux or macOS, and the agent can switch the gate off by writing a settings file. Batch 16 adds that a render of zero clips counts as a pass and a carriage return in a spec leaves its approval sheet permanently out of date. Batch 17 adds that `run_all.py` reports success even when the review page crashed, and that the art-brief-spec skill tells the agent to edit the plugin's config file at the repo root, which the hook refuses to let it write. Nothing in the repo was fixed. Running `verify.py` during review left three tracked `.pyc` files modified; they are not part of this work and should not be committed.

## The next step

Finish batches 21 to 24 one at a time with the same prompt style, save each to `parts/batch-NN.md`, then join `report.md` and the parts in order and send the user a short verdict: finding counts, the top three findings and the report path. The batch list is regenerated with `python3 <plugin>/scripts/review_plan.py batches` (the saved copy lived in a scratchpad that may be gone).

## What is unverified

- Blender-dependent findings in batches 16 and 18 were written as code reading only. A batch 20 reviewer later found `bpy` can be installed by pip in this sandbox (its test installed bpy 5.3.0, cattrs, cython and zstandard into the system python3.13; not removed), so those findings can now be run. A follow-up pass is worth doing after batch 24.
- Whether numpy and Pillow are missing on the CI runner (inferred, no CI log read).
- The cause of the identical probe values across clips (inferred from the JSON and images, generator not read).
- Whether the carry-row cut-off in the Unity sheets is a framing bug.
- Whether `CrusaderBoss.controller` lacks the death and roar states.

## Issue numbers

None opened for this review.
