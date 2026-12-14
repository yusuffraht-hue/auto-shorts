# In This Town: reviewed stories, not repeatable plots

Dream realms, anime-style companions, cultivation and pets are examples only.
Each episode needs a new idea. A single rule is usually enough. Generate six
different loglines, compare with what is published or queued, and reject lazy
endings and dramatic ideas the renderer cannot show. Zero winners is valid.

Each winner starts with a visible promise, gives the lead a problem worth
solving, makes the lead choose or do something that matters, and ends with a
visible consequence that resolves the problem. Do not introduce a surprise
power at the end.

## Review and release

1. Append the script to the Town reserve on a review branch. Run the existing
   render-only check on that exact candidate and inspect the resulting Short.
   Town review previews use production animation dimensions and cannot
   produce an upload manifest or save episode history.
2. Verify the first second, decision/action and ending with sound muted.
   Prefer a real gesture or prop state change over zooming an idle avatar.
   If any beat fails, keep it out of production and fix or reject it.
3. Add a `town_review` object to the candidate. Fill `story_sha256` via
   `town_story_gate.fingerprint(candidate)`; `render_sha256` from the
   `town_render_sha256` in that run’s reviewed `quality-report.json`; `scores` with integer scores 4–5
   in premise, hook, stakes, agency, payoff and renderability; `beats` with
   specific setup, problem, choice, consequence and ending summaries;
   `render_run` with the actual GitHub Actions run; and `visual_evidence` with
   hook, action and ending entries, each with numeric `second` and `observed`.
   Never set it based on just the script, a tool's score, or another render.
4. The existing Town slot can select unused reviewed candidates. If none
   qualifies, skip. The Town slot must not fall back to stills. All existing
   quota, channel, ledger and publishing checks remain in place.

The gate checks raw story identity and the prepared narration, voice and shot
inputs before accepting a candidate. Upload-description boilerplate is not a
render input. This does not prove two re-renders produce the same MP4. Review
the production-equivalent artifact while it is still available.
