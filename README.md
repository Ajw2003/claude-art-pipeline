# art-pipeline

STATUS: v0.12 (see `CHANGELOG.md`). A Claude Code plugin, split out of
[Ajw2003/AjsClaudeCodeTools](https://github.com/Ajw2003/AjsClaudeCodeTools) (same shape as its
`house-rules` plugin: one `run.sh` shim, stdlib-only Python). Makes game art by code - models, animation, VFX, SFX, music, textures, sprites, UI art - and
makes nothing until a human has approved a spec with real-world reference, then never calls a model
done until someone has looked at it beside its concept. The skills (under
`plugins/art-pipeline/skills/`) carry the method; the hooks here carry the gate.

## Install

    claude plugin marketplace add Ajw2003/claude-art-pipeline
    claude plugin install art-pipeline@claude-art-pipeline

Update later with `claude plugin marketplace update claude-art-pipeline` then
`claude plugin update art-pipeline@claude-art-pipeline`. Restart Claude Code after either.

**Needs:** git and Python 3 (or `py -3`) for the hooks. Without Python the hooks cannot run: session start and
the Stop gate say so, and `run.sh pre` says art writes are not checked. For models: python3.11 or 3.13 with
venv and pip (`setup_bpy.sh` installs the `bpy` module and Pillow; Blender itself is not needed). For frame
sheets: numpy, Pillow and a Unity project with the `unity` CLI.

**Where the scripts are.** A marketplace install keeps only `plugins/art-pipeline` in the plugin cache, so the
repo-relative paths in this file (`scripts/review.py`) are `${CLAUDE_PLUGIN_ROOT}/scripts/review.py` inside a
session. For a command you type yourself (`approve.py grant`), find the folder with `claude plugin list`, or look
under `~/.claude/plugins/cache/claude-art-pipeline/art-pipeline/<version>/scripts/`.

**What is installed.** One agent, nine skills and four slash commands, all under `plugins/art-pipeline/`:

| Name | What it is for |
|---|---|
| `art-reviewer` (agent) | Fresh-context reviewer of review sheets, frame sheets and angle sheets. Agent files are read when a session starts, so a new session is needed after an update. |
| `art-pipeline` | The front door (`/art-pipeline:art-pipeline`): the stages and the rules. |
| `art-brief-spec` | Writing the spec a human approves, with real-world reference. |
| `model-build` | Rendering four views and a review sheet for a model. |
| `rig-and-clips` | Rigs and animation clips, and the frame-sheet review of them. |
| `engine-import` | Importing the result into a Unity project. |
| `frame-sheet-compare` | Unity and Blender frame sheets and the overlap comparison. |
| `angle-review-sheets` | Four-angle sheets and videos of every clip, and a review page. |
| `reviewer-agent` | How to spawn the reviewer and record its verdict. |
| `forma` | Rigid props and set pieces from a committed [Forma](https://github.com/wrong-nebula/forma) script (no Blender needed), through the same gates. |

## Use

In any Claude Code session, type

    /art-pipeline:art-pipeline make a low-poly lantern prop for my game

or just ask for a model, character or prop - the skill also loads on its own when the request
fits. The renders it uses need Blender's Python module; the skill's
`skills/model-build/scripts/setup_bpy.sh` installs it into a private virtual environment (`sh "${CLAUDE_PLUGIN_ROOT}/skills/model-build/scripts/setup_bpy.sh"`). The review gate (below) is always on once installed.

## Forma: rigid props from a script

[Forma](https://github.com/wrong-nebula/forma) is a small headless 3D engine for AI agents: a short
text script becomes a watertight solid and exports `.glb`, `.obj`, `.stl`, `.3mf` and `.step`, with a
four-view preview PNG, in milliseconds and with no Blender install. Use it for crates, doors, walls,
machine parts and other things with no skeleton; characters and creatures stay on `model-build`. The
`forma` skill is the whole method, and the script is the blueprint, so a model is rebuilt by running it.

| Command | Does |
|---|---|
| `/art-pipeline:forma-setup` | One-time preflight: Node, the Forma package, a test model, the gate. Changes nothing. |
| `/art-pipeline:forma <what to make>` | The skill: the full loop from approved spec to recorded look. |
| `/art-pipeline:forma-check <blueprint>` | Dry run: watertight, size, volume and lint. Writes nothing, costs no budget. |
| `/art-pipeline:forma-build <blueprint>` | The charged build: export, preview sheet, look beside the concept, record. |
| `/art-pipeline:forma-export <blueprint> <formats>` | `glb`, `obj`, `stl`, `3mf`, `step` or an `svg` drawing of a reviewed model. |

**Needs:** Node.js, so that `npx -y forma-3d` can fetch it on first use. Nothing is installed by
hand. **How the gates see it:** a `forma eval` that writes a file is a build, charged to the spec item
whose `match` word is in the command; `forma spec`, `forma lint` and a dry run are free. Blueprints live
in `Tools/Forma/<name>.forma`. Forma's MCP server is not wired in, because the hooks cannot see MCP
tools; add it for exploring with `claude mcp add forma -- npx -y -p forma-3d forma-3d-mcp`. The three
source documents are kept whole in `skills/forma/references/upstream/`.

## The approval gate: nothing is made without reference and a human's approval

| Event | Handler | Does |
|---|---|---|
| `PreToolUse` (Write, Edit, MultiEdit, NotebookEdit, Bash, AskUserQuestion) | `pre` | Refuses a write to an art path, or a build command, unless an approved item covers it, one of that item's reference images was opened this session, and its build budget is not spent. Refuses any change to `docs/art/approvals/`, `.art-pipeline.json`, `.claude/settings.json`, `.claude/settings.local.json` or the session ledger (git may still commit them), `approve.py grant`, `plugin disable`, an approval question sent with its answers filled in, and one whose review sheet is missing or not exactly what the spec renders to. On an internal error it refuses calls that look like art and lets others through with a warning. |
| `PostToolUse` (Bash) | `after` | Right after every command: any art file it changed that no approved item covers, and any approval file no human grant wrote, is put back as it was at session start (a copy goes to `<git-dir>/art-pipeline/quarantine/`). Charges a build to an item whose files changed when the command was not a listed build tool. Art already changed when the session started, or changed outside the command's run, is left alone. About 0.05 s per command on a 9,600-file repo. |
| `PostToolUse` (AskUserQuestion) | `answered` | When the human answers "Approve" to a question carrying a spec's token, writes `docs/art/approvals/<id>.json` (hashes of the spec, its sheet and every reference) and records the grant in the session ledger. |

A spec is `docs/art/specs/<id>.json`
(`plugins/art-pipeline/skills/art-brief-spec/references/spec-template.md`): one or more items, each
with parts (model, animation, texture, sound...) and real-world reference per part.
`approve.py check <id>` validates it, writes the review sheet `docs/art/specs/<id>.sheet.html`
(same layout every time, reference shown large) and prints the question to ask. The question must
be sent exactly as printed: the hook refuses one whose text or options were changed.
`approve.py status` lists specs and approved items; `approve.py grant <id>` is the human's own
route from a real terminal. An approval counts only if this session's hook wrote it or it was
committed, unchanged, before the session started (line endings are ignored, so a Windows checkout
still counts), and only while its spec and references are unchanged. Each item allows `iterations`
builds (default 5); then the hook refuses builds and edits for it until the human approves again.
Optional tidiness for a project that installs this plugin: add the line `docs/art/approvals/*.json text eol=lf`
to its `.gitattributes`, so approval files keep the same line endings on every machine.
The builds spent under each grant are also written beside its approval,
`<approval_dir>/<id>.builds` (by the hooks only), and the Stop gate asks for that file to be
committed, so a new session or a fresh clone goes on from the same count.

What counts as art: `production_paths` (default: models, audio, `*.anim`, `*.bvh`, shaders,
materials, layered image files, and anything under folders named art, audio, sound(s), sfx, music,
textures, sprites, icons, vfx, particles, shaders, materials, animations, models or fonts), minus
`production_exclude` (default `*.meta`, `docs/*`). Build commands: `producer_commands`, a list of
regular expressions (default: `blender`, and `forma eval` when it writes a file with `--out`, `--render` or `--draw`). The spec, reference, approval and review folders are
never art. The Stop gate also blocks on any changed art file no usable approval covers, and on any
approval file no human grant wrote; that block is never released by the loop guard.

Builds and checks. A build is a run of a `producer_commands` tool naming an item, or any command
that changes one of an item's output files. Changing an item's source files (`source_paths`,
default code and data: `*.py`, `*.cs`, `*.js`, `*.ts`, `*.json`, `*.md`, ...) still needs the
approval but is not a build. Every charge is reported after the command ("charged a build to X
for ..., 3 of 5 used"), and a spent budget's refusal lists what each build was charged for.

`checks` lists the project's verification commands, `{"command": regex, "pass": regex, "fail":
regex}`: a check is never a build. After one runs, its verdict (fail if the fail pattern is in its
output, pass if the pass pattern is, otherwise unknown) is kept for every item the command names,
with a fingerprint of the item's source files. `gated_commands` (movies, exports) are refused
unless every item they name has a passing check newer than its last source edit, and the Stop gate
blocks while an item changed this session has none (the loop guard releases it on the third block,
loudly). A gated command also needs the passing check to have named everything it names (a pass
of `check.py musketeer aim` does not unlock `render.py movie musketeer reload`). A check is
"pending" from the moment it starts: a failing one exits non-zero, Claude Code then runs no
PostToolUse hook, and the item simply stays unpassed. A check run in the background is not
captured and counts as unknown.

`clip_review_views` (e.g. `["top"]`) adds a review to the gate. A gated command then also needs,
for every item it names, a passing clip review written with
`review.py clip --item NAME --clips C... --views top side --sheet S.png --verdict pass --seen "..."`
that names every clip the command names, lists every required view, and points at a sheet that
was opened (Read) this session and is newer than the item's last source edit. A render from the
side cannot show a prop inside the body; a top view can. Records are
`<review_dir>/<item>.<clips>.clip-review.json`.

Frame sheets are always on for animation. A changed clip file, controller or clip import setting
(`anim_globs`, default `*.anim`, `*.bvh`, `*.controller`, `*.overrideController`, `*@*.fbx` and FBX
files under `animations/`, `animation/`, `anims/` or `clips/`, plus each one's `.meta`) blocks the
stop until `review.py frames --covers ... --unity-sheet U.png --blender-sheet B.png --rest-pose
R.json --verdict pass --seen "..."` points at both sheets, both newer than the change and opened
this session, and the rest-pose comparison lists no bone over its limit (or `--rest-ok` explains
it). The renderers are in the `frame-sheet-compare` skill's `scripts/`; `skills/rig-and-clips/examples/anim-review/` is the review that made
this mandatory. `"anim_globs": []` turns it off. Records are `<review_dir>/<clip>.<hash>.frames.json`.

Every Bash hook acts on each repo the command can reach: the working directory, its `cd`, `pushd`
and `git -C` targets, and the repos of absolute paths it names. A Write or Edit is judged by the
repo of the file. The Stop gate checks the working directory's repo and every repo the session
acted in from outside (listed per session in `~/.claude/art-pipeline/`). Example:

    "checks": [{"command": "attack_check\\.py", "pass": "^PASS\\b", "fail": "^FAIL\\b"}],
    "gated_commands": ["attack\\.py\\s+(movie|export)"]

What is still open: a command started in the background that writes art after it returns is not
seen by `after`; the Stop gate catches the file. Tools other than Bash and PowerShell (for example an
MCP server that runs Blender) are not watched by `pre` or `after`; the Stop gate still lists the files.
The approval channel relies on Claude Code filling `answers` from the human's click; if the answer is
missing, nothing is approved and the hook says so.

## The review gate

| Event | Handler | Does |
|---|---|---|
| `SessionStart` | `start` | In a git repo that has model files, records HEAD and an empty seen-list in `<git-dir>/art-pipeline/<session>.json` (never committed) and tells Claude the rule. Fails loud. |
| `PostToolUse` (Read) | `seen` | Appends any `.png/.jpg/.jpeg/.webp` Claude opens to the ledger. Never blocks. |
| `Stop` | `gate` | Models changed this session (committed since start, modified, added, untracked; `*.fbx *.glb *.gltf *.blend *.obj`) each need a review record. Files another session made, files merged or pulled in, files already dirty at session start, and a `.meta` this session did not write are left out. Blocks until they have one. Fails open, loudly. |

A record is `<review_dir>/*.review.json` (default `docs/art/reviews`):
`{"model","sheet","verdict":"pass|fail|waived","seen" (>= 40 chars),"date"}`. It counts only if
the sheet PNG exists, is at least as new as the model, and was opened this session; a record made
with `--reviewer NAME` needs no Read, but the sheet's sha256 must still match the one recorded. `fail` blocks;
`waived` passes but is announced. Write one with
`python "${CLAUDE_PLUGIN_ROOT}/scripts/review.py" record --model M --sheet S.png --verdict pass --seen "..." [--reviewer NAME]`;
`review.py status` shows what would pass (`[reviewed by NAME]` for a reviewer's record).

Override per project with `.art-pipeline.json` at the repo root:
`{"model_globs": [...], "exclude": [...], "review_dir": "...", "production_paths": [...],
"production_exclude": [...], "producer_commands": [...], "source_paths": [...], "checks": [...],
"gated_commands": [...], "clip_review_views": [...], "anim_globs": [...], "spec_dir": "...", "reference_dir": "...", "approval_dir": "..."}`. Only a human edits this file: the hooks refuse the agent's writes to it. A value of the wrong type or an unknown key is refused with a message.

| Key | Type | Default |
|---|---|---|
| `model_globs` | list of text | `*.fbx *.glb *.gltf *.blend *.obj` |
| `exclude` | list of text (a folder name; a name with no `/` or `.` means that folder) | `node_modules/ Library/ Temp/ .git/` |
| `review_dir` | text | `docs/art/reviews` |
| `production_paths` | list of globs (a glob with `/` also matches at the repo root) | models, audio, `*.anim`, `*.bvh`, shaders, materials, layered images, and art folders |
| `production_exclude` | list of globs | `*.meta`, `docs/*` |
| `producer_commands` | list of regular expressions | `blender`, and `forma eval` with `--out`, `--render` or `--draw` |
| `source_paths` | list of globs | code and data files |
| `checks` | list of `{command, pass, fail}` (regular expressions) | none |
| `gated_commands` | list of regular expressions | none |
| `clip_review_views` | list of text | none |
| `anim_globs` | list of globs | see "Frame sheets" above |
| `spec_dir`, `reference_dir`, `approval_dir` | text | `docs/art/specs`, `docs/art/reference`, `docs/art/approvals` |
| `doc_check`, `doc_check_paths` | text, list of globs | none, `docs/**` and `**/*.json` |

Doc-drift check: add `"doc_check": "<shell command>"` (run from the repo root through the shell, 20 s timeout; it runs whatever the committed `.art-pipeline.json` says, so read that file before opening a repository you do not trust) and
optionally `"doc_check_paths": [...]` (fnmatch on repo-relative paths, default
`["docs/**", "**/*.json"]`). At Stop it runs only when this session changed a model or a matching
path. Non-zero exit blocks with the last 20 lines of output; a timeout fails open with a
systemMessage; not configured is silent. It shares the loop guard (key `doc_check`) and shows in
`review.py status`.

Loop guard: the 3rd consecutive block for the same unmet set releases the stop with a loud
`UNREVIEWED models` systemMessage. Fail modes: start loud, seen never blocks, gate fails open
loudly.

## Off switch

`ART_PIPELINE=off` (set by the human in the environment Claude Code starts in) - the gates say
they are off and do not check. `ART_PIPELINE_PYTHON` picks the
interpreter, `ART_PIPELINE_DEBUG=1` traces `run.sh`.

## Unattended (overnight) mode

For a run with nobody there to approve anything, start Claude Code with
`sh "${CLAUDE_PLUGIN_ROOT}/scripts/overnight.sh"` (arguments pass through to `claude`, so
`sh overnight.sh --yes -p "..."` runs headless; it refuses to start without `--yes`, because it turns permission prompts off, so use a container or a throwaway checkout). It sets `ART_PIPELINE=unattended`, switches every
house-rules feature group off except autosave and handoff, sets `HOUSE_RULES_PROMPT_TIMEOUT=30`, and
starts `claude --dangerously-skip-permissions`.

To switch it on from inside a session instead, type `unattended on` in the chat (`unattended off` to
undo; add `everywhere` for all folders). The house-rules plugin saves the line in
`.claude/house-rules-mode.json` and this plugin reads that file, so one line covers both plugins; do not
commit the file while it says `on`.

With `ART_PIPELINE=unattended` (or the typed line): art needs no approved spec (no refusals, nothing undone, no build
budget), `AskUserQuestion` is refused so nothing waits for a person, and the session is told to log
its would-be questions and choices in `docs/art/UNATTENDED.md`. Still enforced: approvals,
`.art-pipeline.json`, the plugin settings and the ledger cannot be edited, `approve.py grant` and
plugin disable are refused, a forged approval blocks the stop, and models and animation still need
their review sheets. The Stop gate lists the art made without an approved spec for the morning
(`review.py status` shows it as `UNAPPROVED`).

house-rules keeps its destructive-command guard, main-branch guard and credit check, which have no
switch. A prompt one of them raises is refused after 30 seconds and listed under "Waiting on you".
Run overnight on a throwaway branch or a clone: bypass mode plus no approvals means nothing but
those guards stands between the agent and your files.

Verify: `python plugins/art-pipeline/scripts/verify.py` from a clone of this repository (CI runs it on every pull request and on `main`). Run it before a pull request, bump `plugin.json` and add a `CHANGELOG.md` line.
