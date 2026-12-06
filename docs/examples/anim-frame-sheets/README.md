# Frame sheets reproduced from the plugin, against PlunderSpell (2026-11-17)

These were made by the skill's own scripts, not PlunderSpell's, to show that they reproduce the
review in `plugins/art-pipeline/skills/rig-and-clips/examples/anim-review/`. The Unity Editor was the
main PlunderSpell checkout's. That checkout already held an uncommitted re-export of
`Crusader_Signature.fbx` (the PlunderSpell commit is not recorded here, so the source is unpinned), so
the Unity sheets show the clips after the fix. The first Blender run used the committed (broken) file.
Paths inside the JSON files are written as `<PlunderSpell>/` for the checkout the sheets came from.

Unity, Edit mode, 27 entries (the Crusader's clip file on its own skeleton, his prefab playing those
clips, and every prefab under `Assets/_Project/Prefabs/Enemies`), about 25 seconds:

```bash
bash plugins/art-pipeline/skills/frame-sheet-compare/scripts/unity_frame_sheets.sh --project <PlunderSpell> \
     --out <out> --gap Hand.L Hand.R --dir Greatsword \
     Assets/Models/ArtBible/Animations/Crusader_Signature.fbx \
     "Assets/_Project/Prefabs/Enemies/HighMedieval/CrusaderBoss.prefab=Assets/Models/ArtBible/Animations/Crusader_Signature.fbx" \
     Assets/_Project/Prefabs/Enemies
```

Blender 5.2, once on the committed clip file (`CrusaderBoss`), once on the re-export
(`CrusaderBoss_reexport`), about 12 seconds each:

```bash
blender -b --factory-startup -P plugins/art-pipeline/skills/frame-sheet-compare/scripts/blender_frame_sheets.py -- \
     --model <PlunderSpell>/Assets/Models/ArtBible/Enemies/High/CrusaderBoss/CrusaderBoss.fbx \
     --clips <PlunderSpell>/Assets/Models/ArtBible/Animations/Crusader_Signature.fbx \
     --out <out> --name CrusaderBoss --gap Hand.L Hand.R --dir Greatsword
# the second run: the same command with the re-export as --clips and --name CrusaderBoss_reexport
# (the script appends _blender to the name). Add --match <out>/raw/<unity name>.json so the rows follow Unity's
# order and the two sheets can be compared; use --engine CYCLES where there is no GPU.
python plugins/art-pipeline/skills/frame-sheet-compare/scripts/frame_sheet_pages.py label <out>
python plugins/art-pipeline/skills/frame-sheet-compare/scripts/frame_sheet_pages.py pages <out>
python plugins/art-pipeline/skills/frame-sheet-compare/scripts/frame_sheet_pages.py probes <out>
```

What it shows:

- `CrusaderBoss_rest.json`: the committed clip file is on another rest pose, with 19 of 26 bones
  more than 5 degrees off and the hands at 79 and 85 degrees. `CrusaderBoss_reexport_rest.json`:
  none.
- `probes.md`: on the committed file the model's sword points (+0.29, -0.36, +0.89), forward and
  down, while the clip file's own skeleton points it (+0.55, +0.83, +0.10). This matches the review's
  `crusader_grip_*` measurements. After the re-export, the model, the prefab in Unity and the clip
  file all read 0.24 m and (+0.55, +0.83, +0.10). His walk and run still hold the sword one-handed
  (fists 0.9 to 1.1 m apart), which is the review's second Crusader finding.
- `overview_1.png` to `overview_5.png`: the same weapon faults as the review's overview pages.
  `--clips walk` picks the first clip named with "walk", here `walk_slow`.
- `CrusaderBoss_blender.png`, `CrusaderBoss_reexport_blender.png`, `Crusader_Signature.png`,
  `CrusaderBoss+Crusader_Signature.png`, `CrusaderBoss.png`: the Crusader's sheets in full.

Only the Crusader's sheets (`CrusaderBossVarsity.png` is a single rest row: that prefab had no animation
source), two enemies' full sheets (`HouseholdKnight.png`, `Pavisier.png`) and the overview pages are kept
here, to keep the plugin's clone small. Every sheet's `raw/*.json` row data is kept, and `raw/` also holds
the unlabelled pictures of the Blender and a few other sheets, which are the inputs to `label`.

Which files pair up: `CrusaderBoss_rest.json` goes with the committed (broken) clip file and
`CrusaderBoss_blender.*`; `CrusaderBoss_reexport_rest.json` goes with the re-export and
`CrusaderBoss_reexport_blender.*`. The Unity sheets all show the clips after the re-export.

What to know before reusing these:

- Only `frame_sheet_pages.py probes` can be re-run from what is committed: 21 of the 29 `raw/*.json` files
  have no matching picture, so `label` and `pages` skip those sheets and say so.
- Blank "no idle / no walk / no run" cells in `overview_1.png` mean that entry has no such clip.
- In `HouseholdKnight.png` and `Pavisier.png` the last (carry) row sits lower than the others and the feet are
  cut off. The offset is already in the raw sheet, so labelling did not cause it; the cause (the carry
  clip's root offset or the Unity framing) is not confirmed. `CastleCrossbowman`'s carry gap equals its rest
  gap (0.219), so that clip may not have played. `Cuirassier`'s two carry rows use shared placeholder clips.
- The probe values for the Crusader's `greatsword_*` clips are identical in the committed sheets (gap 0.243,
  the same direction) although the pictures differ: the probe looks sampled at one frame. Treat the probe
  columns as the rest-pose measurement, not per-clip.
- Whether `CrusaderBoss.controller` has the death and roar states is unchecked.
