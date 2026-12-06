# Handoff: whole-repo review (branch AjsAgent/focused-edison-2jh620)

## What the work is for

The user asked for a project-wide critique of this repo with proposed changes and fixes. The method is the house-rules review command in codebase mode, which splits the repo into 24 batches and runs one reviewer per batch.

## Where it stands

Batches 1 to 13 are reviewed and saved as one file each in `docs/qa/review-claude-art-pipeline-2026-12-06/parts/` (batches 1 to 4 are in `report.md`). Batch 14 (plugin manifest, hooks, reviewer agent) was running in the background. Batches 15 to 24 (the rest of `plugins/` and `CHANGELOG.md` with `README.md`) have not started. Nothing in the repo was fixed. Running `verify.py` during review left three tracked `.pyc` files modified; they are not part of this work and should not be committed.

## The next step

Finish batches 14 to 24 one at a time with the same prompt style, save each to `parts/batch-NN.md`, then join `report.md` and the parts in order and send the user a short verdict: finding counts, the top three findings and the report path. The batch list is regenerated with `python3 <plugin>/scripts/review_plan.py batches` (the saved copy lived in a scratchpad that may be gone).

## What is unverified

- Whether numpy and Pillow are missing on the CI runner (inferred, no CI log read).
- The cause of the identical probe values across clips (inferred from the JSON and images, generator not read).
- Whether the carry-row cut-off in the Unity sheets is a framing bug.
- Whether `CrusaderBoss.controller` lacks the death and roar states.

## Issue numbers

None opened for this review.
