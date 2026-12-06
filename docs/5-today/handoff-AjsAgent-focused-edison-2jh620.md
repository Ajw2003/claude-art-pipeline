# Handoff: whole-repo review (branch AjsAgent/focused-edison-2jh620)

## What the work is for

The user asked for a project-wide critique of this repo with proposed changes and fixes. The method was the house-rules review command in codebase mode, which splits the repo into 24 batches and runs one reviewer per batch.

## Where it stands

The review is finished. All 24 batches are reviewed and the joined report is `docs/qa/review-claude-art-pipeline-2026-12-06/report.md` (per-batch files are in `parts/`): 22 high, 104 medium and 110 low finding bullets, with a summary and fix order at the top. Nothing in the repo was fixed. Side effect to know about: a reviewer's test installed bpy 5.3.0, cattrs, cython and zstandard into this sandbox's system python3.13; they are not removed and do not touch the repo.

## The next step

The user chooses what to fix. The report's commit plans are small and independent; the suggested order is the gate-script fixes in `hook.py`, `approve.py` and `artlib.py` first, then the "passes when nothing was checked" gates, then `.gitignore` and CI, then the documentation. One offered follow-up: run the Blender-dependent findings from batches 16 and 18 now that bpy can be imported here.

## What is unverified

- Anything that needs Unity (no Editor here) or Windows.
- Blender-dependent findings in batches 16 and 18 are code reading only; batch 21 ran Blender and confirmed only the rest-pose-with-zero-bones case.
- The `verify.py` check counts in the changelog (read from the file and git, not run).
- Whether numpy and Pillow are missing on the CI runner (inferred, no CI log read).
- The cause of the identical probe values across clips (inferred from the JSON and images, generator not read).
- Whether the carry-row cut-off in the Unity sheets is a framing bug.
- Whether `CrusaderBoss.controller` lacks the death and roar states.

## Issue numbers

None opened for this review.
