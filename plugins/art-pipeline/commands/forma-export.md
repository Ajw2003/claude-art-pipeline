---
description: Export a reviewed Forma blueprint to more formats - glb, obj, stl, 3mf, step, or an svg blueprint drawing
argument-hint: <Tools/Forma/name.forma> <glb|obj|stl|3mf|step|svg ...>
---

Load the `art-pipeline:forma` skill first, then export `$ARGUMENTS`: the first word is the blueprint,
the rest are the formats wanted. If no format was given, ask which; do not export everything.

1. **Only reviewed work is exported.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/review.py" status`. If the
   blueprint's model has no passing review, stop and run `/art-pipeline:forma-build` first.
2. **Choose the output folder per format.** Engine formats (`glb`, `obj`) go beside the model, inside
   the approved item's `paths`. Print and CAD formats (`stl`, `3mf`, `step`) go to `exports/<name>/`.
   An `svg` drawing goes to `docs/art/sheets/<name>-blueprint.svg`. Never write to a path the spec
   item does not list when it is an art path.
3. **One run per file.** Every export is a build and is charged to the item, so say how many
   builds that costs before running them and stop if the budget will not cover it. Command form:

   ```bash
   npx -y forma-3d eval --strict --scene Tools/Forma/<name>.forma --out exports/<name>/<name>.stl
   npx -y forma-3d eval --strict --scene Tools/Forma/<name>.forma --draw docs/art/sheets/<name>-blueprint.svg
   ```

   Add `--unit mm` for `stl`, `3mf` and `step`, so the file declares millimetres; a game model keeps
   metres.
4. Report each file written with its size in bytes, and which format to use where: `.glb` for the
   engine (Unity needs a glTF importer package such as glTFast, or a Blender conversion), `.stl` or
   `.3mf` for a printer, `.step` for CAD. A changed model file needs a fresh review record
   (`/art-pipeline:forma-build` step 6) before the session can end.
