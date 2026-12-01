# November 30 weekly reliability review

Review uses the trailing seven-day window ending December 1 around 04:06 UTC (November 30, 23:06 EST). Applies the ManaIntel source-review and publication skills. This is operational evidence, not independent source certification.

## Before the bounded recovery

Thirteen episode attempts: seven new validated usable results, three failures and three retained old publications. Four initial attempts yielded three usable results; six retries yielded four; three forced cleanups preserved existing picks and are not counted as recoveries. No unexplained new empty extractions. All seven usable results have observed durable persistence and successful Pages jobs.

Since 0.5.36, all three initial attempts and all four ordinary retries produced usable publications: BB728 six picks, BB649 three, BB648 four; FF541 four, BB727 five, BB652 four and FF477 two. FF477 and BB727 retain review uncertainty. All three failures in this window precede the November 26 fixes: two provider 503s inside timing repair and one exhausted split-recovery budget. The health tool's broad timing category alone would hide that distinction. Across the window, 84 observed provider responses include three failures and seven timing rejections; successful JSON is not proof of valid timing. Eleven checkpoint reuse events and eight retained-transcript reuse events preserved progress.

Six scheduled runs were blocked by committed Markdown preflight drift before the November 26 repair. Subsequent processing runs clear preflight. Latest ordinary validation and Pages outcomes are successful. Snapshot before this pass: 152 episodes, 591 picks, 79 complete, 72 needs_review, one failed. The prior failure count was five; renewed recoveries did not reset lifetime counters.

## Existing source findings

FF539's effective publication now contains six picks: the original four, SOLDIER Military Program and the subsequently corroborated Odds and Ends deck recommendation. Top and Sentinel have separate starts (920 and 935), speakers remain unknown and the episode remains needs_review. Saved-review protection is already shipped; no repeat force was made. All 63 scoped evaluation assertions pass.

BB678's Academy Manufactor and Argothian Enchantress late links remain unresolved: the retained independent ASR window establishes that both are after the Ulamog handoff, but does not establish replacement starts. Prior local ASR import was blocked by Windows Application Control. No fabricated replacement, review approval or unchanged ASR retry. BB651's historical zero-pick result remains uncertain after its earlier limited source window; it is not a new unexplained empty extraction this week.

## Selected bounded action

BB653 was the only failed catalog entry. Its November 7 extraction stopped at a shared provider-capacity gate after saving a complete transcript. The latest private transcript artifact still contains that exact episode, compatible transcription policy identity and source URL. Offline inspection finds 641 segments, zero clock adjustments, no suspect timing chunks and no detected full-text recommendation gaps. It contains breaking-bulk and pick-of-the-week evidence. These checks do not certify the audio.

Selected one saved-progress recovery on current 0.5.36, rather than a new code/model change or a queue-wide retry. The provider has recovered since that old incident; no recent forced attempt was repeated unchanged. [Recovery run 46573551425](https://github.com/courtjester15/ManaIntel/actions/runs/46573551425) uses exact retained-transcript run 46380294186, one episode, optional review mode, existing 16-call optional run cap, 48-call daily budget and 16-call primary reserve. It preserves lifetime attempt history, checkpoint/repair guards and review uncertainty. No further forced run is authorized by a failure of this experiment without new evidence.


## Observed recovery and publication

Recovery completed successfully and committed production state as `373f3b2`. BB653 now publishes five picks as **needs_review**, including one unresolved card name with no exact Scryfall match. No name guess, human approval or whole-episode certification was added. The retained transcript was reused, the timing-repair plan had no suspect chunks, and two successful provider calls were charged to the durable ledger. Daily requests became 15, below the existing optional-work boundary and primary reserve. Lifetime attempt count increased from three to four; previous failures remain in history.

[Run 46573551425](https://github.com/courtjester15/ManaIntel/actions/runs/46573551425) passed all 304 Python tests, committed-archive preflight, post-processing validation, staged publication fidelity, durable persistence and Pages. The review-workbench job was correctly skipped for a processing-only run; no UI change was made. All 63 scoped evaluation assertions still pass locally. Served verification at December 1 04:11 UTC checked all three catalogs against the synchronized checkout: 152 episodes, 596 picks, 79 complete, 73 needs_review, zero failed, zero publication findings. This is eight usable publications including this recovery, separate from the three old publications retained by forced cleanups.

No runtime/model/budget change or version bump was warranted. Scratch cleanup preview/apply reclaimed 0 MiB. Retained transcript and health evidence are protected in local scratch. No additional forced attempt was made.

## Next bounded work

Observe ordinary runs and new handoff alarms. Independently source-check BB678 before 50:40 to establish the Academy Manufactor/Argothian Enchantress starts; do not reuse the already-insufficient late window or invent timestamps. Inspect BB653's unresolved name with source evidence before correcting it. FF477's two picks and BB651's historical zero remain review candidates. Keep the current free-tier models, limits, lifetime history and durable review protection. Operational outcomes improved, but 73 review episodes and the small current-version initial sample do not satisfy the sustained 0.6 reliability/source-accuracy gate. No owner decision or new spending is required for this pass.
