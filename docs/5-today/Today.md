# Today

## 2026-12-06

- Whole-repo review finished (the house-rules review command in codebase mode, Sonnet, high effort): all 24 batches, report at `docs/qa/review-claude-art-pipeline-2026-12-06/report.md` (22 high, 104 medium, 110 low finding bullets). Nothing was fixed; the report only proposes changes. Biggest findings: the art gate's ledger is wiped on compaction or resume (`hook.py:62-71`), `approve.py grant` never works on Linux or macOS (`approve.py:91`), the agent can switch the approval gate off by writing a settings file, CI never installs numpy and Pillow, and several checks pass when nothing was checked. Unverified: anything needing Unity or Windows, and causes the reviewers inferred without reading the generator.

## 2026-11-25

- 0.11.2 version fix and merge fix (PR from `AjsAgent/art-pipeline-0.11.2`): PR #17 landed the 0.11.2 code and changelog but left `plugin.json` at 0.11.1, so the marketplace never offered it; it now says 0.11.2. Also, a merge or fast-forward pull after the session started listed every art file on the other branch (PlunderSpell: 6112 files, 919 art, against the 8 files, no art that the session committed); `changed_files` now counts only commits on the session's own line made after the ledger's new `began` time. `verify.py` 126 checks pass (4 new). Not done: the Stop message still prints every listed file with no cap, which made it 128 KB in that session.
- Stop gate fix (0.11.1, PR #16 on `AjsAgent/gate-baseline-0.11.1`): the gate lists only art changed since the session began, a repo first used mid-session is baselined, and Windows paths in commands are found. `verify.py` was 15 failing on Windows from its own bugs (real home folder leaking in, `cmd.exe`, the `python3` Store stub); it is now 118 of 118 in my run. Not merged, and the installed copy still needs `claude plugin update` and a restart after the merge.

## 2026-11-24

- Fetched the default branch (`AjsAgent/standalone`; this repo has no `main`). It now holds PR #7 and the first split-out skill, `frame-sheet-compare`.
- Merged `AjsAgent/angle-review-skill` into the working branch `AjsAgent/admiring-mccarthy-n6sboz`. The merge was clean: it only adds `skills/angle-review-sheets/`.
- Wrote the proposal page `docs/plans/split-art-pipeline-proposal.html` for the remaining split. It waits on aj's approval and three choices (A front door, B Stop-gate rule for reviewer verdicts, C where the Blender-to-Unity import work lives).
- aj approved the plan with A (keep the front door), B (a `--reviewer` flag) and C (a generalised importer pattern). Issues #8 to #14 were filed, with the three house labels created.
- A builder created `art-brief-spec` (#9), `model-build` (#10), `rig-and-clips` (#11) and `engine-import` (#12). `verify.py` is 109 of 109 in my own run. Six links broken by the moves were fixed (commit `7714249`).
- A second builder is adding the `reviewer-agent` skill and the `--reviewer` flag (#13).
- aj asked for the house-rules reviewer to be extended into a copy tuned for art and visuals. Added `plugins/art-pipeline/agents/art-reviewer.md` (modes sheet, frames, angles, motion) and pointed the `reviewer-agent` skill at it. It loads in a new session, so it has not been spawned yet.
- The `engine-import` C# template has not been compiled: no Unity, `dotnet`, `mcs` or `csc` is on this machine.
- Slimmed `art-pipeline` to a front door (#14) and deleted `references/stages.md` and `references/tooling-and-traps.md`. `verify.py` still passes 109 of 109. The `plugin.json` version bump to 0.11.0 is refused until code edits open.
- Tried to spawn `art-pipeline:art-reviewer`: it did not exist, because only the `house-rules` plugin was installed. After `claude plugin install` it is registered but still not spawnable in this session; agents load at session start. Still unexercised.
- The `--reviewer` flag (#13) is built by a builder: `review.py`, `artlib.py` (`opened_problem`) and four `verify.py` checks. `verify.py` is 113 of 113. By hand I confirmed `record` and `frames` write the reviewer, and an empty name is refused. The `[reviewed by NAME]` status line is unrun, because a blocked test model hid it. Plugin version raised to 0.11.0.
- aj approved the build (`Build plan approved: reviewer-agent`). Logged the decision in `docs/6-decisions/Decisions.md`. Installed the plugin from this repo's marketplace; the agent still needs a new session. A builder is adding the `--reviewer` flag and its checks.
- Ran the agent trial in a new session: `art-pipeline:art-reviewer` followed the O/Mismatches/seen/VERDICT shape, with `NOT SEEN` for the missing objectives, but added extra report sections. Consider tightening "Output, nothing more" in `agents/art-reviewer.md`.
- Tightened the output rule in `agents/art-reviewer.md`: exactly four parts, no opening sentence, no `Commands run`, `Files written` or `Could not do` sections. Not re-run: the agent file loads at session start, so a new session must spawn it to confirm.
- Re-ran `art-pipeline:art-reviewer` with two objectives: it graded O1 FAIL and O2 PASS correctly and kept the taste options inside `Mismatches:`, but still added process notes after the verdict. Added a line to `agents/art-reviewer.md` that the verdict line ends the reply. A third run is pending.
- Asked the running `art-reviewer` whether its prompt holds the new sentence: it answered NO. Agent files are read at session start, so the tightened output rule is untested; trials 2 and 3 ran the old text. A new session must re-run it.
- Stand-in run of the tightened `art-reviewer` text (general-purpose agent reading the file): format obeyed, but it graded O1 PASS where the real agent graded the same sheet FAIL. Reviewer verdicts on a loose objective differ; objectives need to be measurable. The real agent still needs a new session.
- Reviewed the intent of `reviewer-agent`: the spec calls its objectives `check`, so the skill now says to copy those strings word for word, describes the reviewer's four-part reply, and says to record `--verdict fail` when the reviewer fails it. Ran a `--reviewer` fail record by hand: `status` shows BLOCK with "verdict is fail". `verify.py` still 113 of 113.
- Found why the agent never saw edits: the plugin runs from a cached copy (0.10.0). Ran `claude plugin update`, which copied 0.11.0 with the tightened text into the cache. A restarted session should now spawn the tightened agent.
- Started a new session to try the tightened `art-reviewer` agent on a fresh machine (it first checks that the agent is in its list and reports if not; it adds its result here).
