# Changelog

## Unreleased

- The art gate now accepts generated reference beside real reference (aj's answers: API key, default views, one real image required). A reference whose `source` starts `generated: <model>` needs its `<image>.prompt.txt`, a part with only generated images is refused, sound cannot be generated, and the review sheet marks generated images GENERATED (`artlib._check_part`, `sheet.py`, `spec-template.md`, `art-brief-spec`). New `scripts/generate_reference.py` makes one image per view (front, back, left, right, three-quarter, top) and per key pose with a Gemini image model and appends the spec entries. `verify.py` is 177 checks, all passing. Not run: a real image request (no API key yet); the model name `gemini-2.5-flash-image` is unverified. Proposal page: `docs/plans/generated-reference-proposal.html`.
- Added Forma (0.12.0). New skill `forma` (`skills/forma/`: `SKILL.md`, `references/forma-pipe.md`, `references/recipes.md`, and your three source documents kept whole in `references/upstream/`) and four slash commands in the new `commands/` folder: `/art-pipeline:forma-setup`, `forma-check`, `forma-build` and `forma-export` (the skill itself is `/art-pipeline:forma`). A `forma eval` that writes a file (`--out`, `--render` or `--draw`) is now a default build tool in `artlib.DEFAULT_PRODUCERS`, so the approval gate refuses it with no approved item, charges it to the item named in the command, and leaves `forma spec`, `forma lint`, `forma inspect` and a dry `forma eval` free. The front door, `model-build` and the README point to it. Seven new checks in `verify.py` (173 checks), and the producer rule was shown to fail when removed. Not run: Forma itself (this session's sandbox refused to execute the npm package), so every command in the skill comes from the supplied documents and the package's published metadata (`forma-3d` 0.4.5, binaries `forma` and `forma-3d`); first real run is `/art-pipeline:forma-setup`.
- Ran the Blender scripts for real, on a small rigged test model made with `bpy` 5.0.1 (Python 3.11, Linux): `setup_bpy.sh` built its private environment; `render_views.py` rendered four views and `stats.json` (exit 0); `blender_frame_sheets.py` (Cycles) wrote a frame sheet that shows the rest pose and the tilting clip, plus `_rest.json` (exit 0); `angle_sheets.py` wrote the index, a strip and a video, ending `RESULT Hero: 24 frames, 1 clips, 1 videos` (exit 0). `angle_sheets.py` needs `libegl1` on a bare Linux box. Still untested: the Unity files, Windows, partial `--only` runs, the Humanoid-style clip retargeting, and a clip file with a different rest pose.
- Review follow-ups, second batch (aj's choices from `docs/5-today/audit-choices.html`): `verify.py` now runs each section on its own (`run_sections`), so an unexpected error is reported as a failed check naming the section and the later sections still run (tested by injecting a crash; 166 checks); the `marketplace.json` plugin description is one short sentence instead of a copy of `plugin.json`'s (the contact email is untouched until aj gives the one to use); `model-build/SKILL.md` says the project supplies its own generator and validator and lists what the review-sheet caption really prints; CI also runs `verify.py` on `windows-latest` (allowed to fail until its first real run) and now runs on pushes to `AjsAgent/standalone`, the default branch, instead of the nonexistent `main`. No LICENSE added, by aj's choice.
- Review follow-ups after pull request 21: a rest-pose comparison older than the clip file it covers is refused at the Stop gate (`artlib.rest_pose_problems`, new check, 166 checks); `verify.py` no longer shadows `spec`, and its docstring names the numpy and Pillow need; README recommends a `.gitattributes` line for approval files. Not done: wrapping each `verify.py` section so one error does not stop the run (it still reports where it stopped), the MCP-tool matcher, and the low findings of batches 6 to 10.
- Opened pull request 21 into `AjsAgent/standalone` (the repo has no `main`) with the review fixes, and wrote `docs/5-today/handoff-review-fixes-remaining.md` for the work still open. Documentation only; `verify.py` still passes 165 of 165.
- Added a whole-repo review report in `docs/qa/review-claude-art-pipeline-2026-12-06/` (`report.md`, with one file per batch under `parts/`). All 24 batches are reviewed; it proposes fixes and changes nothing in the plugin.
- Fixed (review finding, highest priority): a SessionStart caused by `resume` or `compact` no longer wipes the session ledger in `plugins/art-pipeline/scripts/hook.py`, so an uncommitted approval and the record of models already made survive; `startup` and `clear` still begin fresh. New check in `verify.py` (130 checks).
- Fixed (review finding, second priority): `approve.py grant` works on Linux and macOS. It opened `/dev/tty` with mode `r+`, which those systems refuse, so the human approval route always said "needs a real terminal"; it now opens the terminal for reading and writing separately. New check drives `grant` through a real pty (131 checks).
- Fixed (review finding, third priority): the agent can no longer switch the approval gate off by writing the house-rules switch file; `hook.py` now refuses Write, Edit and Bash commands that touch it. The typed switch is still read from the repo folder (only aj's typed message writes it). New check (132 checks).
- Fixed (review finding, fourth priority): a Bash command starting with `git` no longer skips the whole guard. `hook.py` now judges each part of a compound command, so `git status && echo {} > .art-pipeline.json` is refused while `cd <repo> && git add <approval>` is allowed. Two new assertions in the existing `verify.py` check (132 checks).
- Fixed (review finding, fifth priority): a working directory that is a symlink to the repo no longer skips the file-tool protections. `hook.py` now resolves the written path and the repo root with `os.path.realpath` before comparing. New check (133 checks).
- Fixed (review finding, sixth priority): approvals and specs no longer read as forged or changed on a checkout that rewrites line endings to CRLF (Windows `core.autocrlf`). `artlib.py` now compares hashes with CRLF read as LF (`sha_text`, `same_text`) in `human_granted` and the spec check. New check (134 checks). Not done: shipping a `.gitattributes` for the approval folders.
- Fixed (review finding, seventh priority): `review.py status` printed a forged approval as PASS; it now prints BLOCK, as the Stop gate does. New check (135 checks).
- Fixed (review finding 6): when git is missing, hangs or refuses a repo, the plugin now says so instead of quietly switching itself off; only "not a git repository" stays silent. Every git call times out after 20 s (`artlib.GIT_TIMEOUT`). New check (136 checks).
- Fixed (review findings 7, 13, 21): top-level art folders such as `textures/` and `sprites/` are now gated like nested ones; a `.art-pipeline.json` with a text value where a list belongs, an unknown key or a non-object is refused with a message (it used to be read one letter at a time or ignored); an `exclude` entry without a slash or dot names a folder, so `build` no longer excludes `buildings/`. Three new checks (139 checks).
- Fixed (review findings 9, 14): `approve.py status` and `review.py status` judge committed approvals against HEAD when there is no session ledger (a fresh clone no longer reads them as forged) and count builds from the repo's build file too; both scripts write UTF-8 so a non-ASCII item name no longer crashes them on an ASCII or cp1252 pipe. Two new checks (141 checks).
- Fixed (review finding 10): in a repo with no commits at session start, a model committed during the session still reaches the Stop review. `head_sha` returns git's empty-tree hash instead of an empty text, and `own_commit_files` reads the whole log from it. New check (142 checks).
- Fixed (review batch 14): the Stop hook timeout is 90 s and the in-code check timeout 20 s, so a slow check reports "not checked" instead of being killed (SessionStart 30 s); the PowerShell tool is guarded and watched like Bash; with no Python, `run.sh pre` says art writes are not checked; an unusable `ART_PIPELINE_PYTHON` is named at session start (a path with a space now works); the Stop block lists at most 8 files; `art-reviewer.md` no longer contradicts itself, writes crops to temp and handles no objectives; `plugin.json` wording and metadata corrected. Three new checks (145 checks).
- Fixed (review batches 3, 4): CI installs numpy and Pillow so the compare check really runs, and `verify.py` now fails when it cannot run it under `CI`; the workflow pins Python 3.13, has read-only permissions, a 10-minute timeout and no duplicate push-and-PR runs; a root `.gitignore` ignores `__pycache__/` and `*.pyc`, and the six tracked `.pyc` files are untracked (still on disk). Not verified: a real CI run.
- Fixed (review batch 17): `run_all.py` refuses a misspelled `--only` name, refuses `--skip-done` with `--clips`, counts a run that rendered zero clips as FAIL, exits non-zero when the review page fails, and reads a BOM config; `review_page.py` names and skips a `.json` that is not a character index (exit 1), escapes character names in the page and has a clipboard fallback. Two new checks (147 checks).
- Fixed (review batch 16): a spec text containing a carriage return no longer makes the review sheet permanently stale (`sheet.py`, `approve.py` read and write with no newline rewriting); a reference file the human cannot see on the sheet (pdf, gif, svg) is refused by spec validation, and an unsupported file is no longer base64-read; `angle_sheets.py` (read, not run under Blender: syntax only) exits when no clip was rendered, removes the previous index first so a failed re-render is not shown as current, creates `--out`, checks ffmpeg up front and its exit code, names `--only` names that matched nothing, and reads a BOM config. Two new checks (149 checks).
- Fixed (review batches 7, 8, 18, 19): two blank frame sheets now FAIL `compare` (they scored a perfect 1.000); a rest-pose comparison that compared 0 bones is a problem for `review.py frames`; `frame_sheet_pages.py label` and `pages` skip a sheet with no picture and say so (only `probes` runs from JSON alone), refuse mixed cell sizes, out-of-range `--frames` and duplicate clip labels, and name missing numpy or Pillow; `unity_frame_sheets.sh` checks the project, the unity CLI, option values and numpy/Pillow before creating anything, retries a busy Editor, and fails when nothing was rendered or the loop ran out; `blender_frame_sheets.py` works without `--` args, picks a valid EEVEE name per Blender version, warns when 0 bones were compared or two actions share a label. UNTESTED: the C# edits in `unity_frame_sheets.cs` (invariant-culture numbers, FAIL on no entries, no prefabs, no clips, steps below 2, only the first `=` splits an entry, JSON-safe names) and the Blender edits (no Unity or Blender here; Python syntax checked). Five new checks (154 checks).
- Fixed (review batches 20, 21): `render_views.py` clears the previous run's views first, fails unless Blender reports FINISHED, validates `--background` and Pillow before rendering, and shows the real import error (read and syntax-checked only: no Blender in this session); `review_sheet.py` refuses views of different sizes, reads a bad concept or `stats.json` with a message instead of a traceback, keeps concept transparency and EXIF orientation, and warns on stderr when there is no concept or no stats; the rest-pose check also refuses a comparison with 0 bones and bones present in only one rig unless `--rest-ok` explains; `setup_bpy.sh` installs bpy into a private virtual environment with a pinned range (not run: it would install packages), and the model-build commands use the `BPY_PYTHON` it prints. One new check (155 checks).
- Fixed (review batch 21): a rest-pose comparison made with `--max-deg` above 5 is refused by the frame-sheet review (it emptied the mismatch list); a clip folder at the repo root such as `animations/` is gated (covered by the earlier glob fix). One new check (156 checks).
- Fixed (review findings 11, 12): a burst of Reads recorded at the same moment are all kept (a lock file around the ledger update, stale locks taken over after 10 s, a rename retry for Windows); a producer such as Blender run inside `bash -c`, `sh -c`, `eval`, `find -exec` or `xargs` is refused like a bare one (`find`, `sed` and `awk` only count as read-only without `-exec`, `-i` or `system(`). Two new checks (158 checks). Windows rename retry is read from code, not run.
- Fixed (review findings 16, 17, 22): the approval question must be exactly the text and options `approve.py check` prints (the agent cannot reword what the human sees); `overnight.sh` refuses to start without `--yes` or `ART_PIPELINE_I_UNDERSTAND=1`, says it turns permission prompts off, and checks `claude` is on PATH; session start saves a bare ledger before scanning dirty art, so a slow scan that is killed still leaves the session armed. Two new checks (160 checks). Not done from the review: findings 18, 19, 23 and 24 of batch 15.
- Documentation fixes from the whole-repo review: README status, needs, config table and review-gate wording; CHANGELOG structure; Today, handoff, NEXT-SESSION and Decisions refreshed; proposal page banner; example paths anonymised; .pyc files untracked.
- Undoing art a command made without approval now puts back the version the person had uncommitted when the session started, not the last commit (review batch 15 finding 18).
- A review sheet opened in another registered repo is now recorded in that repo's ledger, so its sheets no longer read 'not opened' (review batch 15 finding 19).
- approve.py grant no longer fails or hides the written approval when one session ledger is unreadable: it names the bad ledger and tells the human to commit the approval before starting Claude (review batch 15 finding 23).
- verify.py: scratch repos ignore the user's git config and any outer GIT_DIR, a failed git call prints git's own message, an aborted run says which check it stopped after, and the doc_check timeout test no longer needs a Unix sleep command (review batch 16 findings 20, 22 partly, 23).
- angle_sheets.py: a partial --only run keeps the other clips and their numbering, clip names are made file-safe, the agent turn of the last clip no longer leaks into the next file, unused agent_yaw keys and a missing AGENT_YAW are reported (Blender part UNTESTED, syntax-checked only). angle-review-sheets SKILL.md: runnable commands with the BPY_PYTHON interpreter, an --out warning, and the step that records the verdict with the gate (review batch 16 findings 2, 7, 13-16, 18).
- angle_sheets.py: exactly-one-armature and visible-mesh checks, rig-mismatch exit with bone names, meshes inside a clip file hidden, sorted model glob, cached font with a size-honouring fallback and a NOTE, frame rate from config or the scene (Blender part UNTESTED, syntax-checked only) (review batch 16 findings 8, 10, 11, 12, 17).
- Skill pages: art-pipeline front door (no stale references/scripts claim, UI art no longer excluded, every config key named, engine step Unity only), engine-import animation preprocess guard, frame-sheet-compare plugin-rooted commands, python3, --python-exit-code 1 and a no-GPU note. blender_frame_sheets.py: --steps mismatch and below 2 exit, same-named takes no longer renamed .001, lights/cameras in the model file removed, missing probe bones reported (Blender part UNTESTED) (review batch 18 findings 2, 3, 5, 7, 8, 9, 12, 13, 15).
- Frame-sheet compare now fails when frame_camera.txt changed between the Unity and Blender renders: both write a fingerprint of the file (the Unity C# and shell part is UNTESTED, the hash agreement was checked by hand) (review batch 18 finding 11).
- review.py takes --seen-file so a reviewer's quotes, backticks and $ survive recording; reviewer-agent SKILL.md uses it, names the reviewer agent type, treats any NOT SEEN line as a fail, says what to do when the agent type is missing, and states the trust limit. rig-and-clips SKILL.md defines the clip manifest shape; engine-import template notes the root bone and URP order check; model-build setup path rooted (review batch 18 14, batch 20 13-16).
- verify.py: stale-file checks wait for the file system clock instead of a 20 ms sleep, and the gate helper raises when the gate hit an internal error so an absence-only check cannot pass on a failed-open gate. render_views.py: positive-number options and clearer light variable names (UNTESTED under Blender) (review batch 16 21, 24; batch 20 17).
- frame_sheet_pages.py exits 2 when it could not run (exit 1 stays for a failed comparison) and notes older compare pages left from an earlier run; frame-sheet-compare SKILL.md documents both and the pivot-at-the-feet precondition (review batch 19 15, 16, 19).
- model-build example review sheets downscaled from 3544 px to 1772 px wide (5.7 MB to 1.7 MB); the full-size originals stay in git history (review batch 19 finding 22).
- Handoff note refreshed: where it stands and the remaining small items.
- Handoff for the review fixes still open (docs/5-today/handoff-review-fixes-remaining.md): untested Blender and Unity parts, remaining findings, and decisions for aj.

## 0.11.3 - 2026-12-01

The Stop gate no longer blames a session for files it did not write.

- **Unity `.meta` files are the Editor's unless this session wrote them.** The Editor rewrites them on every import in
  whichever checkout is open, so five `Animations/*.fbx.meta` files kept blocking a session that never touched them.
  A `.meta` is now listed only when this session wrote it with Write or Edit; a Bash call no longer claims one.
- **A ledger with stray characters after its closing brace is read, not refused.** Two sessions writing one ledger at
  once left `{...}garbage`; the unreadable ledger lost its claims and its files were blamed on the other session.
- **Ledgers and the repo registry are saved by rename**, so a second writer never leaves half a file.
- **The unattended notice lists eight files and a count**, not every material and script.
- Three new checks in `verify.py` (at the time the run printed 125 of 126 with "run.sh start with a real interpreter" failing, as on 0.11.2; that count was never explained and `verify.py` now passes every check on Linux, see Unreleased).

## 0.11.2 - 2026-11-25

Art is now tied to the session that made it. Working on a castle no longer gets the loot session's models listed,
blocked on, or undone, even when both sessions use one repo.

- **Each session records the files it made.** The ledger has a `mine` list: the PreToolUse hook adds the file of
  every Write or Edit, and the PostToolUse hook adds every file a Bash command changed.
- **Another session's files are left out.** The Stop gate (`evaluate`) and the undo step after a Bash call skip
  any file another session in the repo claimed and this one did not. A file both sessions wrote stays in both.
- **A human grant by one session is not "forged" in another.** The approval check now accepts a grant recorded in
  any session's ledger of the repo, so a second session no longer undoes the first one's approval.
- **A build count is only this session's to commit.** The "commit your `.builds` file" block applies only to
  approvals this session actually built under.
- Known limit: two sessions whose Bash commands run in the same second can both claim a file the other made.
  Four new checks in `verify.py` (122 in all) cover two sessions in one repo.
- **The version number now says 0.11.2.** The 0.11.2 code and this entry were merged (PR #17) with `plugin.json` still
  at 0.11.1, so the marketplace never offered the update.
- **Merging or pulling another branch no longer lists its art.** `changed_files` used `git diff --name-only <start>..HEAD`,
  so after a merge, every art file the other branch carried looked like this session's work (PlunderSpell: a merge of 2154
  commits listed 6112 files, 919 of them art, and blocked the stop; the commits this session made were 8 files, no art).
  It now counts commits on the session's own line of history (`git log --first-parent --no-merges`) made after the session
  began. The ledger gets a `began` time; a ledger without one keeps the first-parent rule and no date test. Four new checks
  in `verify.py` (126 in all) cover a merge, a fast-forward pull, the session's own commit after a merge, and an old ledger.

## 0.11.1 - 2026-11-25 (first published as 0.10.1 in commit 9fda388)

From PlunderSpell, where the Stop gate listed about 60 art files (controllers, clip `.meta` files, models) that the
session never touched and blocked the stop on them, over and over.

- **The gate lists only what this session changed.** `evaluate` now drops every art file that was already dirty at
  the session's start and is byte-identical now (the `known` list the SessionStart hook always recorded, which only
  the undo and build-count code used). A file that changes again afterwards, or is made afterwards, is still listed.
- **A repo first used mid-session gets a baseline.** Running a command in, or editing a file of, another repo
  (another checkout or worktree) used to give it no ledger, so all of its dirty art read as this session's. The
  PreToolUse hook now records that repo's dirty art when it first registers it, before the command runs.
- **`baseline` is kept apart from `known`.** `known` also holds art built under an approval, so using it would have
  hidden that art after the approval was voided (check 51). The ledger now has a `baseline` list that is only what
  was dirty at the start; ledgers from before it fall back to `known`.
- **Windows paths in a command are found.** The hook that works out which repo a command acts in only recognised
  paths starting with `/`, so `python C:/repo/render.py` and Git Bash's `/c/repo/...` were judged by the wrong
  repo's rules.
- **`verify.py` passes on Windows (118 of 118).** It now sets `USERPROFILE` and `CLAUDE_CONFIG_DIR` as well as
  `HOME`, so the real home folder's "unattended on" switch and session registry no longer leak into the tests;
  runs its sample commands in bash with the real interpreter (`cmd.exe` broke `mkdir -p`, and `python3` is a Store
  stub); and names paths with forward slashes. Before this, 15 checks failed on a Windows machine.
- Not fixed: a baseline file that Unity or another tool rewrites mid-session counts as changed again and is listed.
- `verify.py`: five new checks.

## 0.11.0 - 2026-11-24

- **Why edits to the agent did not show up.** An installed plugin runs from a cached copy made at install time, not from the repo, so a repo edit reaches the agent only after `claude plugin update art-pipeline@claude-art-pipeline` and a restart (found in issue #13; the cache held 0.10.0 until the update copied 0.11.0).

- **The `reviewer-agent` skill is sharper.** A reviewer's objectives are now the spec's `check` strings, copied word for word, so two reviewers judge the same thing; the skill also lists the reviewer's four-part reply and says a `VERDICT: fail` is recorded as `--verdict fail` (issue #13).

- **Finding: reviewers disagree on a loose objective.** The real `art-reviewer` graded "the render matches the concept's silhouette and hat" FAIL twice, and a stand-in reading the same file graded it PASS on the same sheet. Objectives given to a reviewer should be measurable (issue #13).

- **The `art-reviewer` agent's output rule is stricter.** Its report must be exactly the four parts, with no opening sentence and no `Commands run`, `Files written` or `Could not do` sections (seen in its first trial, issue #13). A second and third trial still added process notes, but a check showed the running agent did not contain the new sentences (agent files are read when the session starts), so those trials tested the old wording. The verdict line is now stated to end the reply. A stand-in run (a general-purpose agent told to follow the file text from disk) obeyed the new rule: no extra sections. It is not the real agent, so a new session must still try that.


- **`--reviewer NAME` on `review.py record`, `clip` and `frames` (issue #13).** The record stores the reviewer
  and the sha256 of each sheet; an empty name is refused. For a record with a reviewer the Stop gate no longer
  asks that the sheet was opened (Read) this session, but still needs a pass verdict, a record newer than the
  change, an existing sheet, and a sheet whose current sha256 equals the recorded one (a record with no
  recorded hash is refused too). A record without a reviewer keeps every check. `review.py status` prints
  `[reviewed by NAME]`. Four new `verify.py` checks: 113 of 113.

- **`art-pipeline` is a front door (issue #14).** `skills/art-pipeline/SKILL.md` shrank from 212 lines to
  about 60: rule one, rule two, the stage map and a pointer to every stage skill. `references/stages.md` and
  `references/tooling-and-traps.md` are deleted; every part of them already lives in `art-brief-spec`,
  `model-build`, `rig-and-clips` and `engine-import`. Plugin version raised to 0.11.0.

- **`art-reviewer` agent for art and visuals** (`agents/art-reviewer.md`, issue #13). A copy of the house-rules
  `reviewer`, kept read-only and findings-only, retuned for pictures: modes `sheet`, `frames`, `angles` and
  `motion`; opens every image beside its reference; one `O<n>: PASS|FAIL` line per objective in the shape the
  visual loop uses; `NOT SEEN` is never a pass. Loads in a new session. The `reviewer-agent` skill now spawns it.

- **art-pipeline is being split into single-purpose skills (issue #8).** Four new skills each work alone:
  `art-brief-spec` (stages 0 to 3 and 8), `model-build` (stage 4), `rig-and-clips` (stages 5 and 6) and
  `engine-import` (stage 7, a project-agnostic Unity importer pattern). `angle-review-sheets` is merged in beside
  `frame-sheet-compare`. Files moved with `git mv`; links fixed; `verify.py` stays at 109 of 109. `art-pipeline`
  still holds the moved text until it is slimmed to a front door. Plan: `docs/plans/split-art-pipeline-proposal.html`.

## 0.10.0 - 2026-11-24

- **`frame-sheet-compare` is its own skill.** The Unity/Blender frame-sheet renderers, `frame_camera.txt` and
  `frame_sheet_pages.py` moved from `skills/art-pipeline/scripts/` to `skills/frame-sheet-compare/scripts/`, with
  their own SKILL.md (steps, why the comparison is controlled, the renderer traps). The art-pipeline skill and the
  Stop gate's hint point there; the gate itself is unchanged. First step of splitting art-pipeline into one skill
  per operation (docs/NEXT-SESSION.md).

## 0.9.0 - 2026-11-24

From PlunderSpell's Generic-rig check, where the Unity and Blender frame sheets of the same clip file
could not be compared: Blender's side view showed the model's other side, its lens was 40 degrees
against Unity's 30, its camera sat lower, its rows were in another order and it sampled other moments.

- **One camera for both renderers**: `scripts/frame_camera.txt` holds the field of view, pitch, yaws,
  framing, background, ambient and lights; `unity_frame_sheets.sh` copies it into the Unity config and
  `blender_frame_sheets.py` reads it, turned into Blender's axes. Blender now renders with EEVEE, the
  Standard view transform, two shadowless suns and the flat ambient, so the two sheets look alike.
- **`blender_frame_sheets.py --match <Unity raw .json>`**: the Unity sheet's framing height, row order
  and loop flags. Both renderers sample on whole keys.
- **`frame_sheet_pages.py compare`**: Unity, Blender and the two silhouettes laid over each other for
  every row, each cell scored (share of each silhouette within 2 pixels of the other); one RESULT
  line per clip, exit 1 under `--min-overlap` (default 0.95). Matched sheets score 0.99 or more.
- Unity trap fixed: URP previews a portrait target with the field of view across its width, so every
  Unity sheet drew the model at three quarters of its size. Portrait cells now render square and crop.
- `verify.py`: 109 checks.

## 0.8.0 - 2026-11-22

- **Unattended mode can be switched on by typing `unattended on`** (the house-rules plugin saves it
  in its `house-rules-mode.json`; this plugin reads the same file, the repo's own beating the Claude
  config folder's). `unattended off` switches it back. `ART_PIPELINE=unattended` still works. The skill
  has an "Unattended runs" section: decide, build and log instead of asking or waiting.
- `verify.py`: 107 checks.

## 0.7.0 - 2026-11-22

- **Unattended mode** (`ART_PIPELINE=unattended`) for overnight runs: art needs no human-approved
  spec (writes and builds allowed, nothing undone), `AskUserQuestion` is refused so nothing waits for
  a person, and the Stop gate lists art made without approval instead of blocking. Approval, config,
  settings and ledger protection, forged-approval blocking and the model and frame-sheet reviews are
  unchanged. `review.py status` shows such files as `UNAPPROVED`.
- New `scripts/overnight.sh`: one launcher that sets this mode, switches house-rules' feature groups
  off (autosave and handoff stay on), shortens its prompt timeout to 30 s and starts Claude Code in
  bypass mode.
- `verify.py`: 103 checks.

## 0.6.0 - 2026-11-17

From PlunderSpell's enemy animation review, where frame sheets of every clip found what every
earlier check passed: weapons on 14 enemies following an empty-handed arm swing, and the Crusader
Boss's clip file exported on another rest pose, his greatsword 65 degrees off in game.

- **Frame sheets are a required step for animation and engine import.** New renderers in the
  skill's `scripts/`: `unity_frame_sheets.sh` + `.cs` (Edit mode, a row per clip, five moments,
  three-quarter and side views, rest pose on top, one entry per Editor call),
  `blender_frame_sheets.py` (the clip file's actions on the model's armature, same layout) and
  `frame_sheet_pages.py` (labels, overview pages, a bone-probe table: the gap between two bones and
  where a prop bone points, Unity beside Blender). The Stop gate blocks a changed clip file,
  controller or clip `.meta` (`anim_globs`) until `review.py frames` records both sheets, newer than
  the change and opened this session.
- **Rest-pose comparison.** `blender_frame_sheets.py` writes `<name>_rest.json`, every bone's rest
  orientation in the clip file against the model's; a bone more than 5 degrees off blocks the record
  and the stop unless `--rest-ok` explains it.
- **Worked example:** `skills/art-pipeline/examples/anim-review/` (now `skills/rig-and-clips/examples/anim-review/`), the PlunderSpell sheets and report.
- `.art-pipeline.json` saved with a byte-order mark now loads (PlunderSpell's had one, and every hook
  failed on it).
- `verify.py`: 95 checks.

## 0.5.0 - 2026-11-17

- **Clip reviews.** New `clip_review_views` and `review.py clip`: when set, a movie or export of a
  clip also needs a passing review that names the clip, lists the required views (a top view shows
  a prop inside the body; a side view cannot), and points at a sheet opened this session and newer
  than the item's last source edit. The checks of 0.4.0 measure; this makes someone look.
- **Naming a build tool is not running it.** Build, check and gated patterns are matched only in
  the parts of a command that run something: quoted text with spaces (commit messages, `-c`
  programs) is dropped, and parts led by `git`, `cat`, `grep`, `sed`, `ls` and other read-only
  programs are left out. `git add Tools/ArtForge/attack.py` had been charged as a build.
- **The build count survives the session.** It was kept only in the session's ledger, so a new or
  restarted session (or a fresh clone) started every budget again. The hooks now also write it
  beside the approval, `<approval_dir>/<id>.builds` (closed to the agent like the approval), the
  budget uses the larger of the two, and the Stop gate asks for the file to be committed.
- `verify.py`: 88 checks.

## 0.4.0 - 2026-11-17

From a live run in PlunderSpell, where a Musketeer reload clip reached the owner's review with the
gun inside the body: the gate checked permission but never the result, and the budget charged
the wrong things without saying so.

- **Checks gate movies, exports and the stop.** New `checks` (verification commands with pass and
  fail patterns) and `gated_commands`. A check is never a build; its verdict is kept per item with
  a fingerprint of the item's source files. A gated command is refused unless every item it names
  has a passing check newer than its last edit; the Stop gate blocks while a changed item has none.
- **Editing source is not a build.** New `source_paths` (default code and data files): a Bash edit
  of an approved item's source no longer spends its budget. In that run every `sed` of the clip's
  code was charged, so most of the aim's 13 "builds" were edits, while the same edit made with the
  Edit tool cost nothing.
- **Every charge is reported**, after the command and in the refusal when a budget is spent, so
  the agent never has to guess what was counted. (It guessed "checks count" and then skipped them.)
- Found by testing 0.4.0 live in a session, all fixed:
  - **A command was judged by the wrong repo.** Hooks took the repo from the session's working
    directory when the call started, so `cd other-repo && render movie` ran under the first repo's
    rules (none) and was let through; a Write to an art file in another repo was never gated, and
    the Stop gate only looked at the working directory. Now `pre` and `after` act on every repo a
    command can reach (its `cd`/`pushd`/`git -C` targets and the repos of the absolute paths it
    names), a written file is judged by its own repo, and the Stop gate also checks every repo the
    session worked in from outside (a per-user list in `~/.claude/art-pipeline/`, protected).
  - **A failing check left no record.** Claude Code runs no PostToolUse hook for a command that exits
    non-zero, so a failing check never reached `after`, and an older pass could stand. A check now
    marks its items "pending" before it runs; only a passing output turns that into a pass.
  - **A pass on one clip unlocked another.** Verdicts are per item, and an item can have many clips.
    A movie or export now needs a passing check that named everything it names (paths, flags,
    numbers and pipes ignored).
- `verify.py`: 79 checks.

## 0.3.1 - 2026-11-17

- A build is charged once per tool call even when the plugin is installed twice (user and project
  scope, as in cloud sessions that install it from a setup script), so the last build of a budget
  is no longer refused by the second copy. `verify.py`: 63 checks.

## 0.3.0 - 2026-11-17

- A spec can cover several items (four enemies of one Age, say), each with its own real-world
  reference for every part it makes: model, animation, texture, sound. Budgets and unlocking are
  per item.
- `approve.py check` writes a review sheet, `docs/art/specs/<id>.sheet.html`: the same layout every
  time, reference shown large, at most three checks per part, fixed text limits. The approval
  question is short and points to it; the hooks refuse a question whose sheet is missing or edited.
- New `PostToolUse` (Bash) hook: art a command makes outside an approval, and approval files no
  human wrote, are put back right after the command (a copy is kept). Builds by tools missing from
  `producer_commands` still spend the budget.
- The plugin's settings files and the session ledger are protected; `plugin disable` is refused;
  a forged approval blocks the stop every time.
- `verify.py` grows from 53 to 62 checks.

## 0.2.0 - 2026-11-17

- Approval gate: no art asset of any kind (model, animation, VFX, SFX, music, texture, sprite, UI
  art) can be written or built until a human approves a spec with real-world reference. New
  `PreToolUse` and `PostToolUse` (AskUserQuestion) hooks, `scripts/approve.py`, and
  `references/spec-template.md`.
- Each approval carries a build budget; when it is spent, builds and edits stop until the human
  approves again.
- The skill puts reference before concept, and animation takes its motion from mocap or reference
  frames, never from reasoning.
- `verify.py` grows from 29 to 53 checks.

## 0.1.2 - 2026-11-16

- The skill is project-agnostic. The repo stands as its own marketplace.

## 0.1.0 - 2026-10-08

- Stop-hook review gate, render and review-sheet scripts, the skill and its references.
