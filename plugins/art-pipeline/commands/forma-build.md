---
description: Build a Forma blueprint into the project - export, render the preview sheet, look at it beside the concept, record the verdict
argument-hint: <Tools/Forma/name.forma> [output path]
---

Load the `art-pipeline:forma` skill first, then build `$ARGUMENTS` through the gate. The first word is
the blueprint; an optional second word is the output file (default `Assets/Models/<name>.glb`, or the
folder the spec item's `paths` names).

1. **Approval.** Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/approve.py" status`. The blueprint's file
   name must contain a `match` word of an approved item, and the output path must fit that item's
   `paths`. If not, stop and say which is missing; the way forward is the `art-brief-spec` skill. Do
   not edit the spec to make a path fit.
2. **Reference.** Open (Read) one reference image of that item, and its concept image if there is
   one. The gate refuses the build until a reference was opened this session.
3. **Dry check.** Run `/art-pipeline:forma-check` on the blueprint first and fix what it finds. A
   build is charged against the item's budget; a check is free.
4. **Build and render in one run** (substitute the real paths):

   ```bash
   npx -y forma-3d eval --strict --critique --scene Tools/Forma/<name>.forma --out <output.glb> --render docs/art/sheets/<name>.png
   ```

   If the hook refuses it, relay its exact reason. Do not rephrase the command to slip past it.
5. **Look.** Read `docs/art/sheets/<name>.png`, with the concept and the reference. Write what
   matches, what does not, and what you will change. Change the script, check, build and look again;
   at least one improvement pass per asset.
6. **Record the look**, with `WT`, `size` and `vol` from the build in the text:

   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/review.py" record --model <output.glb> --sheet docs/art/sheets/<name>.png --verdict pass --seen "<what you saw, 40+ characters>"
   ```

   For an independent verdict, spawn the reviewer first (`reviewer-agent` skill) and add
   `--reviewer art-reviewer`.
7. Finish with: the files written, builds used of the budget (the hook prints "n of m used"), the
   verdict, and one next step - `/art-pipeline:forma-export` for other formats, or the
   `engine-import` skill for Unity.
