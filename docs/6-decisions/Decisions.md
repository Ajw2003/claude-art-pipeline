# Decisions

## 2026-12-07: Forma is a gated build tool run through Bash, not an MCP server

- **Decision:** `forma eval` counts as a build only when it writes a file (`--out`, `--render`, `--draw`); `forma spec`, `lint`, `inspect` and a dry `eval` are free. Forma's MCP server is documented as optional and is not shipped in a `.mcp.json`. Blueprints live in `Tools/Forma/<name>.forma`, outside the art folders.
- **Why:** a producer command that names no approved item is refused, so a blanket `forma` rule would block `forma spec` and spend budget on every dry run. The hooks watch Bash and PowerShell only, so an MCP `export` would write `.glb` files the approval gate never sees (a known gap in `README.md`).
- **Limit:** `forma render` and `forma draw` as separate subcommands are not matched, because their syntax is not in the supplied documents; `after` still puts back any art they write with no approval. Forma has no skeleton, so characters stay on `model-build`.
- **Approved:** not yet; decided by the agent on 2026-12-07 from aj's request to bake Forma into the workflow, for aj to confirm or reverse.

## 2026-11-24: reviewer verdicts need no Read, but still need an unchanged sheet

- **Decision:** `review.py record`, `clip` and `frames` get an optional `--reviewer NAME`. A record that carries a reviewer name does not need the sheet to have been opened (Read) in the current session. Every other gate check stays: pass verdict, record newer than the change, sheet exists, and the sheet's current sha256 equals the one recorded.
- **Why:** aj approved choice B on the proposal page `docs/plans/split-art-pipeline-proposal.html`, so a fresh-context reviewer agent's verdict can stand in for the maker's own look.
- **Limit:** the flag is an honesty claim the gate cannot prove. The recorded hash only ties the verdict to one image.
- **Approved:** `Build plan approved: reviewer-agent`, typed by aj on 2026-11-24.

## 2026-11-24: the front door stays; the importer is a generalised pattern; the skill split

- **Decision:** aj approved choice A on `docs/plans/split-art-pipeline-proposal.html`: keep `art-pipeline` as a short front door that points to the new skills. Choice C: `engine-import` ships a generalised, project-agnostic importer pattern (a template and rules), not PlunderSpell's importers, and the skill never fetches another repository. The art-pipeline skill was split into `art-brief-spec`, `model-build`, `rig-and-clips`, `engine-import`, `frame-sheet-compare`, `angle-review-sheets` and `reviewer-agent`.
- **Why:** each part works alone, and a plugin must not depend on a private repository. The recorded record of the approval is `docs/5-today/Today.md` (2026-11-24); the page's recommendation for C (base it on PlunderSpell's importers) was not the choice taken.
- **Limit:** the template has never been compiled (no Unity or C# compiler on the machine that wrote it).
- **Removed:** `art-pipeline/references/stages.md` and `tooling-and-traps.md` were deleted when the front door was slimmed (#14); their content moved into the sibling skills.

## 2026-12-06: fixing the whole-repo review, highest priority first

- **Decision:** the typed `unattended on` switch is still read from the repo folder's switch file, but the agent can no longer write that file (`hook.py`). The audit also suggested reading it only from the user-level file; that was not done because it would break the per-folder switch.
- **Decision:** hook timeouts are 30 s at SessionStart and 90 s at Stop, with the in-code check timeout at 20 s, chosen without timing a large repo (none was available); longer timeouts only delay a failure.
- **Why:** see `docs/qa/review-claude-art-pipeline-2026-12-06/report.md` and `docs/qa/art-pipeline-review-fixes/ledger.md`.
