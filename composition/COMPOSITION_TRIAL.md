# Offline combination trial

The five individually reviewed recipes are staged together for a read-only test.
There is no scheduling or publishing integration. This is not a new release
approval and does not replace the exact evidence attached to each draft.

The combined mode fails before a publisher can be constructed unless all of
these are true: `DRAFT_COMPOSITION_ONLY=1`, `LOCAL_MEDIA_ONLY=1`,
`DRY_RUN=true`, and the event is not scheduled. The existing release ledger and
history remain read-only, and proof output does not contain an upload manifest.

The normal reserve order is preserved. Kingdom and Mystery replace the one
exact older title in place; World, Town and Analysis append once. The strict
Town review rule remains active when testing ordinary reserve selection. The
authored Analysis cards require the reviewed source and story. Named previews
fail when the requested reviewed recipe is not eligible; they don't show a
different video under the same test name.

Next gate before proposing a combined GitHub draft: integrate with the exact
main file set; run these five offline formats and unchanged non-authored
paths; confirm full test suite and no writes to publishing workflows. Then
obtain fresh hosted artifacts for the combined code. Do not reuse the old
artifact hash as evidence for a re-render.
