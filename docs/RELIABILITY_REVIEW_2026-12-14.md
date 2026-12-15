# December 14 weekly reliability review

Analysis cutoff December 15 04:04:38 UTC (December 14, 23:04 EST). Applied publication/source-review workflows. Attempt/request counts refer to episode journals; separate quality-pilot accounting is excluded. No inference calls or source approvals in this pass.

## Pre-change comparison

| Recorded outcome | Last 7 days | Previous 7 days | Last 30 days |
| --- | ---: | ---: | ---: |
| Finished episode attempts | 17 | 18 | 75 |
| New validated usable results | 3 | 3 | 18 |
| Failed episode attempts | 12 | 11 | 43 |
| Preserved old publications | 3 | 4 | 17 |
| Flash Lite calls | 39 | 69 | 326 |
| Flash Lite 503 responses | 12 (30.8%) | 9 (13.0%) | 38 (11.7%) |
| Flash Lite failed responses, all causes | 12 | 12 | 43 |
| 3.6 episode calls / failed responses | 5 / 0 | 0 / 0 | 5 / 0 |

Current initial/retry/forced usable results are 1/5, 1/8 and 1/4; prior week 0/4, 2/8 and 1/6. Three current forced results preserve old publications and are not new extractions. The successful publications were FF542 two picks, FF476 two picks (both needs_review), and BB730 six picks (complete), each independently observed through persistence and Pages. No unexplained empty extraction or new explicit no-recommendations disposition. All twelve current failed attempts stopped during transcription with an underlying 503; these are not review-label decisions. The source mix changed from thirteen FF/five BB attempts to seven FF/ten BB, samples are small, and repeated work clusters requests by episode. Rates describe our production path, not Google-wide availability.

BB730 is classified initial twice in the journal: its first extracted six-pick candidate failed downstream validation and therefore was not committed; the subsequent attempt again saw no prior persisted episode. Do not interpret five initial attempts as five independent episodes or treat the first complete journal as a usable publication. The 30-day model counts exclude the separate December 13 four-call repair pilot, whose accounting and scores are recorded in its own journal.

## Diagnosis and chosen bounded action

The provider problem remains real. However, a distinct internal validation gap wasted BB730's first extraction in run 49087709255. Six price-target objects lacked raw source wording; the archive validator rejected them only after the pipeline had marked extraction complete. This differs from both a 503 and a source-certified empty result. Current BB730 was successfully published by the next run; no historical source repair is needed.

Selected one bounded fix: use the same target contract at prepublication and archive validation. A non-null target requires an object with raw/currency/minimum/maximum fields and nonblank textual source wording. Reject malformed targets before summary publication or successful state. The existing private rejection path retains the entire candidate. Manual-review classification prevents a blind semantic retry; forced replacements preserve the earlier summary bytes. Null targets and genuine source wording with unknown numeric bounds remain allowed. No price, raw quote, pick, or source approval is invented or normalized from guesses. Validation covers this demonstrated failure, not every possible source error.

The regression exercises initial publication and forced replacement with missing source wording and a malformed target type, checks retained rejection evidence, verifies the manual gate and baseline preservation, and validates the resulting archive. A second test checks valid unknown bounds, whitespace/nontext raw values and unexpected fields. The new contract is shared with archive validation so its error codes stay consistent.

## Other findings deliberately left separate

Run 49303228964 failed before episode processing because apt update encountered a Microsoft Ubuntu 26.04 repository 403. No provider call or extraction occurred. This infrastructure issue is separate from the twelve episode failures and remains a follow-up if repeated.

Version 0.5.40's short-repair 3.6 fallback was deployed December 13 after a four-request matched-clip pilot. The first ordinary episode after rollout, FF474, failed on normal transcription chunk 5/5 before reaching adaptive repair; no new ordinary 3.6 repair use is observed. Five current 3.6 episode calls belong to the earlier manual FF542 recovery. Neither a successful pilot nor deploy-only release proves general outage recovery. Keep routing, budgets and cooldowns unchanged.

All 75 scoped assertions pass. FF539's six-pick saved correction and unknown speakers remain protected. BB653's Peach Garden Oath correction remains reviewable. FF542's retained model transcript suggests later Cool but Rude discussion beyond the published boundary, but no independent audio/intent check establishes an omitted pick yet. BB678 still needs the source window before 50:40 for Academy Manufactor/Argothian Enchantress starts. Do not fabricate starts or approve these from matching model text.

## Verification and next action

Current production baseline is 160 episodes, 613 picks, 81 complete, 76 needs_review and three failed. The fix changes no published recommendations or reviews, and performs no recovery attempt. Local targeted pipeline/archive tests and live archive validation pass; 75 scoped assertions pass. The full local suite's three child-Git checks hit the known GIT_CONFIG_VALUE_0 desktop issue and pass separately. Production verification is recorded in the roadmap closeout.

Next: observe the first actual adaptive-fallback use, independently check the FF542/BB678 windows, and investigate repeated media-install repository failures if they continue. Preserve ordinary recovery cooldowns and lifetime counters. No model expansion, quota increase, new account or owner decision is warranted. R2 and sustained 0.6 reliability remain open.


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
