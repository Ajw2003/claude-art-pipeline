
## Batch 12 (docs 9/10) - raw: PalaceLevy, Pavisier (PNG skipped), Petardier, SalletHalberdier, Sergeant (JSON)
- No new defects. Clip names consistent (`<Name>_carry`, rest pose, idle, walk_slow, walk, run_pursuit); lengths valid; no non-finite values; probe gaps 0.394-0.726; each carry gap equals its rest gap.
- Note: `raw/Sergeant.json` has only the rest-pose row with `clips_from` the prefab itself; reviewer checked 8 other sheets also lack an `idle` clip and 9 point `clips_from` at a prefab, so it is not an outlier (the same missing-clip-source pattern as the Varsity sheet in batch 8; one generator warning would cover all of them).
