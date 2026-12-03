# Editorial experiment

Keep two existing channels and existing render frequency. Rotate town stories, world rules, kingdom stories, power archive and fair-play mysteries within the original channel. Use original characters and locations. Anime remains evidence-led commentary.

For each rendered candidate, review visual continuity, factual support where applicable, originality, audio, captions, and complete payoff. Reject failures. Do not publish from this draft.

After release approval, compare formats using engaged views, average percentage viewed, subscribers gained and returning viewers over comparable seven-day windows. Require at least five published examples per format before making directional decisions; small samples are not proof. Keep experimentation separate from production. No fake engagement, new paid services, or automatic new channel creation. Analytics ingestion and persistent world assets are future work, not implemented here.

Before merging: populate reviewed anime topic packs, run CI, review dry-run videos, verify free-service terms and existing publishing controls.

## One experiment at a time

Record the proposed change, strongest objection, control, primary measure and decision before rollout. Compare Shorts of the same format, with similar length and posting windows. Change one element at a time. Use actual YouTube results and write `unmeasured` if analytics are missing.

Example: compare a five-second opening with a two-second opening on original town Shorts. Use the percentage who chose to view rather than swipe away as the primary measure and average percentage viewed as a guardrail. Record the date range, video IDs, sample sizes and values for both groups. Keep the change only if the result is useful and repeatable. Put the result and rollback instructions in the PR for the weekly review.

## First-frame test across platforms

Use the same clean vertical render on each platform. The first frame and the first spoken line should make one promise. Show the object or decision immediately. Keep the camera on the cause when a scene explains a mechanism. Change the shot when the viewer learns something new. End once the opening question is answered and the audience sees the consequence.

MrBeast's baguette Short makes the challenge easy to repeat and builds toward proof that it happened. Zack D. Films' drywall-anchor animation uses changes in the object to explain the result without a spoken introduction. Apply those techniques to original stories and sourced explanations.

Use `social-caption.txt` from the render artifact for Reels or TikTok. It contains the premise, relevant tags, and any source or AI disclosure text. Apply the platform's native AI disclosure where applicable. Keep the longer story in `story.txt` for editorial review.

Record one row per post after seven complete days. Compare within each platform and format using the same measurement window and similar durations. Leave missing metrics blank. Use the channel's 24.6% stayed-to-watch result from Nov 3–30, 2026 as context. Use same-format historical controls for the actual comparison.

| Platform | Opening measure | Payoff or sharing measure |
| --- | --- | --- |
| YouTube Shorts | Stayed to watch | Average percentage viewed |
| TikTok | Early retention where available | Watched full video rate |
| Instagram Reels | Average watch time at comparable lengths | Shares divided by accounts reached |

Use at least five comparable posts per group before drawing a directional conclusion. Change one variable in the next test. Review where viewers drop, whether the title promised the right thing, and whether the final shot delivered it. When Trial Reels is available, record it as a separate group because the initial audience differs.

Sources

- [YouTube Shorts discovery signals](https://support.google.com/youtube/answer/11914225)
- [TikTok recommendation signals](https://support.tiktok.com/en/using-tiktok/exploring-videos/how-tiktok-recommends-content)
- [Instagram Trial Reels metrics](https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers-first-see-what-perfoms-best/)
- [MrBeast's baguette Short](https://www.youtube.com/shorts/se50viFJ0AQ)
- [Zack D. Films drywall-anchor breakdown](https://shorti.ai/en/v/instagram_Df0Dqm8PtcQ)

## Check action against narration

Review the video with sound off first. At the time of each spoken action, check that the right character, object, and location are visible. Check the start and end of motion where it matters. A readable caption and a decodable video are separate checks from seeing the action.

An authored storyboard in `editorial_reserve.json` specifies the setting, supported action, and cast for every scene. Keep the same named character across scenes. Check the rendered action and its timing before release, especially on the opening and payoff. A failed authored animation fails rendering instead of switching to generic stills. The production artifact includes its animation specification for diagnosis.

References

- [Pixar in a Box on visual language](https://www.khanacademy.org/humanities/hass-storytelling/storytelling-pixar-in-a-box/storytelling-pixar-in-a-box/ah-piab-visual-language)
- [Walt Disney Animation Studios on staging](https://cdn.disneyanimation.com/uploads/publications/SIGGRAPH_2025_The_Art_of_Crowds_Animation.pdf)

## Town pilot

The regular render check chooses the same reviewed town storyboard for both voice previews. The manual `historical_town_voice` input runs that storyboard with the earlier Edge voice. If Edge cannot synthesize the script, the preview fails so a fallback cannot be mistaken for the historical narrator. The default render continues to use Kokoro. Compare both exports at the same listening level and check pronunciation, caption timing and speech clarity at phone size.

The daily workflow summary records render verification, quality and a verified public YouTube receipt separately. Use YouTube Studio for viewed-versus-swiped and audience retention. Compare the pilot and earlier town episodes at the same time since publication.

## Town opening comparison

Both drafts use the same 27.49-second historical Edge narration track, captions and story edit. The card-first cut starts at the library counter. The clock-first cut starts with 0.72 seconds of the clock running backward, then returns to the same card shot. The test changes only the opening visual. Use chose to view and three-second retention across comparable releases. Keep both drafts unpublished until deciding how to test the openings publicly.

The caption renderer measures the actual font and reserves space on the right and below the captions. These margins are an internal preview guide. YouTube's placement varies by device and interface.
