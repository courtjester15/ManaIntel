# ManaIntel roadmap: 0.6 to 1.0

October 20 local housekeeping: added a preview-first, opt-in scratch cleanup tool and session-end/weekly-while-active working instructions. Fourteen-day inactivity, active/pinned evidence, repositories and filesystem-link guards keep recovery data outside automatic deletion. Reviewed the two clean September worktrees and confirmed their commits are retained before removal (about 10.6 MiB). No runtime/version or production retention change. Next: use marked scratch for disposable experiments; roadmap feature priorities remain unchanged.

Updated October 15, 2026. This is the active roadmap, replacing the maintenance-only/five-hour final-pass plan. There are no release dates or obligation to finish every idea. The goal is a useful little archive that needs very little of Jason's attention.

**Current release: 0.5.43. Next milestone: 0.6 — dependable processing.**

December 28 weekly review: 2/16 new validated usable results versus 3/16
in the prior week and 14/70 over 30 days. Failures were 13/16, 12/16 and
48/70. Lite 503s were 13/53, 10/81 and 44/272. The two new results
(BB645 and BB732) persisted, deployed and remain under review. The served
catalogs matched 167 episodes and 641 picks. No runtime change or recovery
dispatch. Next: prove exact FF473 source/layout binding and a fail-closed
chunk-5 preflight before spending optional capacity. R2 remains open.
[Weekly evidence and verification](ENGINEERING_DIGEST.md#december-28-comparative-review).

December 28 R2 triage: the nightly engineering schedule now includes a
rolling 14-day zero-pick inspection. The five newest feed releases all have
published picks. Four of the five most recently attempted distinct episodes
remain at zero, all older backfills, with FF474 the additional zero in the
window. These five stopped before extraction. FF473 and BB644 retained checkpoints were verified. The retained FF473 transcript yields a chunk-5-only repair plan offline. Next, verify current source binding and exercise a fail-closed preflight before any reserve-limited dispatch.
[Baseline and run evidence](NIGHTLY_ENGINEERING.md#december-28-zero-pick-baseline).

0.5.43 retains parsed ordinary transcription responses that fail clock
validation in the existing private transcript diagnostics. The BB644 audit
showed why this matters: three accepted chunks survived, but neither rejected
response from chunk 4 could be inspected. A network-free replay verifies
private capture and rejection without saving an accepted checkpoint. R2
remains open. Inspect the next naturally retained rejection before considering
any clock interpretation or bounded recovery.

December 21 weekly review (no runtime change). At 04:23 UTC December 22,
last/prior week and trailing 30 days yielded 3/16, 3/17 and 17/68 new
validated usable results; failures were 12/16, 12/17 and 41/68. This week
initial/retry/forced usable counts were 0/4, 3/11 and 0/1, versus 1/5,
1/8 and 1/4 the prior week. One forced attempt preserved prior output
(three in the prior week). No unexplained empty extractions. No new
confirmed-empty disposition observed among the usable results.

Lite 503s were 10/81, 12/39 and 36/287 respectively. This week's one
3.6 call failed with 503; the 30-day 3.6 total is one failure in six calls.
These are episode-journal calls, excluding pilots. All 12 terminal episode
failures stopped during transcription: ten had a 503, one hit split budget
(FF543, subsequently recovered), and one saved timing progress (FF474,
which later hit a repair 503). Repeated episodes and changed workloads
limit causal interpretation; fewer Lite 503s per call did not improve usable
throughput. No broader routing change is justified by one fallback call.

BB647 (4 picks), FF543 (4) and BB730 (3, needs review) had validated usable
results and observed publish and deploy success (50184737960, 50447045256,
50550954120). BB730's three-pick replacement is not a coverage certification.
FF475's forced attempt retained its three-pick baseline. No recovery was
forced in this review. Preserve FF474's repairs and current outage eligibility;
reinspect saved progress before a bounded continuation. FF539's saved
correction stands. FF542's possible later pick and BB678's two late links
still require independent source evidence; do not change clocks or approve
claims on transcript agreement alone.

All 75 scoped assertions pass. Live fidelity matched all three catalogs at
04:24 UTC: 164 episodes, 624 picks, 83 complete, 77 needs review and four
failed, zero findings. No source approval, new calls or deploy-only rerun.
Next: observe ordinary cooldown recovery and independently check the open
source windows; R2 remains open. Evidence retained in protected local scratch.

0.5.42 publishes historical picks as static HTML for both shows, with
per-show JSON and a dataset guide generated from the dashboard catalogs.
The Picks view can copy filtered, sorted rows with spreadsheet columns.
Release `3ede23d` passed tests, review journeys, catalog fidelity and
[Pages deployment](https://github.com/courtjester15/ManaIntel/actions/runs/50223638078).
Served HTTP checks verified 617 picks from 162 episodes (297 MTG Fast Finance,
320 Brainstorm Brewery), all export files, and both clipboard scripts. The
network viewer truncated its default response for the combined page. A request
accepting gzip returned the full page, which matched after removing the
viewer's injected styles. This release ran deploy-only.
Next: resume R2's independent source checks.

December 14 weekly analysis and target-validation guard (0.5.41):
[comparison and evidence](RELIABILITY_REVIEW_2026-12-14.md). Last/prior week:
3/17 versus 3/18 new usable results, 12 versus 11 failed attempts, and Lite
503s 12/39 versus 9/69 (30-day 38/326). All twelve current episode failures
were transcription 503s; three retained publications are not new extractions.
A separate BB730 six-pick extraction was lost to downstream target validation
before its later successful re-extraction. Price-target shape/source wording
now validates before publication using the same archive contract. Invalid
candidates remain private for review, do not get successful state, and cannot
blindly retry; forced replacements preserve existing source bytes. Unknown
numeric bounds remain allowed when raw source wording exists. No price guesses,
source approvals, model/budget changes or live recovery calls. Seventy-five
scoped assertions pass. Next: deployment verification, ordinary fallback-use
observation and independent FF542/BB678 source checks. One media-install job
also hit an external Ubuntu repository 403 before episode processing; track
separately if repeated. R2 remains open.

0.5.41 closeout: implementation `cceda0b`;
[production 49460990879](https://github.com/courtjester15/ManaIntel/actions/runs/49460990879)
passed all 330 Python tests, 11 review journeys, committed-archive preflight,
validation, staged fidelity and Pages. All 75 scoped assertions pass. Served
verification at December 15 04:13 UTC matched all three catalogs: 160 episodes,
613 picks, 81 complete, 76 needs_review, three failed and zero findings. The
watcher's transient GitHub connection error was checked separately; both jobs
and the overall run finished successfully. No episode attempts, provider calls,
price/source corrections or approvals in this pass. The contract is enforced
before publication without weakening downstream validation. Raw rejected
candidates remain under existing private retention. Cleanup preview/apply
reclaimed nothing and incident evidence stays protected. Next: observe ordinary
repair fallback use and guard outcomes, independently check FF542/BB678, and
track repeated media-repository failures. No owner decision required; R2 open.

December 13 repair fallback pilot: test Flash Lite and Gemini 3.6 Flash on the
same source-checked short repair clips from FF539 and BB678. The earlier
comparison stopped after one 3.6 timeout, and FF542's December recovery
demonstrated availability on four clips without settling recommendation
coverage. The pilot uses the production repair prompt and timing guards, at
most four requests under existing capacity controls, and compares known card
mentions and their timing windows. It persists only scores and accounting.
[Pilot run 49204812452](https://github.com/courtjester15/ManaIntel/actions/runs/49204812452)
spent four calls and persisted its scores. Both models returned two responses.
3.6 passed both repair validations and all four name/time checks. Lite passed
one repair validation, with two mentions outside their reference windows, and
its BB678 response failed the repair timing/content guard. 3.6 calls took 23–36
seconds versus 10–11 seconds for Lite. The sample measures short clips and four
known mentions. It leaves episode completeness and outage recovery rates open.

0.5.40 enables 3.6 for adaptive short repairs in the main archive workflow.
Routine transcription, extraction and nightly cleanup retain their previous
model routing. Existing repair checkpoints, request limits and review gates
stay in use. Observe normal processing and count actual fallback use and the
resulting episode outcomes. A retained FF542 model transcript continues beyond
the published boundary and introduces Cool but Rude around 30:20. Verify the
audio and its purchase context before treating it as an omitted recommendation.

0.5.40 closeout: implementation `46bbe1f` passed 328 Python tests, 11 review
journeys, committed-archive preflight, validation, staged fidelity and
[Pages deployment](https://github.com/courtjester15/ManaIntel/actions/runs/49205279340).
All 75 scoped evaluation assertions passed. Served verification at 22:27 EST
matched all three catalogs (160 episodes, 613 picks, zero findings). The pilot
persisted four requests and the release ran deploy-only. The production fallback
encountered no live episode work during rollout. Next: observe its first use in
ordinary processing and independently check the FF542 and BB678 source windows.

December 8 weekly-review and fallback fix (0.5.39). Pre-change diagnosis uses
[186 attempts/1,194 calls](ERROR_TRENDS_2026-12-08.md): real 503 degradation is
separate from stricter review labels. The Monday 23:00 review now requires
previous-week and longer same-model comparisons, source-quality checks and a
written diagnosis before selecting work; cadence, thread and existing authority
are preserved. The same prerequisite is in the working agreement.
Model-local cooldowns now skip a blocked primary and allow a distinct configured
fallback in transcription, extraction and adaptive clips. Shared budgets and
daily exhaustion remain terminal; failed calls count, repair rescue calls stay
bounded, and saved fallback clips are reused. No primary/default model, source
approval, prompt or retry-history change. Regression coverage exercises these
paths using real local capacity accounting and a mocked provider, without live
inference. Next: verify deployment and assess broader routing through bounded
matched-source evidence, rather than a blanket model swap. R2 remains open.

0.5.39 closeout: implementation `e73cf0c`;
[production 48222174261](https://github.com/courtjester15/ManaIntel/actions/runs/48222174261)
passed all 326 Python tests together, 11 review journeys, committed-archive
preflight, validation, staged fidelity and Pages. All 75 scoped quality
assertions passed locally. Served verification at December 8, 22:38 EST matched
all three catalogs: 158 episodes/605 picks and zero findings. This deployment
made no episode attempts or source approvals; counts remain 80 complete,
75 needs_review and three failed. Local mocked-provider regressions cover the
real capacity ledger and checkpoint paths without live inference.
The existing Monday 23:00 heartbeat was updated and verified ACTIVE, preserving
its cadence/thread and requiring comparative/source-quality analysis before
selecting work. No duplicate automation. Model defaults, prompts and review
uncertainty are unchanged. Cleanup preview/apply reclaimed 0 MiB; evidence is
protected. Next: bounded matched-source routing evaluation, observe ordinary
runs, and continue unresolved source checks. R2/reliability gate remain open.

December 8 error-trend deep dive: [audit](ERROR_TRENDS_2026-12-08.md).
Read 186 episode journals/1,194 model calls and 80 historical state revisions.
Same-Lite 503 rates rose from 8/540 in October to 33/491 in November and 12/71
December 1–8. All fourteen December failed attempts stopped before extraction;
twelve ended with 503, one with malformed clocks, one saved a bounded repair
continuation. Initial failures rose 13/30→15/21→6/6, separate from retries and
forced cleanup. September's green labels hid demonstrated clock defects, but
its missing request ledger prevents a comparable API error rate. Both real
availability degradation and more honest quality reporting are supported.
Current normal primary/fallback are identical. Offline reproduction additionally
shows model-local cooldown aborting direct transcription/extraction before a
capacity-allowed distinct fallback; introduced in `6c172311` November 15.
No provider calls, runtime/default changes, approvals or version bump in this
audit. Next priority: repair/test fallback control flow while respecting shared
caps/exhaustion, then bounded matched-source availability/quality evaluation
before changing automatic model routing. Keep source-quality gates. R2 open.

December 7–8 reliability continuation (0.5.38): [evidence and limits](RELIABILITY_REVIEW_2026-12-07.md).
The weekly window had 0/4 usable initial attempts, 2/8 retries and 1/5 forced
attempts; four forced attempts preserved old publications. No unexplained new
empty extraction. Eight underlying failures involved provider 503s, including
one hidden by the broad timing-repair category. The first FF542 saved-progress
continuation saved a clip then hit another 503. Three subsequent production
attempts also hit Lite 503s. No blind counter reset or unchanged repeat.
The owner-requested changed-model continuation
[48217501114](https://github.com/courtjester15/ManaIntel/actions/runs/48217501114)
used four short repair calls plus extraction on the supported free-tier 3.6
model and recovered two FF542 picks as needs_review. State `a2512b5`; existing
repairs/history preserved, lifetime count five. Current 158 episodes/605 picks,
80 complete, 75 needs_review, three failed. FF476's ordinary eligibility remains
intact; FF539's saved six-pick correction remains protected.
A regression exposed the optional run cap resetting per model. The fix makes
one GitHub run's cap aggregate across models and Pacific days, including failed
calls, while preserving daily limits/reserve/cooldowns and read-only preflight.
No global model or prompt switch. Next: observe ordinary outcomes and broaden
short-clip evidence before changing defaults; source-check FF542 completeness
and BB678's two late links. R2 and the sustained reliability gate stay open.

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

December 3 production workflow batch (0.5.37). A scheduled capacity deferral
and a zero-selection run previously deployed to Pages after changing only
the run journal. The main workflow keeps those durable journal commits and
stages Pages only when the validated public archive changed, on a push, or in
explicit deploy-only mode. The deployment job requires a successful artifact
upload. Main preflight now precedes media installation, and a gated scheduled
cleanup skips media setup. [Capacity-deferral evidence](https://github.com/courtjester15/ManaIntel/actions/runs/39723797263)
[Zero-selection evidence](https://github.com/courtjester15/ManaIntel/actions/runs/38334793465)

December 2–3 production evidence: FF476 advanced through transcription chunk 1
before a 503. FF542 hit a 503 on chunk 1. FF475 first failed transcript clock
validation, then saved progress through chunk 2 before a chunk-3 503. All four
attempts persisted valid failure records and deployed them. Nightly cleanup
published an updated three-pick FF540 result as needs_review. The synchronized
baseline verified all three Pages catalogs at 155 episodes and 596 picks.

Release `455902f` passed all 312 Python tests, 11 review journeys, archive
preflight, staged fidelity and Pages. All three served catalogs matched. A
bounded Brainstorm Brewery retry-only probe scanned 100 entries, selected and
attempted zero, persisted only its journal in `c39adff`, and skipped Pages.
[Release run](https://github.com/courtjester15/ManaIntel/actions/runs/47265652246)
[No-op probe](https://github.com/courtjester15/ManaIntel/actions/runs/47265918658)

December 3 R2 follow-up: BB653's retained discussion and Wizards' reprint
history identify Peach Garden Oath. A durable correction changes one card
name, preserving its ID and clocks. BB653 remains in review. The inventory
now checks 75 scoped assertions. BB678's two late links still need a source
window before 50:40. [Evidence and limits](EVALUATION.md#december-3-bb653-identity-check)

The BB653 correction `1e87234` passed production tests, preflight, staged
fidelity and Pages. Served verification matched the corrected five-pick
summary and all three catalogs (155 episodes, 596 picks, zero findings).
[Correction deployment](https://github.com/courtjester15/ManaIntel/actions/runs/47266427209)

The independent quality CLI now accepts one exact source, episode and clip
window. The BB678 follow-up can use the existing independent reader without
editing its default cases or calling Gemini. The local machine lacks the
media and ASR dependencies, so the new window has no source reading yet.
The tooling commit `1a0a231` passed 314 Python tests, 11 review journeys,
preflight, staged fidelity and Pages. All 75 scoped assertions pass, and
all three served catalogs verify at 155 episodes and 596 picks.
[Targeted source check](EVALUATION.md#run-one-independent-source-window)
[Final production run](https://github.com/courtjester15/ManaIntel/actions/runs/47266806907)

The trailing seven days ending December 3 at 23:18 EST produced usable
results on 3/6 initial attempts, 4/7 retries and 1/4 forced attempts. All
eight usable results had observed persistence and successful Pages jobs.
Three forced attempts preserved earlier results, and there were zero
unexplained empty extractions. Five of six failures were classified as
provider availability. The 0.6 reliability gate stays open. Let ordinary
scheduling handle FF542, FF475 and FF476 according to their existing
eligibility.

December 1 R2 replay batch: the offline evaluator now scores all variants in
a retained extraction experiment and reports full and common-case coverage.
Replayed ten November 24 responses, with only two FF539 cases common to
all four variants. Five additional listening starts reproduce bad clocks
in original FF504, FF507 and BB678 output. All 73 scoped checks pass against
effective publication. [Replay and evidence](EVALUATION.md#december-1-extraction-replay-and-listening-start-cases)
Two December 1 FF476 attempts stopped at the first transcription request with
provider 503s. Leave FF476 to ordinary recovery. Next R2 source checks remain
BB678's two late starts before 50:40 and BB653's unresolved name.

Replay delivery `1198706`: all 310 Python tests, 11 review journeys, archive
preflight, validation, staged fidelity and Pages passed. Served verification
matched all three catalogs, with 153 episodes, 596 picks and zero findings.
The push ran in deploy-only mode. [Production run](https://github.com/courtjester15/ManaIntel/actions/runs/46812059351)

November 30 weekly reliability review: [evidence and next action](RELIABILITY_REVIEW_2026-11-30.md).
The trailing week had seven new usable publications verified through persistence
and Pages; three forced cleanups preserved old picks rather than recovering new
ones. All three failures preceded the November 26 repair; current 0.5.36 initial
attempts were 3/3 usable and ordinary retries 4/4. No unexplained new empties.
Inspected BB653's saved transcript (641 segments, compatible cache identity,
zero detected timing/content gaps) before selecting one bounded recovery.
[Recovery 46573551425](https://github.com/courtjester15/ManaIntel/actions/runs/46573551425)
used two successful calls, reused the transcript, and published five picks as
needs_review. Lifetime attempt count advanced 3→4 without resetting history;
one unresolved card name and section-ending uncertainty remain. State commit
`373f3b2`; all 304 tests, preflight, validation, staged fidelity and Pages passed.
Served three-catalog check: 152 episodes/596 picks, 79 complete, 73 needs_review,
zero failed and zero findings. All 63 scoped assertions still pass. FF539's six
picks and unknown speakers remain protected by the existing saved correction.
No code/model/budget change or version bump; scratch preview/apply reclaimed
nothing and evidence is protected. Next: independently source-check BB678's two
late links before 50:40 and BB653's unresolved name; observe natural runs.
R2 and sustained 0.6 reliability remain open; no owner decision is required.

November 26 review listening and engineering workflow (0.5.36). The review
workbench checks the edited listening start against the same format and source
duration as the correction form. An unavailable player leaves the current URL
alone. Push deployments and saved-review runs check the synthetic workbench
journeys. Repository skills route source review, workbench QA and publication
verification to their existing guides. Rechecking the retained independent
BB678 ASR window found that Academy Manufactor (51:53) and Argothian
Enchantress (53:21) both link after the Ulamog handoff, with neither card
named around its published start. The window does not establish replacement
starts. Next: observe an ordinary run and source-check BB678 before 50:40
to find the two starts.

Shipped as `dcb0f04`. [Production run 45939340920](https://github.com/courtjester15/ManaIntel/actions/runs/45939340920)
passed the Python suite, 11 Node journeys, committed-archive preflight, staged
fidelity and Pages deployment. Served verification matched all three catalogs
(149 episodes, 563 picks, zero findings) and the deployed review JavaScript.
All 63 scoped evaluation assertions passed locally. The in-app browser timed
out, leaving rendered and native playback checks open. The deployment did
not process an episode.

November 26 source audit and review protection (0.5.35). Four source windows
confirmed the FF538 Akroma's Will price/hold thesis and spelling, FF539's missing
Odds and Ends deck recommendation and two shared listening starts, and BB678's
Ulamog start before an unplayable link. All three episodes use limited
corrections, retaining existing pick IDs and original extraction files. The
review editor now accepts source-backed name changes without episode approval,
the catalog resolver uses effective names, and forced processing stops before
downloads when a saved review binds the source extraction. The archive has 149
episodes and 563 picks. [Source evidence and limits](EVALUATION.md#november-26-bounded-source-audit)

0.5.35 shipped as `f3e141b`. [Production run 45938134090](https://github.com/courtjester15/ManaIntel/actions/runs/45938134090)
passed all 304 tests, committed-archive preflight, post-render validation,
staged fidelity and Pages deployment. Served verification checked all three
catalogs with zero findings and matched all six changed effective files and the
deployed review script. Ten Node review journeys passed. Codex's in-app browser
timed out, so visual and native playback checks remain open. No episode ran
during the deployment. Next: observe an ordinary run and source-check BB678's
two remaining late links.

November 26 production preflight repair: six scheduled runs stopped before episode
processing because the 0.5.34 unknown-host label left 24 committed Markdown summaries
stale. Regenerated those summaries from the existing JSON and made push deployments
validate the committed archive before rendering. The push build previously repaired
its own copy, which let the drift pass deployment checks while blocking schedules.
Shipped in `7b95d4d`. [Production run 45935268570](https://github.com/courtjester15/ManaIntel/actions/runs/45935268570)
passed all 303 tests, preflight, archive validation, staged fidelity and Pages.
The live site matched all 24 repaired summaries and all three catalogs
(149 episodes and 562 picks). The deployment did not process an episode.
Next: confirm the first ordinary run clears preflight and inspect its episode outcome.
R2 source checks remain open.

November 24 quality batch (0.5.34): [evidence and limits](QUALITY_BATCH_2026-11-24.md).
Independent machine ASR plus separate short-clip transcription corroborate FF539’s
missing final SOLDIER Military Program recommendation and five bad listening
starts in FF504/FF507/BB678. Durable unapproved corrections add the missing pick,
clear unsupported FF539 host names and repair those starts without changing
original extraction files or existing pick IDs. Actual archive: 149 episodes,
562 picks, 75 complete, 69 needs_review and five failed; three old complete labels
now honestly retain review after correction. No human approvals.
Four short Lite audio clips were clean; alternative Flash timed out on its first.
Ten retained-text comparisons show neither a prompt rewrite nor broad model swap
is ready. Keep current model/prompt and transcription cache identity. Ship explicit
FF handoff coverage and conservative speaker-evidence guards, plus a narrow
nonblocking classification for trusted-start, exact missing-ending-only warnings.
All other uncertainty remains blocking; no historical queue promotion. R2 remains
open. Next: observe natural runs, source-check coverage alarms and expand bounded
independent evidence before changing model/chunk defaults. Deployment verification
is recorded in the session closeout below.

Quality batch closeout: implementation `1de7df4`;
[production 45544833837](https://github.com/courtjester15/ManaIntel/actions/runs/45544833837)
passed all 303 tests together, archive validation, staged fidelity and Pages.
Served verification checked all three catalogs: 149 episodes/562 picks, zero
findings. Original extraction JSON/metadata/Markdown and existing pick IDs are
preserved; all four new overrides remain unapproved. Ten Node review journeys and
51 scoped evaluation assertions pass. Scratch preview/apply reclaimed nothing;
private diagnostic evidence remains protected. Current model/prompt and budgets
are unchanged. Next: ordinary-run observation and focused source checks of new
coverage alarms; R2 and sustained reliability remain open.

November 24 three-month status audit: [historical comparison](COMPLETE_HISTORY_2026-11-24.md).
258 retained catalog revisions show September's peak: 36 distinct newly complete
episodes, versus October 13 and November 4 through the 24th; September 14–20 had
12. All 36 September records inspected (35 summaries plus metadata-only BB703).
Historical summaries contain 17 section warnings, 34 timing-adjustment records,
and seven feed-duration discrepancies despite complete labels. October 6 changed
warning promotion and timing gates; the October 12 model migration added a
demonstrated outage problem. Current complete inventory grew from September's 64
to 78; most old labels were never re-certified. No inference, status changes or
runtime release. Next: separate blocking defects from diagnostics with evidence,
then bounded same-source evaluation; inspect risky old completes as well as the
review backlog. Do not automatically clear the 22 ending-only candidates. R2 open.

November 23 weekly review (0.5.33): ordinary recovery has published three BB650
picks as needs_review; current archive is 148 episodes/561 picks, four failed.
BB652's November 21 journal says complete/five picks, but workflow 44878427203
rejected duplicate pick identities during full archive validation, so those picks
and successful state were never persisted or deployed. Its subsequent ordinary
retry reached extraction but hit another 503; it remains failed, zero published
picks. BB727 remains an outage failure at attempt 3 with periodic eligibility;
FF477 remains a repair/provider failure at attempt 2. Preserved publications in
forced cleanup attempts are not new recoveries.

The fix rejects duplicate IDs/recommendation keys before publishing episode
files or marking an attempt successful. Invalid candidates are retained under
the existing private reprocessing artifact path/14-day policy, and ambiguous
duplicates require review instead of blind retries or automatic merging. The
regression exercises first publication and forced replacement: baseline bytes
survive, rejected candidates remain inspectable and the resulting archive validates.
No provider calls, review approvals, model defaults or retry budgets changed.
Shipped `edb6661`; [production 45323437573](https://github.com/courtjester15/ManaIntel/actions/runs/45323437573)
passed all 291 tests, archive validation, staged fidelity and Pages. Served
verification checks all three catalogs, 148 episodes/561 picks and zero findings;
original episode records, durable reviews and state are unchanged. Local full
suite passed 289 tests with two environment-blocked Git tests passing separately;
the production full suite passes together. All 45 scoped evaluation assertions
pass. Seven-day offline health: initial 0/3 usable, retry 3/10, forced 1/7 with
six previous publications preserved; this is not independent source accuracy.
Scratch preview/apply reclaimed nothing; diagnostic logs remain protected.
Next: observe due BB727/BB652 recoveries, inspect any rejected candidate before
another attempt, and source-check FF539's omitted final pick and attribution.
R2 and the sustained reliability gate remain open.

November 20 first autonomous-review pass (0.5.32): implemented bounded provider
recovery eligibility instead of permanent abandonment after three outage attempts.
Latest production shows BB727 failing its second attempt on another 503; FF478
has recovered four picks. Published baseline: 148 episodes/558 picks, five failed
(the source-only diagnostic excludes a durable review addition).
Explicit transient-provider outages renew after 48 hours at lifetime attempts
3–5; from attempt 6 they back off to weekly. Lifetime counters never reset.
Existing daily retry selection handles recoveries, at most one episode per run,
with new-release priority and shared budgets unchanged. Legacy BB650/652 qualify;
ambiguous BB653 provider-limit evidence, manual gates, quota/configuration
failures, semantic empties and exhausted repair budgets do not. Catalog status
projects the same policy without rewriting original evidence. Six new Python
regressions and one Node status check cover cooldowns, backoff, priority,
exclusion gates, immutable history and actual failure writes. All 290 Python
tests pass across the full run plus focused additions/reruns; archive validation
and 45 existing evaluation assertions pass. No inference/manual recovery calls.
Shipped `416ee9c`; [production 44852392480](https://github.com/courtjester15/ManaIntel/actions/runs/44852392480)
passed checks, staged fidelity and Pages. Served 0.5.32 catalogs verify all three
files, 148 episodes/558 picks, zero findings, with BB650/652 renewed and BB653
still gated. Source episode records, state and durable reviews are unchanged.
Seven-day offline health: initial 0/6 usable, retry 3/8, forced 2/9 with six
prior publications preserved; publication observations were not fetched for that
offline report. This is not a sustained-reliability or source-accuracy claim.
Next: observe ordinary selected recoveries; source-check FF539's omitted final
discussion and attribution. R2 remains open. Weekly Codex review is authorized
for Mondays at 23:00 America/New_York while the local app/computer are available.

November 18 zero-result investigation (0.5.31): [episode-level evidence](ZERO_RESULTS_2026-11-18.md).
November 12–18 ordinary attempts: 9/14 failed, 2/14 unexplained empty, 3/14
with picks. Eight failures encountered provider 503; one exhausted a timing-repair
budget. FF539 also had a demonstrated start-selection bug: its final-card marker
hid earlier picks. The fix changes only FF539 among 47 retained-transcript
selections, from 1363 to 507 seconds; the extraction prompt/model is unchanged.
New empty extractions now record an explicit coverage/intent review reason in
state, summaries and attempts. BB651's special set-review evidence remains
unconfirmed; no invented picks or absence approval. Baseline production is
146 episodes/550 picks; FF540 recovered to three picks in run 44440121805.
Shipped `0188107`; [release 44450540114](https://github.com/courtjester15/ManaIntel/actions/runs/44450540114)
passed all 284 production tests, validation, staged fidelity and Pages.
[FF539 recovery 44450652703](https://github.com/courtjester15/ManaIntel/actions/runs/44450652703)
reused the transcript and made two successful calls, recovering four picks.
Persistence and Pages passed; served verification reports 146 episodes/554 picks
and zero findings. FF539 stays needs_review: final SOLDIER Military Program
discussion remains omitted and speaker/variant details are not source-certified.
Next: source-check that final-card discussion/attribution, then compare bounded
extraction evidence before changing defaults; no unchanged force. BB650/652 are
exhausted and need inspected recovery; leave caps and cooldowns intact. R2 remains open.

November 16 review queue (0.5.30): added a dedicated prioritized source-check
queue, reachable from navigation and the dashboard. Effective summaries feed
the existing conservative review classifier: coverage/timing first, then
intent/scope, then identity/printing; unknown reasons remain visible. Source,
issue and text filters have shareable URLs, overlapping episode counts, recorded
reasons and pick-specific listening links. Human approvals are excluded; limited
corrections remain reviewable. Machine-checked episodes with retained warnings
are explicitly included without changing their published processing status.
The synchronized baseline has 145 episodes/547 picks and 97 flagged episodes
(63 needs_review plus 34 complete with retained warnings). No extraction,
approval, provider call or recovery attempt is part of this batch. Latest FF540
attempt failed on a chunk-two provider 503; its Pages deployment succeeded in
[run 44006391749](https://github.com/courtjester15/ManaIntel/actions/runs/44006391749).
R2 independent FF538 source verification remains outstanding. Next: use the
queue for bounded source checks and verify visuals/playback when the in-app
browser responds; this session's in-app preview timed out.
Validation: all 281 tests pass with declared timezone/YAML dependencies and Git
subprocess access; archive validation and all 45 scoped evaluation assertions
pass. Read-only local publication verification checks all three catalogs,
145 episodes/547 picks with zero findings. Published pick payloads are unchanged.
Closeout: implementation `b1ef85d`; [production run 44008680169](https://github.com/courtjester15/ManaIntel/actions/runs/44008680169)
passed tests, archive validation, staged fidelity and Pages deployment. Served
0.5.30 assets and all 97 queue entries verified; the served publication verifier
passes all three catalogs with zero findings for 145 episodes/547 picks. No
source/review/state records changed. Scratch preview/apply reclaimed 0 MiB;
new disposable test dependencies/logs were removed after verification. Visual
and native playback QA remain unverified; 0.6 and R2 gates remain open.

November 15 BB650/BB652 incident: both zeros are pre-extraction failures from
Flash Lite 503 overload, not verified empty episodes. BB652 exhausted three attempts
while resuming a correctly required chunk-three timing repair; BB650 saved two
chunks before its first failure. Version 0.5.29 preserves the original provider
error when the shared guard stops retries and exports selectable partial-chunk
recovery artifacts with exact-episode restore and existing fingerprint checks.
See [incident and recovery evidence](BB650_BB652_RECOVERY_2026-11-15.md).
Shipped `6c17231`: 276 tests passed (two Git tests required unsandboxed retry),
archive validation passed, and [run 43800183061](https://github.com/courtjester15/ManaIntel/actions/runs/43800183061)
deployed Pages successfully. BB652 resumed both saved quarters but its one provider
call returned another 503; it remains failed, zero picks. The new artifact was
downloaded and exact restore verified offline for both episodes. BB650 remains
retryable 1/3 and was deferred during the observed outage; eligible November 16
at 1:00:45 a.m. EST. Live catalogs match 144 episode records/546 picks. Next:
inspect BB650's normal retry, then reconsider BB652 only after observed provider
recovery; no caps/coverage guards were relaxed. R2 remains the feature priority.

The review workspace now supports complete field corrections, explicit outcomes, readable previews and saved-correction/revision protection. See the [November 14 review batch](REVIEW_WORKSPACE_2026-11-14.md). Published data remains 142 episodes/546 picks; BB725 has two picks, and BB652/653 are exhausted. R2 remains open: FF538’s uncovered 1527–1538 sentence still needs an independent source check. Visual browser QA is unavailable. The punctuation alarm was diagnosed as a Windows scratch-reading error; publication text is intact. Source-to-catalog validation and a blocking staged-publication guard now ship in 0.5.28.

Keep answering: **Who recommended what, when, and why?** MTG Fast Finance and Brainstorm Brewery are the supported sources. Improve the existing Python pipeline, static archive, remote playback and durable overrides before adding infrastructure.

See [Working agreement](WORKING_AGREEMENT.md) for how work is selected and shipped, and [Runbook](RUNBOOK.md) for production operations.

## Existing foundation

Already built: two podcast adapters; bounded processing/backfill/retries; private transcripts/checkpoints; auditable attempts; explicit clock parsing; searchable episode/card views; source/status filters; card images and name resolution; timestamp playback; a review editor and durable overrides; validation/tests; automated persistence and Pages deployment.

These are foundations to improve, not features to rebuild. A successful workflow differs from a faithful extraction. Needs-review output is published uncertainty, not a human-approved result.

## Milestones

| Version | Theme | What Jason should notice |
| --- | --- | --- |
| 0.6 | It runs reliably | Fewer failed episodes; understandable failures and deliberate recovery. |
| 0.7 | Reviewing is easy | Check an odd pick against audio and correct it with little friction. |
| 0.8 | Useful memory | Follow a card's history and return to useful searches. |
| 0.9 | Interesting patterns | See repeat recommendations and overlaps with coverage stated clearly. |
| 1.0 | A dependable small product | Give someone the link and expect them to understand and use it. |

Version numbers follow delivered capability. Patch releases fix the current milestone; minor releases require the evidence below. Documentation edits and ordinary backfill do not earn version bumps. App/pipeline, schema and prompt versions remain separate audit concepts.

## 0.6 — Dependable processing

**Outcome:** Failures usually have an understandable cause and a bounded way forward, without Jason bringing every one to chat.

Work in this order:

1. **R1: Honest health baseline.** Summarize recent attempts by source and deployed version. Separate initial processing, retries, forced experiments, no-ops and deploy-only jobs. Show episode outcomes, review backlog, recurring failure reasons, model-call counts and checkpoint reuse. Start with existing journals; a report can precede a small status-page improvement.
2. **R2: Representative evaluation.** Build on existing tests with small sanitized cases for both shows: content omissions, weak boundaries, ambiguous names and bad clocks. Include lessons from FF 494 and BB 666/667 without committing full private transcripts. Structural correctness and source-content accuracy are separate checks.
3. **R3: Actionable failures.** Improve the existing status view with the last actual attempt, reason, retry/intervention state and next useful action. Distinguish an old displayed failure from a new regression. Preserve token-free static-site retry links.
4. **R4: Deliberate model/prompt changes.** Compare a bounded representative sample before changing defaults. Preserve evidence and known-good results. Use the responding free-tier configuration; avoid repeatedly probing a model already shown unavailable.
5. **R5: Predictable historical progress.** Check that new releases, backfill, retries and the low-pick queue share capacity sensibly. Explain processed coverage and remaining unknowns. An episode-number gap alone does not prove a feed item is missing.

Working release gate:

- Relevant regressions pass; there are no duplicate identities, lost published picks or silent acceptance of missing coverage.
- Report at least ten real non-noop episode attempts across both shows and at least seven days. Initial target: at least nine reach a usable publication. Include failures and show retries separately; do not generate calls just to fill the sample.
- Usable means evidence-backed picks or an explicitly verified no-recommendations disposition. An unexplained empty extraction does not count. Report needs-review publications and independently checked correctness separately.
- Representative source/evidence spot checks document remaining quality limits. Green schema validation alone does not establish accuracy.
- A user can understand a failure and recovery state from the app/runbook. Exact recovery, persistence and deployment have been exercised without damaging prior results.

These are working targets, not an uptime promise. Do not lower them merely to declare the milestone finished. Small clarity/review improvements can proceed while production evidence accumulates; stay on 0.5.x until the gate is met.

## 0.7 — Reviewing is easy

**Outcome:** Check an odd pick, listen nearby and correct it in one short visit.

- Improve the existing review queue by grouping actionable reasons and prioritizing consequential uncertainty.
- Keep audio context visible while checking a card, printing, recommendation or timestamp.
- Make the prepared correction and its before/after effect obvious; support small related batches where useful.
- Distinguish machine output, machine uncertainty and human correction. Preserve original extraction and overrides.
- Improve card/image readability where actual use exposes problems; retain the working static interface.

**Gate:** Demonstrate correct/exclude/add/approve flows; prove rebuild/reprocessing preserve overrides; exercise playback/error fallbacks; show a short before/after walkthrough. Keep the copied-payload/authenticated-workflow boundary unless Jason chooses a different architecture.

## 0.8 — Useful memory

**Outcome:** Understand a card's recommendation history without hunting through episodes.

- Start with **Pick history** in the existing card detail. Order recorded picks by episode date and show the source, printing or finish, reason, review state, and timestamped audio link. Group verified identities across shows, preserve original names, and leave unresolved matches separate. Label a mentioned price separately from an explicit buy target. Link to external card or market research when the relevant card or printing is resolved.
- Follow with a browser-local watchlist that opens a filtered view of saved cards' recommendation histories. Use the existing static archive data.
- Show first/most recent **recorded** recommendations, episode, known contributor, review state and evidence/audio links.
- Add useful filter combinations, shareable filtered URLs and browser-local saved searches.
- Compare the two shows and attributed contributors. A show-level host list does not establish who made a pick; unknown attribution stays unknown.

**Gate:** Representative questions work across both shows; verified name variants do not fragment histories; links retain context; incomplete coverage and missing attribution are labelled. Existing URLs and pick identities remain usable.

## 0.9 — Interesting patterns

**Outcome:** Discover something interesting and inspect exactly what supports it.

- Add a **Mentioned again** cue to recent picks when the archive contains an earlier recommendation for the same verified card. Link to the earlier takes and distinguish matching, different, and unknown printings. Show cross-show overlap with the same evidence and coverage limits.
- Compare explicitly attributed changes of position only where the source supports them; preserve both statements.
- Show processed date range, eligible-record count, review-state inclusion and coverage limitations beside each observation.
- Count distinct recommendations/episodes rather than duplicate transcript fragments; make results reproducible from archive data.

**Gate:** Every observation links to contributing records and explains its denominator. Check sparse coverage, uncertain attribution, overrides and duplicate mentions. These are archive observations, not financial-performance scores, investment predictions or source-reliability rankings.

## 1.0 — A dependable small product

**Outcome:** Send a friend the link; they can browse, verify a recommendation and understand uncertainty.

- Clear first-visit explanation, useful empty/error states and readable desktop/mobile browsing.
- An observed operating history with honest dispositions for recurring exceptions.
- Review, playback, search, history and small observation features work together clearly.
- Tested rebuild/export/restore preserves records, overrides, identities and links; private diagnostics retain their documented boundary.
- A concise maintenance guide explains normal operation, credentials, bounded recovery and known limitations.

**Gate:** A documented representative walkthrough, tested rebuild/restore, no unresolved data-loss/publication-corruption defect, and a recent thirty-day operating summary including failures/no-ops/reviews. Full historical coverage, accounts and a database are not prerequisites.

## Current work queue

One improvement batch is active at a time. Production defects interrupt this order.

| ID | Priority | State | Next concrete result |
| --- | --- | --- | --- |
| R1 | Shipped | Complete | Read-only health-report CLI, [baseline](HEALTH_REPORT.md), and reports in processing-workflow summaries/artifacts. Source/version/configuration cohorts, separate experiment/retry denominators, deployment evidence and backlog. |
| R2 | First | In progress | [Evaluation inventory](EVALUATION.md) has 75 scoped assertions across both shows. BB678's late starts and FF542's Leviathan omission were corrected. Next: inspect the first naturally retained ordinary clock rejection under 0.5.43 before considering a replay or recovery. |
| R3 | Shipped | Recovery clarity follow-up | Status distinguishes temporary provider outage, observed provider capacity refusal and local budget stops; shows remaining attempts and eligible-after/since times. Exhausted retries cannot promise scheduled recovery. |
| R4 | Next | Repair fallback rollout | The December 13 paired pilot supports 3.6 for short adaptive clips. Observe ordinary fallback use and resulting episode outcomes before expanding routing. |
| R5 | Active | Bounded rollout | Shared Pacific-day capacity ledger and nightly cleanup implemented in 0.5.15. The 0.5.37 production no-op persisted its journal and skipped Pages; watch the first ordinary scheduled equivalent. For historical work, inspect FF 495 and the bounded BB 663 review continuation before the older boundary cohort. |
| 0.7 work | Partial delivery | Review workspace 0.5.27; prioritized queue 0.5.30 | Effective-evidence categories, source/issue/search filters, shared links and direct listening/correction actions. Human approvals excluded; mixed/unknown reasons retained. Next: visual/playback verification, then bounded source checks from the queue. |
| Card history | Shipped in 0.5.25 | Implemented; browser visual QA pending | Pick history in card details groups verified identities across shows, preserving variants, uncertainty, speaker/price context and listening links. Summary links open history directly. Follow with Mentioned again/watchlist after visual verification and usage evidence. |

The October 15 incident fixes shipped in 0.5.10: BB 666 published three picks as needs_review; BB 667 published three as complete. The R1 report shipped in 0.5.11 and adds no inference calls or scheduled development. Its first fourteen-day window contains only five initial attempts (two usable) alongside many forced recoveries; current catalog failures are zero but forty episodes need review. GitHub job reads are bounded, and unobserved deployment outcomes remain unknown. This does not satisfy the sustained-reliability gate. Start the next authorized improvement pass with R2 unless new evidence changes the priority.

R1 follow-ups: observe the journal-only Pages gate under R5. The eight legacy
catalog source labels were repaired in 0.5.26. Keep the current health snapshot
separate from historical attempts and independent source-accuracy evaluation.
Implementation: `src/ffw/health.py`; validation: `tests/test_health.py`;
baseline evidence: `state/health-baseline.json`.

R1 delivery evidence: implementation commit `87ab009`; [production run 38846756441](https://github.com/courtjester15/ManaIntel/actions/runs/38846756441) passed tests, archive validation, the health-summary step, report upload and Pages deployment. Downloaded and inspected `health-38846756441-1` (Markdown plus sanitized JSON; GitHub metadata available, bounded at 60 job reads with zero read errors). Locally, 168 tests ran successfully with three optional PyYAML skips; archive validation passed. No inference calls or episode retries were made for R1. Next authorized batch: R2's compact representative evaluation.

October 16 schedule experiment (0.5.12): shift main triggers to 20:17 / 00:17 UTC, aiming at evening processing after observed scheduler delays. Flash Lite recorded 39 successful and zero failed responses at 22:00–24:00 EDT across eight attempts on four dates; only five attempts produced usable results, and recovery/version selection bias prevents a causal claim. Preserve six-hour cooldown, three-attempt cap, optional-queue gates and free-tier defaults. No inference probes are needed for this change. Follow-up under R5: compare actual call times and episode outcomes after two weeks of ordinary work; UTC triggers shift an hour earlier locally in winter. R2 remains the next feature batch. Shipped as `fddfe7d`; [production verification](https://github.com/courtjester15/ManaIntel/actions/runs/38976982887) passed tests, archive validation, health reporting and Pages deployment. Local suite: 168 tests, three optional-dependency skips. No inference calls or episode recoveries were performed for this schedule-only release.

After a batch, update its state, result, evidence/commit and next action here. Blocked work needs a specific prerequisite; choose independent useful work rather than repeating the same failed attempt.

## Outside this roadmap

November 13 MTGStocks runner pilot: **NO-GO through the tested public route**.
[Run 43543988228](https://github.com/courtjester15/ManaIntel/actions/runs/43543988228)
confirmed Atom discovery (five Weekly Winners, October 16–November 13), then the
newest article returned HTTP 202 with `X-Amzn-Waf-Action: challenge`. Stopped after
two source requests; no alternate-route bypass, historical fetches or accepted
pickup rows. [Recon and retained evidence](MTGSTOCKS_RECON_2026-11-13.md) separate
link discovery, section confirmation, workflow success and ingestion failure.
Probe workflow stays on its isolated branch; production schedules, podcast code,
UI and published archive are unchanged. Next for this candidate: supported permitted
content access and public-reuse clarification before another pilot. A passing
pilot would unlock only a compact card-level Collection Pickups tab, daily newest
priority and at most one older article per run; no watchlist, dashboard integration
or podcast cross-links in v1. R2 remains the active roadmap priority.

Additional sources, generic source-schema migration, live prices, portfolios, performance scoring, alerts, ManaSpec integration, accounts, a hosted database/backend, paid-provider commitments and a large framework/redesign project remain separate product decisions. Limited archive observations in 0.9 are in scope; general market analytics are not.

It is fine to stay on a minor version, skip an unhelpful idea or keep the project quiet between requests. This roadmap creates no scheduled feature-development runs; existing GitHub schedules continue processing episodes.

October 16 R2 first batch: added `tests/test_representative_evaluation.py` and [evaluation inventory](EVALUATION.md). Invented minimal cases cover separated BB recommendation windows, weak endings in both shows, and omitted content despite plausible timing. Existing timing/ambiguous-name/recovery tests are mapped explicitly; private transcripts remain private. No inference calls or runtime/default changes; no version bump. R2 remains in progress pending independently checked expected-pick cases. Delivered as `c2b6358`; [production run 38998021623](https://github.com/courtjester15/ManaIntel/actions/runs/38998021623) passed tests, archive validation, health reporting and Pages deployment. Local suite: 171 tests passed with three optional PyYAML skips; archive validation passed. No episode processing or inference calls were triggered.

October 16 review-automation batch (0.5.13): [40-episode audit](NEEDS_REVIEW_AUDIT.md) guided an independent issue ledger, mixed-reason-safe name verification, out-of-audio clip abstention, and extraction guidance separating source caveats from extraction uncertainty. Added conservative advertised-topic casual handoffs (two topic terms, no new-pick cue), including final-selection language. Transcription cache identity is now separate from extraction prompt identity so extraction-only changes reuse audio evidence. Twelve new semantic/integration regressions cover mixed warnings, valid name-only resolution, audio bounds, boundaries and source caveats. Offline replay resolves FF 495's boundary while four other available snapshots remain uncertain; no blanket status migration. R2/R4 remain in progress: independent source accuracy and broader multi-window/alignment recovery are not established. Next: inspect the bounded FF 495 retained-transcript pilot, then implement quote-to-audio alignment before expanding to old records. Initial implementation `f6fd301`, refinements `d1b5bff`/`86f032a`; [deployment 38999798337](https://github.com/courtjester15/ManaIntel/actions/runs/38999798337) passed. [Pilot 38999890733](https://github.com/courtjester15/ManaIntel/actions/runs/38999890733) reused the retained transcript, resolved FF 495 boundary, retained all four card names, and correctly left timing unresolved. Its less-specific printing output exposed a preservation gap; the 0.5.14 follow-up below fixes it.

Review pilot safety follow-up (0.5.14): forced reprocessing now preserves known printing/foil identities as well as card coverage, including distinct variants and pick multiplicity. Restored FF 495's four original recommendation records/IDs from its retained published baseline, kept the newly supported topic boundary, and recorded the restoration and unresolved timing explicitly. The rejected pilot candidate remains in its private reprocessing artifact. Local full suite: 186 passing with three optional-dependency skips, plus the new end-to-end printing-preservation test passing separately; production suite includes 187 tests. No additional inference attempt was made. Remaining 40-episode backlog has not been mass-approved. Next bounded task: quote/audio alignment and coverage repair using retained evidence, before cohort recovery or relaxing timing gates. Shipped as `de6de66`; [production run 39000225561](https://github.com/courtjester15/ManaIntel/actions/runs/39000225561) passed all 187 tests, archive validation, health reporting and Pages deployment. Verified served Pages JSON: four original FF 495 records, specific Rainbow Foil printing restored, advertised-topic end signal present, needs_review retained. Pilot journal records exactly one successful Flash-Lite extraction call and retained-transcript reuse. Checkout synchronized; no further recovery attempt or automatic approval performed.

October 19 reliability repair batch (0.5.15, validation in progress): inspected private retained FF 537 and BB 663 evidence. FF 537 has suspect chunks 1/2/4; BB 663 has 1/4. FF 495 also exposes a final-chunk overrun relative to stated audio duration missed by the prior detector. Added bounded incremental repair, bounded subdivision of rejected repair clips with durable child checkpoints, unique exact-quote alignment, and stable published identities across timestamp repairs. Original full text and rejected payloads remain private. Shared Pacific-day request reservations include failures, schema fallbacks, extraction and verification; the configured 48-request ceiling is a conservative application budget, not measured provider quota. Optional work reserves sixteen requests for primary work and is capped at sixteen requests/run and two episodes/night. Nightly opportunities move to 04:17/05:17 UTC; rollout remains gated until pilot evidence supports an issue cohort. No blanket review approval. Next: inspect three bounded pilots, enable only demonstrated cohorts, then measure new-review rate and historical backlog separately. Deployment and pilot results pending.

Pilot evidence so far: [release deployment 39358551114](https://github.com/courtjester15/ManaIntel/actions/runs/39358551114) passed production checks and Pages. [BB 663 pilot 39358654854](https://github.com/courtjester15/ManaIntel/actions/runs/39358654854) reused retained evidence, repaired chunks 1/4 and published three recommendations as needs_review; eight new model calls, archive validation and Pages passed. [FF 537 pilot 39359069116](https://github.com/courtjester15/ManaIntel/actions/runs/39359069116) saved a repaired first chunk, then stopped on MAX_TOKENS in a 112.5-second repair clip (nine calls). The changed-input follow-up permits one further subdivision, still under the same eight-call rescue cap, and resumes successful children. No unchanged blind retry, quota probe or blanket approval. Local suite: 198 tests pass, plus the saved-progress scheduling regression and workflow checks. Rollout variables remain disabled pending the next inspected results.

October 19 final bounded outcome: [refinement deployment 39359841739](https://github.com/courtjester15/ManaIntel/actions/runs/39359841739) passed checks and Pages. [FF 537 continuation 39359859403](https://github.com/courtjester15/ManaIntel/actions/runs/39359859403) reused saved work and saved more clips, then stopped on provider 503 after four requests; validation and Pages succeeded but the episode remains failed with no published picks. The shared ledger recorded 28 requests for the outgoing Pacific day (including seven preceding rollout) and a thirty-minute provider cooldown ending 03:09 UTC October 20. No new calls were made during that stop. BB 663's three picks were verified in served Pages JSON; timing remains unresolved. FF 495 was not live-attempted in this session because the provider stop applied first.

Final follow-up: cache-aware older-record selection with bounded fresh fallback (all 27 older-than-fourteen-day review records lack retained files), saved-checkpoint progress accounting, exact inspected-pilot dispositions and independent review/publication outcomes. Local full suite: 199 tests pass, archive validation passes. Offline production-state preview selects the FF 495 timing-review pilot first. The durable queue records that pilot (three cohort attempts maximum) and one additional FF 537 retained-progress recovery; the latter is an inspected exception after its exhausted ordinary attempts, not a reopened global retry gate. Each continuation still needs new saved progress. Enable the nightly timing/boundary trial and future scheduled incremental processing after final deployment verification. Next: inspect actual pilot/review outcomes and first older boundary cohort, then expand consumption only if verified useful throughput supports it. No under-10% review claim, source-accuracy claim, mass approval, paid-provider use or quota-cap increase was made.

Rollout verified: final implementation `6fe4823`; [production 39361221335](https://github.com/courtjester15/ManaIntel/actions/runs/39361221335) passed the 199-test suite, archive validation and Pages deployment. Repository variables now enable `FFW_CLEANUP_ENABLED=true`, `FFW_CLEANUP_ISSUES=timing,boundary` and future scheduled incremental repair. [Cleanup verification 39361222070](https://github.com/courtjester15/ManaIntel/actions/runs/39361222070) passed tests/preflight, honored the outside-nightly-window stop, made no episode attempt or inference request and left the shared count at 28. The preceding rollout check caught an inherited-cohort test-fixture leak before processing; fixture/workflow test environments were isolated and the corrected runtime check passed. Saved-progress budget deferrals are summarized explicitly rather than reported as blocked failures; attempt outcomes remain independently recorded. Public Pages JSON verified version 0.5.15, BB 663 three needs-review picks, FF 537 failed/zero picks, and FF 495's four existing needs-review picks retained. FF 495's apparent overrun is relative to the stated duration; its actual audio alignment remains to be checked by the queued pilot. Next action belongs to the bounded nightly queue, with no further live calls made during provider cooldown. Neither pending recovery nor review reduction is claimed complete.


October 20 owner-requested reliability fixes (0.5.16, verification in progress): removed the optional clock cutoff that discarded delayed cleanup run 39400708326 at 05:26 EDT. Per-request daily limits, primary reserve, cooldowns and two cleanup episodes/day remain. Fixed sticky timing debt: record affected original chunks, use the latest successful repair to clear that chunk, and distinguish <=one second validated final-endpoint rounding from material clock correction. Legacy unknown corrections remain conservative; ambiguous names, boundaries, missing content and identity preservation remain gated. Regression checks include delayed selection with capacity enforcement, latest-repair precedence, small endpoint rounding and clearing a repaired episode's historical warning. Next: deploy and inspect FF 537 saved-progress recovery and bounded cross-show review pilots; report actual dispositions separately from deployment.

Release deployment [39537516659](https://github.com/courtjester15/ManaIntel/actions/runs/39537516659) passed production checks and Pages. Local full suite: 203 tests pass, archive validation passes. [FF 537 recovery 39537535091](https://github.com/courtjester15/ManaIntel/actions/runs/39537535091) saved clean repairs of chunks 2/4 with nine calls; one suspect chunk remains. A concurrent owner housekeeping commit caused its state push to be rejected. Recovered its journal and charged requests from retained artifacts; private checkpoints/transcripts remain available for continuation. Follow-up rebuilds adjusted legacy repair parents from saved children, with no calls when all children are retained. Actual observed final endpoint rounding (0.360/0.398 seconds) motivates the one-second rounding bound; >one-second corrections remain reviewable. No existing review record is blanket-approved.

FF 537 continuation [39538144167](https://github.com/courtjester15/ManaIntel/actions/runs/39538144167) repaired chunk 5 and published one needs-review pick (five requests), with validation and Pages successful. Retained source inspection found four recommendation discussions at approximately 786/952/1080/1299 seconds. The section detector missed "What is your first selection this week?" and "move on over to" the advertised topic, selecting only the final discussion. Added a sanitized four-discussion regression; offline source replay now bounds the section at 782–1370 seconds. Quote realignment must retain newly recovered recommendations rather than replace them with the old partial baseline. Historical artifact recovery now restores only the exact requested episode so other episodes' newer cached progress survives. Next: deploy, re-extract/repair FF 537 and inspect BB 663 within remaining shared request capacity.

Final timing pilot [39538939487](https://github.com/courtjester15/ManaIntel/actions/runs/39538939487) reused chunk 1 children at zero calls, then repaired chunk 3 with four calls. Its 1.322-second endpoint overrun correctly prevented review clearance and preserved the existing publication; Pages passed. This exposed another sticky-cache path: a material clipped repair was reused forever. Material endpoint drift now subdivides only the affected cached clip; a production-shaped regression demonstrates two new child calls while all other quarters are reused. Bounds are not relaxed above one second. Shared observed requests now 35; no provider quota/cap increase.

[FF 537 full extraction 39539613456](https://github.com/courtjester15/ManaIntel/actions/runs/39539613456) completed timing validation with two refined-child calls and one extraction (38 shared requests total). The retained candidate has four recommendations and no section/timing warnings, but omitted the previous Llanowar Elves foil flag; the publication guard correctly preserved the one-pick baseline. Added unique exact-quote-backed retention of omitted printing/foil fields without discarding new recommendations. Explicitly conflicting fields and multiple variants still abstain. Regression proves the old foil/ID and additional recommendation all survive. Next: verify final publication and bounded Brainstorm sample; no accuracy claim follows solely from model approval.

October 21 completion evidence: [FF 537 publication 39541102549](https://github.com/courtjester15/ManaIntel/actions/runs/39541102549) passed checks and Pages, publishing four recommendations as complete, retaining the prior foil and pick identity, and clearing timing/section warnings. One extraction request; no new transcription. Marked its coverage pilot complete to prevent another automatic attempt. Final identity spot check mapped extracted "Ojer Axonl" to canonical Ojer Axonil using the retained discussion's 2RR/4-4, damage replacement and transformation details, verified against the publisher's LCI notes and an exact Scryfall response. Original extracted name/ID remain; this is one inspected catalog mapping, not broad fuzzy approval or whole-episode independent audio certification.

[BB 663 timing check 39541488387](https://github.com/courtjester15/ManaIntel/actions/runs/39541488387) saved clean chunks2/3 in eight calls; the cancelled typo-GUID run39541456903 skipped processing but its final journal commit raced the correct run's push. Recovered the eight calls/journal from retained artifacts (47 shared requests total). Production writers now fetch/rebase before push, regenerate only the derived Markdown journal from combined JSON evidence, and retry at most three times. Real archive/state conflicts stop without choosing a side. Local integration regressions exercise the cancelled-journal race and conflicting archive updates. Next: one cached BB663 continuation and actual review outcome, then ordinary FF495/older-cohort queue; no more quota expansion or unchanged inference attempts.

Final deployed outcome, October 21: implementation through `c440cf7`; [release39542402993](https://github.com/courtjester15/ManaIntel/actions/runs/39542402993) passed production checks and Pages. Full local suite:210 tests pass, including real local Git race/conflict regressions; archive validation passes. FF537 is published complete with four recommendations, prior foil/ID retained, section and timing warnings cleared, and the inspected Ojer catalog spelling mapped without changing its raw extraction/ID. [BB663 continuation39542406624](https://github.com/courtjester15/ManaIntel/actions/runs/39542406624) recomputed chunk4 from cached clips, saved a validated final-chunk clip, then honored the configured48-request Pacific-day ceiling (one new call). Persistence succeeded under the new helper; Pages succeeded despite the episode attempt's capacity failure. Three published BB663 picks/known Edgar printing remain intact; timing review is NOT cleared. Its exact inspected queue entry permits one continuation after six hours and restored daily capacity, using saved progress; no global retry gate reopened. Current daily count is48, not a measured provider quota. No further live calls in this pass. Next: actual BB663 review outcome, FF495 pilot, then older boundary cohort under existing limits; sustained reliability/source-accuracy gates remain open.

October 21 FF489 incident (0.5.17, deployment/recovery verification pending): run39545637621 hit the already-exhausted configured Pacific-day budget before its first Gemini request, yet downloaded/prepared audio, incremented attempt_count and published failure metadata. This was an application-capacity gate, not evidence of bad episode input or a Gemini response. Added read-only shared-capacity preflight before episode discovery/download/attempt creation, explicit run-level capacity-deferred selection evidence, separate health classification, and waiting-for-capacity/detail wording for historical capacity errors. Corrected FF489 scheduling count1 to0 after checking zero model-call events; original journal/history retained. Next: bounded recovery with currently available capacity, then actual archive/Pages outcome.

FF489 recovery [39711837368](https://github.com/courtjester15/ManaIntel/actions/runs/39711837368) made 16 calls, saved clean repairs of original chunks1/2, and stopped for a bounded continuation. Pages deployed its actual incomplete outcome; no picks are published yet. Remaining diagnostics exposed a clamped last-chunk tail being misclassified as nonexistent chunk5; fixed that assignment with a four-audio-chunk regression. Repair-progress deferrals now say "repair continuation queued" and show retry eligibility, while application-capacity stops say "waiting for capacity". One exact inspected coverage continuation is queued after six hours (eligible approximately 04:39 EDT October 22) and fresh Pacific-day capacity; failed unpublished inspected coverage precedes older published review pilots without bypassing cooldown or request limits. Current Pacific-day count 47/48; no further live calls in this pass. Next: actual FF489 continuation outcome, then existing review queue. This is saved progress, not a completed episode or a source-accuracy claim.

Capacity preflight also checks a fresh episode's known minimum (one call per declared audio chunk plus extraction), so a lone remaining request cannot start another full episode. This is a read-only estimate, not a promise that model repair will fit; saved-progress continuations still use the per-request hard gate.

FF489 fix validation:214 tests pass, archive validation passes, Node syntax and queued-status rendering checks pass. Offline queue preview selects the exact FF489 coverage continuation after cooldown and ahead of published review pilots. In-app browser timed out; public assets/data are checked directly, with no external-browser or desktop-control fallback.

FF489 release verified: implementation `1438474`; [deployment39713754745](https://github.com/courtjester15/ManaIntel/actions/runs/39713754745) passed production tests, archive validation, persistence and Pages. Public app.js contains the queued-repair wording and retry-eligibility details. FF489 remains unpublished with two original chunks repaired and one corrected final-chunk continuation queued; no completion claim. Local full suite214 passing; Node status rendering/syntax checks passed. Scratch preview/apply reclaimed0 MiB; only this pass's disposable test logs/preview were removed, incident/checkpoint evidence preserved.

October 22 metadata/status incident (0.5.18, validation pending): FF537's four published picks retain three explicit printing descriptions, but all host arrays are empty and Llanowar Elves omitted its spoken bonus-card/artist description. Inspected retained `oct20-537-published/0537-reality-fracture-deep-dive.json.gz`: repaired recommendation segments have null speakers; extraction previously received only section segments, excluding the host introduction. Restored Llanowar's literal supported description (Secret Lair bonus card, Pauline Voss art; 1299–1334 seconds), preserving ID/foil/timing. No invented catalog number or per-pick speaker assignments. Extraction now receives bounded introduction/post-section context with explicit scope rules and instructions to retain variant details; transcription cache version remains unchanged. Published host attribution is protected against later loss/change alongside printing/foil. FF488 run39871229338 failed on Gemini 503 high demand in a split repair of chunk3/4, after seven requests, with saved checkpoints and retry eligibility October23 01:28 EDT. Pages succeeded. Review not_applicable means extraction never completed; UI now says Not extracted. No unchanged immediate retry during provider cooldown. Next: source-audio attribution check for FF537 (null transcript labels cannot establish per-pick hosts), and FF488's due saved-checkpoint retry. No broad accuracy or episode-completion claim.

Further retained comparison: the original 0.5.14 FF537 snapshot in oct20-bb663 contains speaker labels (253/995 segments), but also clamped timestamps and duplicated text with conflicting speaker labels. Later repaired snapshots have no labels. Repair replacement now retains a label only for an unchanged utterance of at least eight words unique in both transcripts; repeats/conflicts are not matched by time or guessed. Existing 537 unlabeled retained evidence is not automatically relabeled from that unreliable snapshot. Its missing pick attribution remains explicitly unresolved.

Local verification:218 regression tests pass; archive validation and Node syntax/review-label rendering checks pass. Four focused regressions cover bounded metadata context, attribution loss/conflict, stable identity after printing correction, and exact-utterance speaker retention. No new model calls or mass review-state changes. Deployment verification pending.

0.5.18 deployment verified: implementation66270e4, production run39891848812 passed all checks and Pages. Served index reports0.5.18; served script has Not extracted and host attribution unavailable wording; corrected FF537 printing retains pick-e66afcdee199e602. Browser verification timed out in Codex's in-app browser; no external-browser/desktop fallback. Scratch preview/apply reclaimed0 MiB and this pass's test log was removed. FF488 remains a retryable provider failure, not a completed extraction; FF537 per-pick host attribution still needs an independent audio check.

October 22 FF537 attribution recovery (0.5.19, validation pending): the existing source has the necessary voice context even though repaired transcript segments lost labels. Added an exact-episode, manual-only metadata recovery using the original introduction plus the continuous established recommendation discussion, bounded to eight picks, a 150-second introduction, a 960-second discussion and exactly two model readings with no schema fallback/retry expansion. A host is filled only when both readings agree on a first name anchored by a unique intro quote and each supplies a unique supported recommendation quote near that published pick. Conflicting/ambiguous assignments abstain. Existing hosts, picks, IDs, printings, timestamps, processing/review status and human overrides are protected; no transcription regeneration or review-gate clearance. Full response evidence remains in the existing private reprocessing artifact; accepted compact attribution provenance is public alongside picks. Shared request accounting/preflight applies, and audit entries label this as metadata recovery rather than initial episode processing. Next: validate, deploy and inspect one bounded FF537 audio pilot; the output remains model-derived attribution, not independent human voice verification.

Local validation: full suite225 passing, plus the added live-adapter boundary regression passing (226 tests total now); workflow/YAML checks and archive validation pass. The adapter regression verifies two calls maximum, disabled schema fallback/SDK retries and durable private response evidence. Failure/disagreement regressions preserve publication files, IDs, variants, timing and review state. Deployment and the single FF537 pilot remain pending.

FF537 pilot setup evidence: release39893458472 passed checks/Pages and serves0.5.19. First manual run39893645967 was cancelled during slow Ubuntu package downloads before installation/episode processing (zero model calls). Fresh runner39894529708 completed setup quickly but exposed a workflow-isolation defect: manual FFW_RECOVER_HOSTS=true and a nonnumeric timing mode leaked into network-free tests; tests stopped the run before episode processing (zero model calls, original publication unchanged). Test-step recovery flags are now explicitly disabled and numeric timing bounds fixed at2 in both writer workflows, with a YAML regression asserting isolation. Next: deploy that correction and run the unchanged two-call audio pilot; no provider recovery has yet been attempted.

Workflow-isolation correction verified locally using the real main-workflow test-step environment over deliberately enabled host-recovery and retained-transcript inputs:227 tests pass. Both test steps now isolate host recovery, retained transcript selection and numeric timing limits; the actual processing step retains the requested mode. No model calls have been spent on the two setup/test-stopped jobs.

October 23 recovery closeout: the workflow-isolation correction deployed successfully in [39894902274](https://github.com/courtjester15/ManaIntel/actions/runs/39894902274). The already-completed [FF537 pilot 39894929146](https://github.com/courtjester15/ManaIntel/actions/runs/39894929146) spent exactly two successful Flash-Lite calls and recovered Yavimaya/Cliff and Llanowar Elves/James. Sage of Hours remained unattributed because readings disagreed; Ojer remained unattributed because qualifying evidence was insufficient. Four picks, IDs, printings, foil and timestamps were preserved; processing/review state was retained with a metadata-recovery provenance entry. Pilot checks and Pages passed; latest [Pages run 39936055584](https://github.com/courtjester15/ManaIntel/actions/runs/39936055584) also passed, and served FF537 data retains those assignments. These are model-derived hosts, not independent voice verification. No repeat pilot or new model calls in this session.

October 23 R2 evaluation batch: added a sanitized seven-pick inventory for FF537 and BB667, private evidence hashes/navigation windows, a read-only candidate comparator and semantic regressions. Expectations were checked against retained transcript discussion separately from candidate summaries; independent audio ground truth is still absent and R2 remains in progress. Baseline comparison: FF537 matches 19 scoped assertions; BB667 has two findings in 12 assertions (historical Fire Crystal price movement presented as an entry target, omitted full-art preference). Archive/overrides/review states unchanged. No runtime/prompt/model-default change or version bump. Next: audio-check those two findings before durable correction, then extend independent source checks across both shows. Validation and deployment evidence follow below.

R2 batch local verification: full suite 234 tests passed with the existing local tzdata/PyYAML dependencies and Git subprocess access; the subsequently added malformed-candidate regression also passes (eight focused evaluator tests, 235 total now). Archive validation and diff whitespace checks pass. The initial sandbox run exposed missing dependency paths and sandbox-blocked Git/tempfile operations; rerunning with the existing dependencies and appropriate execution permissions passed. No production data edits or inference calls.

R2 batch shipped as `fba67e4`; [production run 40036928729](https://github.com/courtjester15/ManaIntel/actions/runs/40036928729) passed network-free tests, archive validation and Pages deployment. This ships offline evaluation support, not a change to episode recommendations or model defaults. Required scratch preview/apply reclaimed 0 MiB. Remaining next action: independently audio-check the BB667 field findings, then extend the source-checked evaluation sample; FF537's other two hosts remain unknown.


October 29 FF484/485 recovery fix (0.5.20): retained FF485 evidence proved an advertised-topic mention inside the next-pick introduction cut Cards to Watch at 1259 seconds, omitting Academy Manufactor and The Earth Crystal. Topic handoffs now abstain when nearby explicit pick-introduction language contradicts the boundary. Offline replay includes both omitted discussions; the unproven ending remains needs_review. Both scheduled runs now use retry-aware selection: releases within seven days first, due bounded retries next, untouched historical backfill last. Cooldown, attempt caps, manual gates and shared capacity remain enforced. Saved split-recovery call-budget stops are classified as local repair progress; UI says paused with saved progress and explains that eligibility is not a running job. No model/prompt defaults or chunk sizes changed. Next: verify deployment, run one retained-transcript FF485 recovery preserving existing picks, then inspect one FF484 continuation; record actual outcomes below. R2 remains in progress; this production omission takes priority over new evaluation expansion.


0.5.20 verification: implementation `2e8d555`; release [40992277147](https://github.com/courtjester15/ManaIntel/actions/runs/40992277147) passed production tests, archive validation and Pages. Local suite238 passing; selector-focused19 passing after the final new-release ordering assertion, Node syntax/status rendering and archive validation pass. Served app has the paused-progress wording. FF485 [40992294229](https://github.com/courtjester15/ManaIntel/actions/runs/40992294229) reused retained transcript and spent one extraction call, recovering a four-pick candidate. Protection correctly rejected Starting Town's changed printing (Final Fantasy to Foils); no protection bypass was added. Inspected merge preserves the two original recommendation objects exactly and adds only Academy Manufactor and Earth Crystal from the candidate/retained discussion. New records retain needs_review and show-level unknown attribution; false original set detail removed and Earth Crystal ends before the preview handoff. Original private candidate is retained locally under .tmp/ff485-candidate with .keep. No independent audio/host accuracy claim or review approval.

FF484 [40992782564](https://github.com/courtjester15/ManaIntel/actions/runs/40992782564) made six calls, reused three checkpoints and validated repairs of original chunks2/5. Remaining chunk7 triggered the intended two-chunk saved-progress pause. Episode remains unpublished with zero picks; workflow reports failure while validation/persistence/Pages succeeded. Next eligible retry2026-10-30 04:39 EDT under unchanged cooldown/three-attempt cap and the new retry-aware schedule; no immediate forced continuation. Next action: inspect that normal continuation's actual result, retaining manual review if it stops again. BB667 audio checks and broader R2 evaluation remain outstanding.

FF485 inspected correction committed as 05b387f; final [deployment40993140777](https://github.com/courtjester15/ManaIntel/actions/runs/40993140777) passed checks and Pages. Served summary verified four recommendations: original IDs pick-f7deb535c00519a7 / pick-b3d97cf2266997a9 preserved; Academy Manufactor and Earth Crystal remain needs_review with no per-pick host asserted. Checkout synchronized; scratch preview/apply reclaimed0 MiB, session test logs removed and incident evidence protected. No additional recovery calls or cooldown bypass. Next: inspect FF484 normal saved-progress continuation after04:39 EDT October30; keep remaining review work explicit.

October 31 authorized three-item pass (0.5.21, deployment verified): synchronized
production archive/state through b1a70ab. FF484 normal continuation
[41146214025](https://github.com/courtjester15/ManaIntel/actions/runs/41146214025)
ran October 30 at 19:45 EDT, spent eight successful model calls and stopped on
chunk7's final repair clip after repeated empty segment responses and bounded
subdivision. Retained transcript preserves validated repairs of chunks2/5;
attempt3/3 is quarantined, no automatic retry date, zero published picks.
Persistence, archive validation and Pages succeeded despite episode/workflow
failure. Inspected retained transcript and journal; no unchanged forced retry
or gate override is justified. Private diagnostics are pinned locally under
.tmp/ff484-closeout. Next recovery prerequisite: a source check of the empty
final clip or a demonstrated repair-input/algorithm correction, preserving
checkpoints and the three-attempt global limit.

R2: BB667 retained snapshot hash matches the existing evaluation inventory.
Prepared [field-level review packet](BB667_REVIEW.md) and an unapplied local
candidate clearing the two findings in twelve scoped assertions. Independent
audio listening is unavailable in this session; no durable correction, review
approval or source-accuracy claim was made. Next: independently check the
1:01:23-1:02:25 source window before applying the proposed two-field correction.

R3: status timeline and episode details now distinguish cooldown, due eligibility,
exhausted retries and manual intervention, with reason, next action, full failed
attempt timestamp and details access. Static eligibility never implies queued or
running work. Existing token-free copy-GUID/workflow controls remain. No provider,
prompt, retry budget or processing-default changes. Local suite239 passing,
including five Node behavioral/rendering checks; archive validation passed.
Codex in-app browser timed out; no external-browser/desktop fallback.
Deployment evidence follows after production verification.

0.5.21 closeout: implementation6743b98;
[production41270224978](https://github.com/courtjester15/ManaIntel/actions/runs/41270224978)
passed production tests, archive validation, persistence/publication and Pages.
Served catalog reports0.5.21 and served app includes exhausted-retry guidance
and recovery-detail controls. Served FF484 remains failed with zero picks,
attempt3/3, quarantined and no next retry; BB667 remains complete with its
original three picks. The two suspected BB667 fields are unchanged. No new
inference calls or episode retries were made in this pass. Scratch preview/apply
reclaimed0 MiB; new test logs removed, incident/proposal evidence pinned.
Next: independent BB667 source listening; FF484 final-clip diagnosis before
any further recovery. In-app browser visual verification remains unavailable.

November 1 combined reliability pass (0.5.22, deployment and pilots inspected):
FF484 final original chunk7 (5400-6254.58 seconds) has no speech spans from local
Silero VAD v6 at thresholds0.25/0.5; local Whisper small.en without VAD repeats
spurious isolated filler with high no-speech probability. This supports an
inspected non-speech-noise disposition alongside the prior empty Gemini
responses; it is not human listening. Added a durable exact-source-SHA, exact
final-chunk/time-bound disposition, reverified against downloaded source bytes
and measured prepared duration on each attempt. Retained/model claims cannot
authorize themselves, conflicting speech fails closed, and the coverage warning
forces needs_review. Missing chunks still fail by default. One exact retained
FF484 pilot is justified by these changed, inspected inputs; no global retry,
model, prompt or repair-limit change.

BB667: independent local ASR corroborates the two field findings. Added bounded
correct_without_approval reviews (printing updates/unsupported entry-target
clearing only): preserve original extraction, pick IDs and other picks; keep
needs_review and machine provenance without human approval. Applied the BB667
override; twelve effective-summary assertions now pass. R2 remains in progress
without human/source-certified gold labels.

FF482 retained evidence preserves repaired chunks2/3 and needs chunk4; its
ordinary retry is eligible November2 at00:41 EST. No early retry is needed.
FF492 repaired chunks1/2 and still needs3-6: a bounded continuation may make
progress but cannot promise completion within the two-chunk/run cap. Manual
review-mode recovery now honors the same16-request primary reserve as optional
nightly review. Do not bypass provider cooldown or the shared48-request ceiling.

Seven-day baseline (as of November1 at20:25 EST): initial6/10 usable, retry3/4,
forced0/9 new usable publications (eight preserved prior results),220 model calls
with211 successful responses and19 timing rejections. Nine usable publications
have verified persistence/Pages. Current archive519 picks,55 episodes needing
review, two failed. These are recorded processing outcomes, not source accuracy;
the0.6 reliability gate is not satisfied. No no-op Pages churn observed.

Initial release41373671729 stopped in tests before deployment or model calls:
the existing inventory test required all cases to be transcript-only. The
BB667 evidence-basis update was written while the local full suite was already
running, so that run did not cover the final inventory. Updated the assertion
to validate separate ASR source/evidence hashes and method while retaining
not-human-verified limits; twelve focused inventory/workflow tests pass.
Runtime/correction safeguards were not changed by this test fix.

0.5.22 closeout: implementation3c0ad3d plus inventory assertion74271f8;
[release41373878662](https://github.com/courtjester15/ManaIntel/actions/runs/41373878662)
passed all246 production tests, archive validation and Pages. Served catalog
reports0.5.22. BB667 effective Fire Crystal printing is Final Fantasy full art,
entry_target is null, original pick900c62db8f07363f retained, needs_review and
human_reviewed=false. Both representative cases pass31 scoped assertions.

[FF484 pilot41374027074](https://github.com/courtjester15/ManaIntel/actions/runs/41374027074)
reused retained evidence, verified the exact-source tail disposition and spent
exactly one extraction call, zero new transcription calls. Four recommendations
published as needs_review; checks/persistence/Pages passed and served outcome
verified. Two raw names remain unresolved in catalog resolution: Asha, God of
the Wild is not_found; Lathrol, Blade of the Elves has only a fuzzy Lathril
suggestion. No fuzzy suggestion was promoted to source certainty. Source/card
printing/voice accuracy is not established by this recovery.

[FF492 continuation41374375058](https://github.com/courtjester15/ManaIntel/actions/runs/41374375058)
made nine successful model calls, completed chunk3 and saved the first clip of
chunk4 before the optional capacity gate stopped at32/48, preserving all16
primary requests. Episode attempt/workflow failed; retained evidence, archive
validation, persistence and Pages succeeded. Inspected retained transcript has
validated repairs1/2/3; chunks4/5/6 remain. Four original published picks are
unchanged. Recorded this exact manual continuation in the existing cohort ledger
(attempt2/3) and daily optional episode cap (2/2), avoiding hidden extra attempts.
No further optional calls tonight; FF482 normal retry remains eligible
November2 at00:41 EST, subject to scheduling/capacity/priority. No cooldown bypass.

After report at November1 20:52 EST: initial6/10 usable, retry3/4, forced1/11
(with nine prior publications preserved),230 calls,221 successful responses and
21 timing rejections. Ten new usable publications have verified persistence and
Pages. Current132 episodes,523 picks,57 needs_review, one failed; two human
reviews unchanged. This pass spent ten provider calls total. No0.6 milestone or
source-accuracy claim. See [dated review](RECOVERY_REVIEW_2026-11-01.md).
Next: normal FF482 retry; FF492 only after capacity/cooldown and remaining cohort
limit checks; source-check FF484 unresolved names/variants before correction.
Private diagnostic/evaluation evidence retained locally, downloaded model/libs
and temporary source audio removed after inspection.

November 6 recovery/status batch (0.5.24): scheduled retry
[42316093314](https://github.com/courtjester15/ManaIntel/actions/runs/42316093314)
selected BB725 while this session was inspecting production. It reused the
retained transcript, completed validated repair of chunk3, and saved the first
clip of chunk4 before another 503. Eight successful calls, one failed; attempt2/3,
zero published picks. Validation, persistence and Pages succeeded despite the
processing failure. Downloaded retained evidence confirms validated repairs1/3;
the timing detector identifies only chunk4 (zero-based index3) as still suspect.
no duplicate dispatch, forced override or cooldown bypass. Next eligibility is
November7 at01:08 EST, subject to scheduling/capacity/priority. BB653 remains at
attempt2/3 with provider-capacity refusal; preserve primary-release priority.

Status now distinguishes provider refusal from the configured application budget,
labels temporary provider outages, and shows remaining automatic attempts plus
eligible-after/since timestamps without claiming a queued job. Existing processing
attempts, including capacity interruptions, still count toward the bounded cap;
no quota or scheduling changes. R2 adds a retained-evidence FF538 price/hold case:
14 new scoped assertions,45 total; hold evidence remains transcript-only and
existing partial ASR is explicitly limited. No extraction/model defaults or
published picks changed. Local checks:249 Python tests,7 Node UI tests, archive
validation and all45 evaluation assertions pass. Implementation0bc6738;
[release42316814325 attempt2](https://github.com/courtjester15/ManaIntel/actions/runs/42316814325/attempts/2)
passed production checks and Pages; served catalog reports0.5.24 and the new
provider message is served. Attempt1 was cancelled after ten minutes of very
slow Ubuntu media-package downloads, before tests or model calls. The fresh
runner succeeded. Follow-up skips media installation for push/deploy-only jobs;
live processing keeps it. UI tests already run through the Python suite.
Follow-up6e15697 deployed in
[42318196522](https://github.com/courtjester15/ManaIntel/actions/runs/42318196522):
all249 production tests and archive validation pass, media installation is
confirmed skipped, publish/Pages both succeed. Served catalog remains0.5.24 with
BB725 transient_provider attempt2/3 and BB653 capacity_deferred attempt2/3,
both zero picks. Served JavaScript includes provider refusal, remaining-attempt
logic and eligible-after/since wording. In-app browser timed out; rendering
behavior is covered by seven Node checks through the Python suite, but visual
browser verification was unavailable. No further model calls or forced recovery
were dispatched. Scratch preview/apply found nothing reclaimable; downloaded
incident evidence is pinned locally.
Next: normal eligible BB725 retry; independently check FF538's uncovered
1527-1538 price/hold sentence before extending R2 or changing prompts. Remain0.5.x.


November 10 authorized reliability/history/UI batch (0.5.25): synchronized through
production 3d500ae and reviewed current workflow outcomes. BB725 now has two
published picks; BB653 is exhausted at3/3; BB652 remains a provider-503 failure
at2/3 with saved progress and normal eligibility November11 at01:42 EST.
No episode dispatch, inference call, prompt change or review approval tonight.
Seven-day initial0/5 usable, retry3/9, forced0/7 new usable results (seven old
publications preserved); all three usable publications have observed persistence
and Pages. The0.6 reliability gate remains unmet.

Implemented verified-identity card history plus the [UI interaction/readability
review](BATCH_REVIEW_2026-11-10.md): source entities/apostrophes, dashboard links,
local card/episode actions, search counts/reset/shareable filters, machine versus
human review labels, honest source/printing uncertainty, keyboard/back navigation,
clipboard fallback, stale review-payload invalidation, optional-resolution/audio
fallbacks, responsive spacing, table targets and status/heading alignment.
Original extraction, IDs and durable corrections are unchanged.
Local250 Python tests and16 Node behavioral checks pass; separate jsdom journeys
pass against539 picks, including four cross-show Sol Ring records. Archive
validation and45 evaluation assertions pass. In-app browser timed out for both
production and local preview; exact desktop/mobile appearance and native playback
remain visually unverified. No external browser/desktop fallback was used.
R2's FF538 source/context clip was obtained, but required local ASR model text
files returned403 on bounded attempts. No independent reading was produced;
price/hold expectations and source-certification limits remain unchanged.
Implementation a0b17bc; [production42957724939](https://github.com/courtjester15/ManaIntel/actions/runs/42957724939)
passed tests, production archive validation and Pages. Verified all ten served
assets against the release (excluding the exact network-viewer style prefix in
HTML only), catalog0.5.25 and unchanged139 episodes/539 picks and BB outcomes.
Next: source-check FF538's1527–1538 sentence and perform visual QA when the
in-app browser responds. Stay0.5.x.

November 13 source-label fix (0.5.26): restored explicit Fast Finance feed metadata on eight pre-multisource episodes (521–529). Catalog episode projection now applies the existing legacy Fast Finance default consistently with picks. No picks or review decisions changed. Next: continue R2 source verification.
Deployment bfac375: production run43546637581 passed tests, archive validation and Pages. Served catalog verified0.5.26 with zero missing episode sources. Local full suite was limited by missing tzdata and sandbox Git subprocess permissions; focused regression passed.


November 13 evaluation comparison: added read-only baseline/candidate comparison
to the R2 evaluator, preparing R4 without changing models, prompts or published
picks. Missing/ambiguous picks block field checks rather than appearing to fix
bad fields; the full expected denominator remains visible. Reports separate
regressions, resolved checks and continuing uncertainty. All three current cases
pass 45 assertions in a same-archive comparison. No inference calls, episode
retries or runtime version bump. Next: independent FF538 source check remains
the R2 prerequisite; use this comparator before a bounded R4 experiment.

Evaluation comparison closeout: implementation `c156118`; [production run
43553416076](https://github.com/courtjester15/ManaIntel/actions/runs/43553416076)
passed all 254 tests, archive validation, publish and Pages deployment. Served
archive remains 0.5.26 with 142 episodes and 542 picks. Local full suite passed
252 tests; two sandbox-blocked Git persistence tests then passed with the required
subprocess access, alongside all 12 evaluation tests. Archive validation and
45 scoped comparison assertions pass. No source-accuracy or 0.6 milestone claim.
Scratch preview/apply reclaimed 0 MiB; the disposable test log was removed.
Pre-existing archive/cards.json and archive/resolutions.json working-tree markers
were preserved (no content diff).


November 14 review workspace (0.5.27): [batch findings and verification](REVIEW_WORKSPACE_2026-11-14.md).
Expanded field corrections, unknown-speaker preservation, explicit whole-episode
approval versus narrow limited corrections, and published-value/result previews.
Effective corrections survive Keep; revision tokens reject stale review submissions.
A limited correction cannot replace a durable human approval. Published machine
output can open review even when its automated status is complete. No live review
was applied, no inference/recovery calls were made, and all 546 existing pick
records plus original extraction/metadata/review files are preserved. R2's
independent source check and the 0.6 gate remain open. In-app browser timed out;
DOM/behavioral journeys pass but visual/native-playback QA remains unverified.
Next: source-check FF538 when an independent source-reading method is available;
verify the review workspace visually when the in-app browser responds.

Review workspace closeout: implementation `9e07ca6`; [production 43673378244](https://github.com/courtjester15/ManaIntel/actions/runs/43673378244)
passed all 262 tests, archive validation and Pages. Served 0.5.27 assets and all
three effective-review tokens verified. Published before/after card payloads are
byte-identical (546 picks); 142 episodes, 62 needs_review and two failed. Source
originals and durable reviews are unchanged. The initial punctuation alarm was later corrected: a locale-dependent
scratch read produced 29 false mismatches. Explicit UTF-8 reads confirm published
text matches source; see [November 15 diagnosis](PUBLICATION_FIDELITY_2026-11-15.md).
Original evidence remains pinned under `.tmp/review-workbench/`.
No inference calls or review approvals were made. Visual/native-playback QA and
R2 independent source verification remain open.


November 15 publication fidelity (0.5.28): diagnosed the prior punctuation alarm
as a Windows CP1252 scratch-read/console error; published Unicode text is intact.
No text repair or source claim change was justified. Added read-only full-field
catalog validation from retained source, reviews and cached resolutions; catches
changed fields despite stable IDs/counts, duplicate rows, coordinated omissions
and stale dashboard records. Both Pages upload paths verify staged catalogs.
The new verify-publication command checks staged or served catalogs with explicit
UTF-8 and bounded public reads. See [batch evidence](PUBLICATION_FIDELITY_2026-11-15.md).
No inference calls, episode retries, source changes or review approvals. Next:
R2 independent FF538 source check when a working method is available; choose
review-queue prioritization as independent product work while that prerequisite
and visual-browser verification remain blocked. Stay 0.5.x.

Publication fidelity closeout: implementation `6139d43`; [production 43684808924](https://github.com/courtjester15/ManaIntel/actions/runs/43684808924)
passed all 274 tests, archive validation, staged fidelity verification and Pages.
Served 0.5.28 passes the new read-only verifier for all three catalogs, 142
episodes and 546 picks, zero findings. Original episode/review files and durable
state are unchanged; actual publication text matches source with explicit UTF-8.
No extraction/review decisions changed. Corrected the prior false punctuation
alarm and pinned the diagnosis/reports. Scratch preview/apply reclaimed 0 MiB;
new staged copies removed. Next: review-queue prioritization as independent work;
R2 source verification and visual/playback QA remain outstanding.

December 25 early engineering: independent-reader dependencies now import and
packaged ffmpeg executes locally. The bounded BB678 45:00–50:40 source check
stopped before audio processing on Hugging Face model vocabulary HTTP 403;
no inference calls, source corrections or approvals. See NIGHTLY_ENGINEERING.md
for reusable isolated setup and exact snapshot. Next: resolve authorized model
access on an analysis host, then finish the source check; do not repeat installs.

December 25 nightly follow-up: production `eaad6d8` published BB732 (six
picks, needs review); live catalog fidelity, archive validation and 75
scoped assertions passed. R2 remains open: both missing pinned model files
returned HTTP 403 via alternate upstream routes. Use an authorized host with
the complete snapshot for BB678 45:00–50:40. See NIGHTLY_ENGINEERING.md.

December 25 nightly reader handoff: the R2 tool can use a complete local
small.en snapshot and fails early on missing model files. The partial snapshot
still lacks tokenizer.json and vocabulary.txt. See NIGHTLY_ENGINEERING.md for
the command and validation. Next: run the BB678 window on an authorized host
with the complete snapshot.

December 25 BB678 source-clock follow-up: recovered the exact pinned local
model and decoded the 45:00-50:40 source window. Independent ASR locates both
named picks earlier than their published starts. See NIGHTLY_ENGINEERING.md
for anchors, method and verification. Next: bracket the handoffs for a
time-only correction while preserving existing saved reviews, then check
FF542 near 30:20.

December 25 BB678 limited correction: overlapping independent local ASR
supported new listening starts of 48:57 and 50:03 and clearing the two old
end clocks. The prior review corrections and all five pick IDs were retained.
R2 remains open. Next: independently check FF542 around 30:20.

December 26 FF542 source check: two overlapping local readings place Cool
but Rude after Mind Stone and establish mixed purchase context. The cited
foil price is about $7, with a projected $15+ over a couple of years and an
explicit counterpoint against buying immediately. Keep the episode pending
with its two published picks. See NIGHTLY_ENGINEERING.md. Next: check from
34:40 through the topic handoff for a final disposition.

December 26 FF542 handoff follow-up: the independent 34:40–37:20 reading
supports a viable-entry argument from one speaker, continued disagreement
from another, and a transition to a separate Final Fantasy card around 36:14.
Two published picks remain pending review. See NIGHTLY_ENGINEERING.md.
Next: verify that later card's identity and read from 37:15 through the next
handoff for its purchase context before considering a limited addition.

December 26 FF542 later recommendation: overlapping pinned local ASR supports
Summon: Leviathan (Final Fantasy borderless foil) as a missing recommendation,
with an entry around $13, a $25 projection in roughly six months, and a topic
handoff around 39:27. Speaker identity remains unknown. See NIGHTLY_ENGINEERING.md
for evidence and verification. Next: prepare a limited addition bound to the
existing FF542 extraction and keep the episode pending review.

December 26 FF542 limited correction: added Summon: Leviathan with an
approximate 36:14 listening link and source price thesis. Both original
picks remain intact and the episode stays pending review. Cool but Rude,
the speaker's identity and section completeness remain unresolved. See
NIGHTLY_ENGINEERING.md for checks and deployment. Next: reassess fresh R2
evidence before selecting another correction.

December 27 R2 reliability follow-up: BB644 saved three of four checkpoints
but exhausted its final chunk on two Lite clock-format rejections. Existing
artifacts contain the successful checkpoints and no rejected BB644 payload.
Next: evaluate evidence capture for this specific rejection within current
private artifact retention. Keep the clock gate and avoid an unchanged retry.
See NIGHTLY_ENGINEERING.md for the production and regression checks.

December 29 R2 triage: all five newest feed releases have published picks.
Six older backfills account for 20 attempts ending before extraction.
FF471 retains four original chunks, split progress and a rejected repair
payload. Offline replay reached uncached quarter 2 of repair chunk 1.
Local preparation produced four chunks with a different fingerprint.
Reproduce the original runner preparation offline before any continuation.
The FF473 chunk-5 guard remains open. [Audit and run evidence](NIGHTLY_ENGINEERING.md#december-29-zero-pick-audit).

January 1 R2 triage found three older backfills at zero picks, all stopped
before extraction. FF474 has five original checkpoints and two completed
repairs. Replay its exact transcript offline for the remaining chunk 4
before the January 3 artifact expiry. The newest five releases all have
published picks. [Nightly evidence](NIGHTLY_ENGINEERING.md#january-1-zero-pick-audit-and-ff474-checkpoint).

January 1 nightly follow-up: FF474's retained five-chunk transcript plans
only chunk 4 under the current timing checks. Verify current prepared-audio
binding before considering recovery. See the [nightly checkpoint](NIGHTLY_ENGINEERING.md#january-1-ff474-offline-repair-replay).
