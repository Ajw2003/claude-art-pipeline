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
