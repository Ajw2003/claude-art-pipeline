---
description: Dry-run a Forma blueprint - watertight, size, volume and craftsmanship lint - without writing a file or spending build budget
argument-hint: <Tools/Forma/name.forma>
---

Load the `art-pipeline:forma` skill first, then check the blueprint `$ARGUMENTS`.

If no path was given, list `Tools/Forma/*.forma` and ask which one; do not guess.

Run both commands. Neither writes a file nor counts as a build:

```bash
npx -y forma-3d eval --strict --critique --scene $ARGUMENTS
npx -y forma-3d lint --json $ARGUMENTS
```

Report, per part: `WT`, `NM`, `B`, `g`, `vol`, `size`, and every `--critique` or lint finding
(floating shell, paper-thin wall, grazing gap, interpenetration), each with the script line to
change. Then compare `size` with the size the approved spec asks for (`python
"${CLAUDE_PLUGIN_ROOT}/scripts/approve.py" status` names the spec; read its item's `check` lines)
and say plainly whether it matches.

If `--strict` rolled the result back, fix the script and run the check again; fix the cause, not the
symptom (a cutter that does not pass through the solid, parts that only touch). Stop when the check
is clean, and say the next step is `/art-pipeline:forma-build $ARGUMENTS`.
