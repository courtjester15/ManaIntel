# Error trends: September through December 8, 2026

## Finding

Both explanations are true, but they describe different things. Older complete labels were too permissive; recent transcription/provider failures are also a real deterioration. More honest tagging cannot explain an upstream HTTP 503 or an attempt that never reached extraction. The current configuration and fallback control flow make those upstream failures harder to escape.

## Evidence and limits

Audit at production/documentation head `9565eeb`, through December 8 at 22:11 EST (December 9 03:11 UTC). Read 186 unique live episode attempt journals and 1,194 recorded model calls, plus 80 historical state revisions from September–early October, current surviving histories, historical catalog stocks, code blame and prior source audits. All period boundaries below use America/New_York. The detailed journal starts October 6 at 22:48 UTC; October is therefore October 6–31, and December is only December 1–8. No live inference, forced recovery, label change or source approval was made for this investigation.

Raw/private reproduction and aggregate outputs are protected in `.tmp/error-audit-2026-12-08/`. Attempts and requests are different denominators. Multiple requests belong to an episode; retries and forced cleanup are not independent new episodes. These are observed rates, not a randomized causal model experiment. Routing, retry and stop policies changed too; the rates describe this production path, not an unbiased measurement of Google-wide availability.

## Real processing failures increased

### Same model, same error type

| Period | Flash Lite recorded calls | HTTP 503 calls | All failed Lite responses |
| --- | ---: | ---: | ---: |
| Oct 6–31 | 540 | 8 (1.5%) | 28 (5.2%) |
| November | 491 | 33 (6.7%) | 39 (7.9%) |
| Dec 1–8 | 71 | 12 (16.9%) | 15 (21.1%) |

The recorded Lite 503 rate is about eleven times October and two-and-a-half times November. December has only 71 Lite calls and is clustered around a few episodes; do not turn that ratio into a forecast. Nevertheless, both the raw numerator and rate contradict “only stricter tags.” Restricting to transcription calls retains the increase: 8/502 (1.6%), 29/431 (6.7%) and 12/62 (19.4%). December Lite extraction calls had no observed failures in six calls; the main recent bottleneck is audio processing.

Availability was not a smooth month-by-month decline: Lite had only one 503 in 74 recorded calls during November 24–30, followed by twelve in 71 during December 1–8. That similarly sized recent request sample corroborates the current deterioration.

October also includes a separate failed 3.6 migration: 40/41 recorded 3.6 calls failed, 40 with 503. Combining all models would obscure the same-Lite deterioration because October had that exceptionally bad primary-model sample. The December 3.6 evidence is five successful calls in one manually selected FF542 recovery, not proof of general superiority.

### Episode attempts, keeping cohorts separate

| Period | Initial attempts failed | Ordinary retry attempts failed | Forced attempts failed | All failed attempts |
| --- | ---: | ---: | ---: | ---: |
| Oct 6–31 | 13/30 (43%) | 4/9 (44%) | 20/41 (49%) | 37/80 (46%) |
| November | 15/21 (71%) | 17/34 (50%) | 14/30 (47%) | 46/85 (54%) |
| Dec 1–8 | 6/6 (100%) | 6/8 (75%) | 2/7 (29%) | 14/21 (67%) |

Initial attempts fail even after removing repeated retries/forced cleanup from the denominator. December’s six initials cover six distinct episodes. Three have since recovered (FF475, FF542 and BB729); FF476, FF474 and BB647 remain failed at this snapshot. Later recovery does not erase the initial failures. December initial source mix is four FF and two BB versus November ten FF/eleven BB. Median stated feed duration is 64.6 minutes versus November 59.2 and October 58.4, so workload is not identical. Those differences limit causal attribution but do not make 503s into labels.

### What the December failures actually were

* All 14 failed attempts stopped at `transcribing`, before extraction.
* Twelve have an explicit terminal 503, including two wrapped inside a timing-repair message.
* One failed explicit clock-format validation.
* One stopped after saving repair progress with a bounded-continuation requirement. That is unfinished work, not a corrupt publication.
* No newly published unexplained empty extraction was recorded in December. A failed zero-pick attempt is not evidence that an episode contains no recommendations.

The health reporter’s broad category matcher gives timing/coverage precedence over an embedded 503. Looking only at category totals understates availability failures. Raw terminal messages were checked here. The provider says high demand; the evidence cannot distinguish general Google capacity from project/model routing or account-specific capacity. It does establish returned server errors rather than a review-label decision.

## September was greener, but not error-free or fully accurate

The detailed per-request ledger did not exist then. Reconstructing 80 state revisions adds no missing September history beyond the current retained events: 64 terminal transitions survive, including 21 failed, 34 complete and nine needs_review. They are not a complete comparable request/attempt census: earlier overwritten or uncommitted failures cannot be recovered; zero-call stops and standalone status updates are represented differently. A precise “September API error rate” would be invented.

The November 24 historical audit reconstructed 36 distinct episodes newly entering complete in September, including three explicit no-recommendation dispositions. It inspected all 35 available summaries; one disposition was metadata-only. Of those 35, 17 already had section warnings, 34 recorded timestamp adjustments, seven had pick ends past stated feed duration, and nine had shared starts. Seventeen pick records had zero-duration clocks. These signals overlap and are not an accuracy score; some shared starts and small adjustments are legitimate, and feed durations can be wrong.

But specific old green records were demonstrably wrong. FF504 had both starts at 1800, including a zero-duration Narset’s Reversal record; later independent machine ASR and separate short-clip transcription put the listening starts at 1682 and 1768. BB678 had Witty Roastmaster and Bringer of the Last Gift at the same 1800-second boundary and an unplayable later link; source checks supported actual corrections. Those defects existed before stricter labels. They were not created by the review gate. Most original September audio-transcript artifacts have expired; no honest percentage of fully accurate September episodes is available.

See [September source audit and original commit links](COMPLETE_HISTORY_2026-11-24.md) and the contemporaneous [October 4 failure audit](FAILURE_RECOVERY_AUDIT_2026-10-04.md). The latter already found 56 surviving failed history transitions across the whole earlier history, including provider errors, truncation, recovery problems and downstream publication losses. Errors did not begin in November.

More needs_review is not proof of more source errors, nor proof that every current review flag is necessary. It means uncertainty remains. Some warnings are overly conservative; 0.5.34 already made an exact missing-ending-only warning advisory when the start is independently trusted. Broader review calibration still needs source evidence. Neither old green nor current review is a truth certificate.

## What changed in our code and configuration

1. **October 6:** `5f90e23` promoted section warnings and low FF counts into blocking review reasons, and added timing gates/preservation. Before that, bad clocks could be clamped into bounds and still receive complete. Some increased review counts therefore are correct exposure of old uncertainty.
2. **October 12–15:** migration to 3.6 hit a demonstrated outage; Lite became default October 15. Current normal primary and fallback are both Lite. The adapter deduplicates identical models, so this is effectively one model, not two independent fallback opportunities. This contributes to fragility; it does not cause the returned 503s.
3. **November 15:** `6c172311` added a capacity recheck intended to keep the original provider error and avoid retrying a blocked model. In `_transcribe_chunk` and `_generate`, a blocked primary raises out of the entire model loop before trying a distinct configured fallback. Offline reproduction with a primary 503 and a capacity-allowed fallback calls only the primary and raises the 503 in both paths. Zero live requests were used. Simply changing a fallback environment variable is therefore not a sufficient fix.
4. **Current adaptive repair:** `_repair_clip` chooses one model for a clip and propagates non-malformed errors; it does not transparently try another model on that same clip after a first 503. The manual changed-primary recovery worked around this, within the existing budget.
5. **Recent budget/quality safeguards:** saved-progress persistence, periodic provider renewals, review protection and the shared optional-run cap preserve work and limit waste. They do not supply an available provider or certify completeness.

The fallback control-flow finding is independently reproduced but was not changed by this audit. It is a scoped code/design defect to address, not a claim that it explains every historical failure. Current identical defaults mean no alternate model would be selected anyway; both the policy/configuration and the control flow need attention.

## Why dashboard counts and green Actions runs mislead

| Catalog snapshot | Complete | Needs review | Failed | Episodes |
| --- | ---: | ---: | ---: | ---: |
| September 30 | 64 | 33 | 2 | 99 |
| October 31 | 75 | 54 | 2 | 131 |
| November 30 | 79 | 73 | 0 | 152 |
| December 8, audit snapshot | 80 | 75 | 3 | 158 |

These are accumulated inventories, not monthly failure rates. Zero failed at November end hid unsuccessful attempts that later recovered. Complete inventory still grew; there was no mass downgrade of all older green episodes. Review inventory also grew as new episodes and protected old publications accumulated.

New validated usable publications (including needs_review) were 35 in the October journal, 23 in November and three in December so far. Separately, 17/25/5 attempts respectively retained old publications; some overlap failed-attempt outcomes. Preserving an existing publication is valuable but not new extraction progress. Newly published unexplained empty results were 1/2/0. A green deploy-only or no-op workflow is not an episode success; a failed episode workflow can successfully publish its valid failure record.

## Assessment and priority

The right conclusion is **real recent availability degradation plus more honest quality reporting, with internal recovery weaknesses contributing**. It is not credible to attribute the present failure rate entirely to tagging, nor to treat the old green count as a source-accuracy benchmark. No defensible causal percentage can divide the total into tagging versus availability across September–December.

Prioritize repairing model-local fallback control flow, with regressions proving a healthy fallback is attempted while shared optional caps/daily limits and all-model exhaustion still stop work. Then validate a controlled responding alternative on representative short clips and text using the same source evidence before changing broader automatic routing. The five successful December 3.6 calls support that experiment; the failed October migration and November audio timeout argue against a blanket model swap. Keep timing/completeness guards and durable review uncertainty. Preserve terminal attempt history and report “no extraction due to provider failure” distinctly from “source reviewed, no recommendations.”

No runtime change, inference, backfill, source approval, spending or new automation was performed for this audit. The actionable fallback finding is queued separately from the measured historical trend.


## Post-audit implementation

The owner authorized the fallback fix and made comparative quality/reliability analysis a prerequisite for each weekly improvement pass. Version 0.5.39 repairs model-local cooldown handling in transcription, extraction and adaptive repair, retaining shared budgets, explicit daily-quota stops and cached source repairs. Global model defaults remain unchanged pending broader matched-source evaluation. The active Monday 23:00 weekly automation and working agreement now require that analysis before choosing work. See the roadmap closeout for production verification; the historical counts and limitations above remain unchanged.
