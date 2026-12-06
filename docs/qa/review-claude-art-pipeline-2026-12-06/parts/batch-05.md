
## Batch 5 (docs 2/10) - anim-frame-sheets: Varsity, blender and reexport PNGs, two rest JSON files
- [medium] `docs/examples/anim-frame-sheets/CrusaderBoss_rest.json:2-3` and `CrusaderBoss_reexport_rest.json:2-3` - absolute Windows paths containing a person's name (`C:/Users/.../PlunderSpell/...`), one with a throwaway worktree id; not reproducible and the two files disagree. Fix: replace the prefix with `<PlunderSpell>/` in both and in the `raw/*.json` files; check with `grep -rn "C:/Users" docs/examples` (expect none); fix the generating script too or the paths return.
- [medium] `docs/examples/anim-frame-sheets/raw/*.png` - the same sheets are committed twice (raw unlabelled 2400 px plus labelled 2590 px), about 5.9 MB extra across 8 sheets; README says only some sheets are kept to keep the clone small, which is false as written. Fix: delete `raw/*.png` and keep `raw/*.json`, and amend the README line (or keep raw and delete the labelled copies, noting the label step must be re-run).
- [low] `CrusaderBossVarsity.png` - single rest row, four empty cells, unexplained in README. Fix: add one README "What it shows" bullet, or remove the file and its `probes.md` column.
- [low] `*_rest.json` - `mismatch` duplicates data derivable from `bones` and `max_deg`; can drift if hand-edited. Fix: note "generated" in the README, or recompute on load.
- [low] Which JSON pairs with which sheet (broken vs fixed) is only in README prose. Fix: add a 4-row mapping table to the README; do not rename files (cited elsewhere).
- [low] README says the Unity sheets show clips "after the fix" but `probes.md` headers do not. Fix: add "(after re-export)" to the affected column headers.
- Held up: README's "19 of 26 bones", "79 and 85", "(+0.29, -0.36, +0.89)" match the data; reexport JSON is 26 bones at 0.0 degrees; cited skill paths exist.
- Not done by reviewer: did not view `CrusaderBoss_reexport_blender.png` or `Crusader_Signature.png`; did not check raw JSON files other than Varsity.
- Commit plan: (a) paths; (b) delete raw PNGs + README sentence; (c) README-only edits for the low findings.
