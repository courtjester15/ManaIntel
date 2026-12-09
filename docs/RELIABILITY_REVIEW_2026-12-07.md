# December 7 weekly reliability review

Trailing seven-day window ending December 8 around 03:59 UTC (December 7, 22:59 EST). Operational review using the ManaIntel source-review and publication skills; not independent source certification.

## Observed week before this continuation

Seventeen episode attempts: initial 0/4 usable, ordinary retries 2/8, forced 1/5. The three usable results (BB653, BB729 and FF475) have observed durable persistence and successful Pages jobs. Four forced attempts preserved old publications, rather than producing new recoveries. No unexplained new empty extraction. Ten failures comprise seven provider-availability classifications, two timing/coverage classifications and one malformed clock-format response. Inspecting the underlying messages identifies another provider 503 inside a timing-repair failure, while the other timing failure explicitly reports saved progress needing continuation. Do not treat all timing classifications as faulty clocks or all successful workflows as successful episodes.

Sixty-seven observed episode provider calls: 56 successful responses, 11 failures and two additional timing rejections. Four checkpoint reuse and four retained-transcript reuse events. Existing 0.5.37 publication gating has no observed no-op/gated Pages publication in this window. No runtime/model/default change is justified by provider overload alone.

Synchronized pre-pass catalog: 156 episodes, 603 picks, 80 complete, 74 needs_review and two failed. FF476's fourth lifetime failure is a provider 503 inside repair; its existing periodic retry is due December 9 at 01:58 UTC. Leave that cooldown and lifetime history intact. FF542's third lifetime attempt stopped after saving two valid repairs, with one remaining unresolved chunk. Neither failure warrants resetting counters or inventing picks.

## Existing source findings and retained evidence

FF539's saved six-pick correction remains protected, including the final SOLDIER Military Program and Odds and Ends deck, distinct Top/Sentinel starts and unknown speakers. BB653's unresolved name was already corrected to Peach Garden Oath on December 3, with uncertainty preserved. All 75 current scoped assertions pass. No unchanged rerun of either episode.

BB678 still needs an independent source window before 50:40 for its Academy Manufactor and Argothian Enchantress starts. The existing late window cannot establish replacement starts. The exact-window independent CLI is already shipped; local media/ASR dependencies remain absent. No replacement clock or approval was fabricated. This remains follow-up work rather than a reason to change the source model globally.

## Selected bounded continuation

Inspected private transcript and checkpoint artifacts from FF542 run 47622978239. The retained transcript matches the exact GUID and compatible transcription policy. Chunks 1 and 3 have validated zero-adjustment repairs. The generic suspect-clock detector is clear, but unresolved-timing history still identifies chunk 4 (zero-based index 3); that distinction must not be mistaken for a finished repair.

[Continuation 47983260706](https://github.com/courtjester15/ManaIntel/actions/runs/47983260706) restores the exact transcript and source-bound checkpoints from that run, uses optional review mode, and retains the existing 16-call optional cap, 48-call daily budget and 16-call primary reserve. One episode only; completed repairs and lifetime attempts are preserved. No further force without newly useful evidence or progress.

A first dispatch, 47983221505, had a mistyped target identifier and was cancelled during Python setup. Processing and provider steps were skipped; no episode or model attempt occurred. The replacement target was verified directly against the retained transcript.


## December 7 continuation outcome

The bounded continuation failed after two model calls: one successful repair clip, then a Google 503 UNAVAILABLE on the next clip. Checkpoint-save events and the private cache/artifact confirm the newly completed clip is retained. The older validated chunk repairs remain intact. No pick was published. FF542's lifetime count advanced 3→4 with its history preserved, and the existing periodic outage policy set its next ordinary eligibility to December 10 at 04:02 UTC.

State commit `2f4cfb3` records the failed episode. Run 47983260706 passed its tests, preflight, archive validation and staged fidelity, and the deploy job successfully published the valid failure record despite the overall processing failure. Served verification at December 8 04:05 UTC checked all three catalogs: 156 episodes, 603 picks, 80 complete, 74 needs_review, two failed and zero publication findings. All 75 scoped assertions passed. No runtime/model/default change was shipped, and no second force was made during that weekly pass. The external blocker was Google's 503 overload response, not credentials, archive validation or Pages. Cleanup preview/apply reclaimed nothing.

## December 8 owner-requested follow-up

After synchronization, three later production attempts (BB647, FF474 and a BB687 cleanup) also ended in Lite 503s; the existing BB687 publication survived. The catalog is 158 episodes/603 picks, with four failed episodes. FF476's existing cooldown remains unchanged.

The owner requested continuing the fix. Inspected the newly retained FF542 clip and both earlier validated repairs, then selected one changed-model recovery rather than an unchanged repeat. [Run 48217501114](https://github.com/courtjester15/ManaIntel/actions/runs/48217501114) uses the already-supported gemini-3.6-flash with exact transcript and checkpoints from 47983260706, optional review mode, existing 16-call cap and daily reserve. This is one episode and does not change global defaults. Google's [current Standard API pricing](https://aistudio.google.com/docs/pricing#gemini-3.6-flash), checked December 8, lists free-tier input and output; no billing/account change is authorized or made. Availability and source quality must still be established by this bounded result.


## December 8 recovery result and safeguard

The alternative-model recovery completed: four successful 225-second repair clips and one successful extraction call, all gemini-3.6-flash, with no fallback or extra provider calls. It reused the retained transcript and earlier validated chunk repairs. State commit `a2512b5` publishes two FF542 picks as needs_review; the low count, missing ending and uncertain attribution remain explicit. Lifetime count advanced to five without erasing earlier failures. This is one bounded recovery, not evidence that the entire episode is complete or that the alternative is generally more reliable. The run's tests, archive validation, staged fidelity, persistence and Pages passed.

While checking the model switch, found a concrete budget defect: the optional run cap used each model's own run counter. A fallback could therefore renew the apparent allowance. Version 0.5.38 sums the same GitHub run's reservations across models and Pacific days. Failed calls count; check-only estimates remain read-only; new reviewed run IDs receive a fresh run allowance; per-model daily limits, exhaustion, cooldowns and primary reserve remain unchanged. Local invocations without a GitHub run ID preserve their existing Pacific-day scope. No observed over-budget production run is claimed; the regression reproduces the bypass directly.

Focused capacity/comparison checks pass. The full local suite passes 313 tests, with three child-Git tests blocked by the desktop GIT_CONFIG_VALUE_0 environment issue; all three pass separately outside that restricted environment. All 75 scoped assertions and live archive validation pass. Production-wide model defaults, extraction prompt and transcription identity remain unchanged. Final release verification is recorded in the roadmap closeout.


0.5.38 closeout: implementation `abe8387`;
[production 48218446294](https://github.com/courtjester15/ManaIntel/actions/runs/48218446294)
passed all 316 Python tests together, 11 review journeys, committed-archive
preflight, validation, staged fidelity and Pages. Served verification at
December 8, 22:08 EST matched all three catalogs: 158 episodes/605 picks,
80 complete, 75 needs_review, three failed and zero publication findings.
All 75 scoped assertions pass. Source records, durable reviews, lifetime
history and completed repairs remain preserved. Cleanup preview/apply reclaimed
0 MiB; private evidence is protected. No further forced recovery in this pass.
Next: ordinary-run observation, FF542 completeness/source checking, and the
remaining BB678 clock windows; a broader model/default decision needs more
bounded evidence. Provider overload remains an external reliability risk.
