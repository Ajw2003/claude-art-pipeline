---
name: forma
description: Build hard-surface game props, set pieces, architecture and mechanical parts with Forma, a headless Rust 3D modeling engine driven by short Forma-Pipe scripts that export watertight .glb, .obj, .stl, .3mf and .step in milliseconds, with no Blender install. Use when asked to model a crate, lantern, door, wall, weapon part, machine, gear, bracket, enclosure or any rigid prop from an approved spec, when a Forma script or .forma file is mentioned, or when a model must be regenerable from a committed script. Not for rigged or organic characters (use model-build with Blender).
---

# Forma: models from a committed script, inside the approval and review gates

Forma turns one small text script (Forma-Pipe) into a strict, watertight solid in about 5 to 17 ms,
renders a four-view preview PNG with no GPU, and exports `.glb`, `.obj`, `.stl`, `.3mf`, `.step`,
`.svg` blueprints and `.blend`. It is the code-only generator that `model-build` says the project
must supply: the script is the blueprint, so every output is regenerable and a fix goes in the
script, never in the output.

This skill covers stage 4 for rigid models only. Rules one and two of `../art-pipeline/SKILL.md`
still apply in full: nothing is built until a human approved a spec with real reference, and
nothing is done until someone has looked at it beside its reference and concept.

## Forma or Blender

| Make it with Forma | Make it with Blender (`../model-build/SKILL.md`) |
|---|---|
| Props, crates, barrels, doors, walls, towers, stairs, furniture | Characters, creatures, anything with a skeleton |
| Weapon parts, machines, gears, threads, brackets, enclosures | Sculpted or organic shapes (rocks, trees, cloth) |
| Models that must stay exactly parametric (change one number, rebuild) | Anything needing weight painting, shape keys or UV art |
| A machine with no Blender install | Hero assets that need the wireframe and Cycles review sheet |

Forma has no bones and no animation. A rigged character is never a Forma job; a rigid prop on a
character (a sword, a lantern) is.

## What the gate sees

- **A build is a Forma run that writes a file.** `forma eval` with `--out`, `--render` or `--draw`
  is treated as a build tool, like `blender`: refused until an approved item's `match` word is in the
  command, one of that item's reference images was opened this session, and its budget is not spent.
  `forma eval` with none of those flags, `forma spec` and `forma lint` write nothing, are not builds,
  and cost no budget: use them freely.
- **Run Forma through Bash, never through its MCP server, whenever a file will be written.** The
  hooks watch Bash and PowerShell only; an MCP tool that writes a `.glb` is invisible to them and
  only the Stop gate notices afterwards. The MCP server is fine for exploring in the live scene
  (`eval` with no `out`). To add it: `claude mcp add forma -- npx -y -p forma-3d forma-3d-mcp`.
- **The spec item names both files.** Its `paths` lists the blueprint and the outputs; its `match`
  words appear in the build command (the blueprint's file name does this for free).
- **Keep blueprints outside the art folders** (`Tools/Forma/<name>.forma`). A `.forma` file under
  `art/`, `models/` and the like counts as art, and editing it would then need an approval.

## The loop

1. **Spec first.** `python "${CLAUDE_PLUGIN_ROOT}/scripts/approve.py" status`. No approved item for
   this asset: stop and use `../art-brief-spec/SKILL.md`. In the item, set `paths` to
   `["Tools/Forma/lantern.forma", "Assets/Models/Props/lantern.*", "docs/art/sheets/lantern*"]` (your
   folders), and make a `check` line the real size ("height 0.45 m beside the 1.80 m figure").
2. **Write the blueprint** as `Tools/Forma/<name>.forma`. Scalars for every dimension, `def` macros
   for repeats, `_name` for helper shapes. Start with `units("mm")` only for print parts; a game
   asset stays in metres, because `.glb` is metres and Unity is metres. Language:
   `references/forma-pipe.md`. Working starting points: `references/recipes.md`.
3. **Check without building** (free, nothing written):

   ```bash
   npx -y forma-3d eval --strict --critique --scene Tools/Forma/lantern.forma
   ```

   Read the line per part: `WT=ok NM=0 B=0`, `size=[x,y,z]`, `vol`, `g` (genus: holes through the
   solid). `--strict` rolls a non-watertight result back. `--critique` adds floating shells,
   paper-thin walls and parts that interpenetrate. Compare `size` to the spec; a real conflict is
   recorded as an override with the reason, never fixed by shrinking the model.
4. **Build and render in one run** (this is the build that is charged):

   ```bash
   npx -y forma-3d eval --strict --critique --scene Tools/Forma/lantern.forma --out Assets/Models/Props/lantern.glb --render docs/art/sheets/lantern.png
   ```

   `--scene` is required whenever the script names more than one part; without it only the
   last-modified part is exported. If the output shows `sync:` with `(stale)`, re-export.
5. **Look.** Open the sheet with Read, and the concept and reference beside it. The sheet is
   Forma's four-view preview (front, right, top, iso). Write down what matches, what does not and
   what you will change. Change the script, run step 3, then step 4, and look again; at least one
   improvement pass per asset. For a hero asset also render the `.glb` with the Blender route
   (`../model-build/SKILL.md`, steps 1 and 3) to get the concept-beside-render sheet and the
   wireframe, which shows triangle waste that the preview hides.
6. **Record the look** so the Stop gate passes:

   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/scripts/review.py" record --model Assets/Models/Props/lantern.glb --sheet docs/art/sheets/lantern.png --verdict pass --seen "<what you saw, 40+ characters, with WT, size and vol from the check>"
   ```

   For a fresh-context verdict use `../reviewer-agent/SKILL.md` first and add `--reviewer art-reviewer`.
7. **Commit** the blueprint, the output, the sheet, the record and the spec together, so a fresh
   clone can rebuild the model from the script.

## Into the engine

`.glb` is Y-up, in metres, with PBR materials and UVs. Unity does not import `.glb` by itself; add
a glTF importer package (glTFast) or convert the file with Blender, then follow
`../engine-import/SKILL.md`. Export other formats with `/art-pipeline:forma-export`. After the
first import, check orientation, scale (the size from the check against the object in the scene) and
triangle count in the engine; the engine counts triangles, and Forma's `F` is its own face count.

## Traps that cost a rebuild

- **Cut through, never graze.** Make the cutter taller than the solid (`cyl(0.5, 1.0)` through a
  `0.4` plate), or coplanar caps leave slivers.
- **Overlap joins by 0.02** when using `add`, never kiss at a zero-thickness plane.
- **Bevel before shell** when hollowing an enclosure, so inner and outer walls stay uniform.
- **Batch repeats:** one `cut(cyl(...), at=[...])` with a list or comprehension, not a chain of cuts.
- **`_` prefix on every helper shape** or it becomes a scene part and is exported.
- **Never `add` separate parts together just to preview them:** keep named parts and pass `--scene`.
- **Gear meshing:** centre distance `m * (z1 + z2) / 2`; rotate the second gear `180 / z2` degrees
  when `z2` is even.
- **A failed `--strict` is never delivered.** Fix the script; `undo` exists only in the MCP server.
- **Booleans can multiply faces.** Compare `F` with the spec's triangle budget; `decimate(ratio=)`
  reduces it and keeps the solid watertight.

## References

- `references/forma-pipe.md`: the language, primitives, operations, materials, queries, units.
- `references/recipes.md`: five working scripts (gears, flange, enclosure, bolt, mug).
- `references/upstream/`: the three source documents as supplied (`AGENTS.md`, `SKILL.md.txt`,
  `llms.txt`), kept whole for everything this page leaves out: the HTTP server, WASM and edge
  runtimes, the GBNF grammar for constrained decoding, and the MCP details.
- Slash commands: `/art-pipeline:forma-setup`, `/art-pipeline:forma-check`,
  `/art-pipeline:forma-build`, `/art-pipeline:forma-export`.
