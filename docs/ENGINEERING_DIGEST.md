# Weekly engineering digest

## December 28 comparative review

Production baseline `b114f7f`. Seven-day windows end December 29 04:05 UTC
and December 22 04:05 UTC. The trailing 30 days use the same current cutoff.
Counts are durable attempt journals, excluding synthetic records. Review and
preservation overlap other outcomes.

| Outcome | Last 7 days | Prior 7 days | 30 days |
| --- | ---: | ---: | ---: |
| Initial usable / failed / total | 1 / 2 / 3 | 0 / 4 / 4 | 4 / 13 / 18 |
| Retry usable / failed / total | 1 / 10 / 11 | 3 / 8 / 11 | 8 / 31 / 39 |
| Forced usable / failed / total | 0 / 1 / 2 | 0 / 0 / 1 | 2 / 4 / 13 |
| New validated usable | 2/16 | 3/16 | 14/70 |
| Failed | 13/16 | 12/16 | 48/70 |
| Retained prior output | 2/16 | 1/16 | 10/70 |
| Terminal needs_review | 3/16 | 2/16 | 15/70 |
| Unexplained successful empties | 0/16 | 0/16 | 0/70 |
| Explicit no-recommendation dispositions | 0/16 | 0/16 | 0/70 |
| Workflow validation successful | 16/16 | 16/16 | 69/70 |

| Model and period | Failed / calls | Explicit 503 | Quota | Timeout or 504 |
| --- | ---: | ---: | ---: | ---: |
| 3.5 Lite, current | 14/53 | 13 | 0 | 0 |
| 3.5 Lite, prior | 10/81 | 10 | 0 | 0 |
| 3.5 Lite, 30 days | 48/272 | 44 | 0 | 0 |
| 3.5 Lite, December to cutoff | 48/240 | 44 | 0 | 0 |
| 3.5 Lite, November | 39/491 | 33 | 0 observed in call journals | 0 |
| 3.6 Flash, current | 4/6 | 3 | 0 | 1 |
| 3.6 Flash, prior | 1/1 | 1 | 0 | 0 |
| 3.6 Flash, 30 days and December | 5/12 | 4 | 0 | 1 |

No 3.6 calls appear in the November episode journals. October Lite was
28/540 failed with 8/540 explicit 503s. September predates the request ledger.
There were eight distinct episodes in each week and 25 in 30 days. Current
FF/BB mix was 9/7 vs 8/8, with initials 1/2 vs 2/2. Feed duration medians
were 57:33 for both weeks (16/16 each) and 58:47 for 30 days (69/70).
The extraction prompt identity was constant across these three windows.
Current attempts ran 0.5.42 (14) and 0.5.43 (2), prior 0.5.41 (7) and
0.5.42 (9). November was mostly prompt v4. Different repair, reuse, routing
and retry workloads limit comparison even at comparable median duration.

Raw terminal messages: 12 failures were audio-stage and one was FF542
forced extraction (503, two prior picks retained). Ten overall ended on
explicit 503, including composite timing and split-repair messages.
BB646 ended on a 3.6 repair 504 after a Lite 503. BB644 had two STOP
responses rejected for invalid explicit clocks in one attempt. FF473
stopped on a configured repair limit after saving progress. The Lite
failure count includes two extraction failures. Logged calls do not count
blocked selections as provider failures. Provider unavailability is real
on this path. Small clustered samples, selective routing and checkpoint
reuse leave provider-wide degradation and the magnitude of a week-over-week
change unresolved. Clock rejection and planned continuation have separate
causes. Changed review rules and historical permissive complete labels
affect catalog status comparisons.

All 16 current attempts have successful durable persistence steps. All
14 regular archive attempts deployed Pages, including 12 failed processing
jobs. The two forced cleanup jobs have no Pages job of their own. Their
prior publications were preserved (FF542 and FF476). BB645 published ten
picks and BB732 six, both pending review with identity warnings.
[BB645](https://github.com/courtjester15/ManaIntel/actions/runs/51471758410)
[BB732](https://github.com/courtjester15/ManaIntel/actions/runs/51867529519)
[Latest BB644 failure with Pages success](https://github.com/courtjester15/ManaIntel/actions/runs/52437004059).
At 04:06 UTC all three served catalogs matched 167 episodes and 641 picks
with zero fidelity findings. Archive validation and all 75 scoped
assertions passed. No open issues or PRs in the GitHub inventory.

BB645 and BB732 published clocks are within feed duration and the stored
recommendation blocks. BB645 has overlapping adjacent spans at 3021/3060;
BB732 has adjacent picks sharing one boundary at 2781. These merit
source-context checks if choosing a correction. Printing and entry-price
fields, recommendation intent, named speakers and handoff coverage remain
source questions. The scoped inventory checks selected identities, clocks,
prices and other evidence fields. It cannot settle those questions for
these episodes.

The independent local ASR windows already support the two BB678 handoff
corrections and FF542's final Summon: Leviathan addition (FIN 361 borderless
foil, approximately $13 entry and $25 projection in six months). Both
remain pending. FF542's original section boundary precedes the addition.
Cool but Rude has a qualified entry argument and an explicit counterpoint.
Leave attribution, printing and disposition unresolved there. FF539's
saved final-pick and attribution correction stands. This review used
retained machine evidence and previous source checks. No direct listening
or fresh ASR was performed.

All five still-empty releases attempted in the recent 14-day audit are
older backfills (19 attempts before extraction). FF473 retains repairs for
chunks 1 and 3, with only chunk 5 planned on the exact retained transcript.
BB644 now has all original chunks plus three validated quarters for repair
chunk 3. Its final quarter encountered provider errors on both models.
The earlier malformed shape remains unavailable. FF472, FF474 and BB646
also remain at zero before extraction. There is no confirmed-empty
disposition for any of these cases.

Decision: no runtime change. Distinct 3.6 repair fallback was observed,
including a 504 and 503s, so a wider default change has insufficient
support. Keep cooldown, daily exhaustion, shared optional cap and primary
reserve. Before any FF473 dispatch, verify exact retained artifact and
current source URL/prepared layout, then replay the optional-budget plan
offline with a guard that rejects any plan beyond chunk 5. Inspect the first
naturally retained 0.5.43 clock rejection separately. No requests, retries,
review mutations or new deployment from this documentation pass.

## Current handoff

December 27 weekly handoff, using the December 21 comparative baseline in
ROADMAP.md. BB678's two late listening links were corrected, and FF542 gained
the independently supported Summon: Leviathan pick. Both remain pending review.
FF542's Cool but Rude disposition and speaker names remain unresolved.
There were no open issues or PRs at the nightly inventory. Provider 503s
continue, and BB644's recent ordinary clock rejection exposed a diagnostics
gap. Release 0.5.43 captures future rejected clock responses privately under
the existing transcript policy. Inspect naturally accumulated evidence before
changing interpretation or spending recovery calls.

Nightly fresh-session engineering is authorized; comparative reliability/source-quality review remains weekly. See NIGHTLY_ENGINEERING.md for the shared write lock and cadence, and ROADMAP.md for the latest verified technical results.

Completed baseline: 0.5.39 fallback control-flow repair, 0.5.40 bounded short-repair pilot/routing, 0.5.41 prepublication target validation and 0.5.42 static archive exports. Read the linked production evidence in ROADMAP.md; these releases do not certify every recommendation.

Outstanding work: inspect GitHub for current PRs/issues at the start of the next run; no PR inventory has been inferred from old chat context. Finish/reconcile applicable existing work before creating another PR.

Recurring blockers: provider 503s; local independent media/ASR availability; unresolved source windows. Investigate causes and suitable bounded alternatives rather than repeatedly writing the same blocker. Synthetic browser regression tests do not establish source-audio fidelity.

Decisions: retain two-show static scope and current safety/deployment gates. Nightly engineering and weekly analysis are separate responsibilities. No broad primary-model switch is implied by the scheduling change.

Next: refresh production and the issue/PR inventory, inspect retained FF542/BB678 source evidence, and choose one bounded task with a committed handoff. Update this digest weekly with verified delivery, actual outstanding PRs, blockers and next priorities.
