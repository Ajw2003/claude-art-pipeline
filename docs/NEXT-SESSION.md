# Next session: restructure art-pipeline (aj's direction, 2026-11-24)

Status (2026-12-06): done in 0.11.0 and 0.11.3. The split into skills and the reviewer agent are built; the decisions are in `docs/6-decisions/Decisions.md`, the day-by-day record in `docs/5-today/Today.md`. This page is history only; nothing below is still to do.

aj asked that the next session picking up art-pipeline changes do these two things:

1. **Split it into separate skills.** The parts are not inherently linked. Today one `art-pipeline` skill
   holds the brief, spec and approval steps, model building, rigging, clip authoring, engine import and the
   Unity/Blender frame-sheet comparison. Each should be its own skill that can be used alone; the
   `angle-review-sheets` skill on branch `AjsAgent/angle-review-skill` is already one such piece.
   Done: the matched Unity/Blender frame-sheet comparison is now the `frame-sheet-compare` skill
   (0.10.0, aj asked for it 2026-11-24).
2. **Reviews by a separate agent.** Every review (model sheets, frame sheets, the compare pages) is done by
   a separate reviewer agent with fresh context, as the house-rules design loop will soon do, so the
   verdict is unbiased and judged against stated objectives, not by the agent that made the art.

(History: aj approved the cut on 2026-11-24, see `docs/6-decisions/Decisions.md`.)
