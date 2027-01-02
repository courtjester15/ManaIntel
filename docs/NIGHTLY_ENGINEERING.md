# Nightly engineering operating queue

Owner-authorized nightly launches: 22:00, 22:20, 22:40, 23:00 and 23:20 America/New_York. Each uses a fresh project session on GPT-6.2 Sol, low reasoning. These are launch intervals, not task deadlines. Aim to leave a safe checkpoint by 23:30; finish an essential validation/persistence step safely rather than abandoning it. Local Codex automation requires the computer/app to be available. Existing cloud episode schedules remain separate.

The comparative reliability/source-quality review stays weekly, Monday 23:00, in a fresh project session. Nightly work reads its findings and does a quick current-state/evidence/regression check before acting; do not repeat the full historical audit five times a night. The weekly review still follows WORKING_AGREEMENT.md's full analysis prerequisite. Consider twice weekly only if a concrete monitoring need warrants it.

## Recover context and finish work

Read AGENTS.md, WORKING_AGREEMENT.md, ROADMAP.md, this queue and ENGINEERING_DIGEST.md. Recover the applicable GitHub issue/PR, current branch/head, active work and last verification. GitHub issues/PRs and committed docs are the durable record; local checkpoints supplement them. Prefer completing and reconciling existing work over creating additional PRs. Reuse its issue/PR where appropriate. Follow ManaIntel's standing direct production deployment authorization and data/review gates; do not import ManaSpec's release rules blindly.

Each run chooses one measurable bounded slice after inspecting evidence. Advance another unblocked item if necessary, or investigate a recurring blocker. Do not repeat unchanged provider failures or manufacture changes. Broader code cleanup, dependency maintenance, accessibility, performance and architecture work must serve the two-show static archive. Research external products only when it answers a concrete product decision. No speculative feature expansion, new spending, accounts or sources.

## Nightly zero-pick inspection

Once per night, compare the five newest releases and all releases from the
trailing 14 days across both configured feeds with the served archive. Key
episodes by source and feed GUID because episode numbers can repeat. Separately
group attempts in the same window by episode, including older backfills, and
record how many distinct episodes still have zero published picks. Later
launches resume the night's checkpoint and check for new evidence.

For each zero or missing release, use the attempt journal, run selection and
job outcomes, and retained diagnostics to identify the last successful stage
and terminal cause. Distinguish discovery or selection gaps, processing
failures, unpublished results, retained prior picks, and empty extractions.
Confirm a no-pick disposition with source evidence. Record run links,
checkpoint progress, uncertainty and one bounded next action before choosing
any recovery under the existing cooldown, budget and review rules.

## Exclusive writer rule

Before repository edits or remote mutations, acquire the canonical shared lock at C:\Dev\ManaIntel\.tmp\manaintel-engineering.lock with an atomic directory creation that fails if it exists (PowerShell New-Item without -Force, with -ErrorAction Stop). Put .active and an owner record inside it with chat/run identity, task, branch and start time. Hold it through writes, pushes and final checkpoint. All nightly and weekly workers use this same path, including workers in other worktrees. Separate worktrees alone do not protect dependent PR stacks.

If held, perform read-only investigation/verification on an isolated disposable copy, or finish quietly. Do not edit the canonical workspace or touch the same issue/branch/PR stack. Never remove a lock merely because it is old; verify its owning run has finished before recovering it. Release only your own lock by removing its known owner/protection files and the now-empty directory. Do not recursively delete evidence. The .active marker protects it from scratch cleanup.

This lock coordinates local Codex workers; it does not replace checking GitHub Actions production writers and synchronizing archive/state before a push. Do not race scheduled cloud writes.

## Durable handoff and weekly digest

Before finishing, record the task/issue/PR, branch/head, what changed, actual checks/deployment outcome, unresolved uncertainty and one concrete next step. Update this queue or the issue/PR with concise evidence; no checkpoint should exist only in local scratch. Record verified outcome, not intentions. Maintain ENGINEERING_DIGEST.md once weekly with completed work, outstanding PRs, recurring blockers, architectural decisions and next priorities.

Current priority: inspect the first ordinary clock rejection retained by 0.5.43 after a scheduled attempt. If it occurs, use the model, chunk and source fingerprint to scope an offline replay before considering recovery. BB678's late links and FF542's Leviathan omission were corrected. Both episodes remain pending review, and Cool but Rude still has mixed purchase evidence. If browser timeouts keep blocking UI QA, investigate a bounded synthetic headless Chromium pilot. Source audio requires a separate check.

Keep the free-tier request budgets, primary reserve, cooldowns, lifetime counters, new-release priority, checkpoint binding and source-review requirements. Never auto-approve ambiguous picks. Use only the in-app browser for browser interaction; no native desktop or external-browser control. Follow scratch preview/apply rules.

## December 25 nightly checkpoint

Direct master handoff from production `bb250f0`; the GitHub inventory showed
no open issues or PRs. Archive validation passed, all 75 scoped assertions
passed, and all three served catalogs matched at 23:32 UTC (165 episodes,
634 picks, zero findings).

Scheduled [FF472](https://github.com/courtjester15/ManaIntel/actions/runs/51692113981)
ended on a Lite transcription 503. Scheduled
[BB646](https://github.com/courtjester15/ManaIntel/actions/runs/51735570752)
hit a Lite repair 503 followed by a 3.6 repair 504. Both validated,
persisted their attempt records and successfully deployed Pages. The
[cleanup run](https://github.com/courtjester15/ManaIntel/actions/runs/51778463820)
found no eligible validated repair cohort. The November 16 queued dispatch
43799681206 still had no jobs or timestamp movement at review.

R2 evidence check: the retained independent BB678 reading starts at 50:40
and therefore cannot support changes to either earlier link. FF542's
possible later recommendation still needs independent audio context. The
local independent reader lacks ffmpeg and faster-whisper. Next: use the
existing targeted reader on an analysis host with those dependencies for
BB678 at 45:00 through 50:40, then check FF542 around 30:20 for purchase
context. No provider calls or review changes from this pass.

### Independent reader follow-up, December 25

Installed isolated dependencies under `.ffw-work/independent-reader-deps`
(faster-whisper 1.2.1, CTranslate2 4.9.5, imageio-ffmpeg 0.8.2).
The packaged ffmpeg executable runs and `from faster_whisper import WhisperModel`
succeeds on this machine. Missing packages and Windows execution are therefore
not the current blocker. No global Python or system PATH changes were made.

The targeted BB678 2700/340-second run stopped before audio processing:
Hugging Face returned HTTP 403 downloading `vocabulary.txt` for the
`Systran/faster-whisper-small.en` snapshot
`d1d751a5f8271d482d14ca55d9e2deeebbae577f` through its resolve-cache endpoint.
No independent reading was produced, no Gemini calls were spent, and no archive
or review was changed. Do not reinstall or repeat the unchanged download.
Next: establish an authorized accessible model download on an analysis host,
then run the saved source window; keep model access separate from source quality.

To reuse the installed reader in PowerShell, set process-local paths:

```powershell
$env:PYTHONPATH='.ffw-work/independent-reader-deps;src;.ffw-work/pythondeps'
$env:PATH="${PWD}\.ffw-work\independent-reader-deps\bin;$env:PATH"
python tools/quality_comparison.py --phase independent --clip brainstorm-brewery 678 2700 340
```

The bin directory contains the imageio-packaged ffmpeg copied as `ffmpeg.exe`.
This command requires model access to be resolved first. Partial model downloads
remain private in `.ffw-work/asr-models`; they are not source evidence.

### December 25 22:00 nightly checkpoint

Master fast-forwarded to production `eaad6d8`; no open issues or PRs.
Scheduled [run 51867529519](https://github.com/courtjester15/ManaIntel/actions/runs/51867529519)
published BB732 with six picks and a pending review. Publish and Pages jobs
succeeded. Archive validation and all 75 scoped assertions passed. At 03:00:54
UTC all three live catalogs matched 166 episodes and 640 picks.

R2 BB678 model access: the pinned small.en snapshot has config and weights,
but lacks both vocabulary.txt and tokenizer.json. Both files returned HTTP
403 on the upstream raw and explicit direct-download routes under Python TLS.
No independent reading, episode dispatch, provider inference or review
change resulted. Next: use an authorized analysis host with a complete
snapshot for BB678 45:00–50:40, then FF542 around 30:20. Skip further
unchanged downloads on this host. This checkpoint is documentation only.

### December 25 22:20 nightly checkpoint

Master baseline d31b3ae, no open issues or PRs. The independent reader now
accepts an explicit complete local small.en snapshot. It checks all four
required files before loading the model or downloading source audio, and marks
local-snapshot provenance in the resulting report. On an authorized analysis
host, use the existing targeted command with
`--independent-model-dir <complete-snapshot-directory>`. Supply the pinned
snapshot listed above and use a separate output directory if retaining an
earlier reading of the same window.

Six focused tests passed. The real partial snapshot was rejected for its two
missing files before audio processing. Archive validation and 75 scoped
assertions passed. The prior BB732 run's publish and Pages jobs succeeded, and
all three live catalogs matched 166 episodes and 640 picks at 03:20 UTC.
No source audio was decoded, and source review remains open. Next: run BB678
45:00–50:40 with the complete pinned snapshot, then check FF542 around 30:20.

Closeout: master `980dd5c`. [Production run 51889671637](https://github.com/courtjester15/ManaIntel/actions/runs/51889671637)
passed network-free tests, review journeys, validation, staged fidelity and
Pages in deploy-only mode. All three served catalogs matched 166 episodes and
640 picks at 03:22:44 UTC. Local discovery passed 330 of 333 tests initially.
The three nested Git tests failed under sandbox Git configuration and passed
on rerun with working subprocess access. No production episode was processed.

### December 25 22:40 nightly checkpoint

Master baseline `6afc44a`, no open issues or PRs. The two missing small.en
metadata files were recovered from ordinary Git blobs at the pinned revision
using Windows certificate trust and a no-checkout clone with Git LFS smudging
disabled. The tokenizer, vocabulary and cached config match the pinned tree
blob IDs, and the cached weights match its LFS SHA-256. This resolves the
local model-access blocker without another weights download.

BB678 local ASR decoded the full 340 seconds from 45:00 through 50:40. It
places the Pick of the Week transition around 48:40, the Academy Manufactor
name around 49:04 (published start 51:53), and the Argothian Enchantress
name around 50:07 (published start 53:21). These are approximate speech
anchors and support a source-clock discrepancy. They do not establish
precise handoff boundaries, the full second pick ending or speaker
identity. No timestamps or saved reviews were edited. Preserve the private
reading at .ffw-work/quality-independent/bb678-pinned-dec25. Next: bracket
both handoffs against the source before preparing a time-only correction,
then use the recovered snapshot for FF542 near 30:20.

Archive validation, 75 scoped assertions and 11 review journeys passed.
The last production run 51889671637 had successful publish and Pages jobs.
At 03:40 UTC all three live catalogs matched 166 episodes and 640 picks.
No episode dispatch, cloud inference or new Pages deployment was needed for
this evidence checkpoint.

### December 25 23:00 nightly checkpoint

Master baseline c7e015a, no open issue or PR. An overlapping 48:20–53:00
local small.en reading decoded all 280 seconds and bracketed the BB678
handoffs. The limited correction moves Academy Manufactor to 48:57 and
Argothian Enchantress to 50:03, clearing their old end clocks. The two
starts lead into the card mentions by a few seconds. All five pick IDs and
the three previous correction operations were preserved. The episode stays
pending review. Speaker attribution and other claims were outside this
machine source check. Private report: .ffw-work/quality-independent/bb678-handoffs-dec25.
No cloud inference or episode retry. Archive validation, 75 scoped assertions
and 11 review journeys passed. Next: check FF542 around 30:20.

Closeout: correction commit 2f53bed on master. The
[production deploy-only run 51895721381](https://github.com/courtjester15/ManaIntel/actions/runs/51895721381)
passed publish and Pages. At 04:20:15 UTC, all three served catalogs matched
the corrected archive (166 episodes, 640 picks, zero findings). The local
scratch preview and apply each reported 0 MiB.

### December 26 FF542 source checkpoint

Master fast-forwarded to production `524f8b7`. No open issues or PRs.
[FF473](https://github.com/courtjester15/ManaIntel/actions/runs/51905214069)
hit Lite and 3.6 repair 503s.
[BB644](https://github.com/courtjester15/ManaIntel/actions/runs/52026137639)
hit a transcription 503. Both publish jobs failed after recording the
attempts, and both Pages jobs succeeded. At 03:03 UTC all three live catalogs
matched 167 episodes and 640 picks. Archive validation, 75 scoped assertions,
and 11 review journeys passed.

Pinned local small.en decoded FF542 from 29:20–33:10 and 32:45–34:50.
The discussion moves from Mind Stone to a new card around 30:19 and names
Cool but Rude around 30:32. Around 32:50, one speaker cites foils at about
$7 and projects $15 or more in a couple of years. Around 34:19, another
speaker says they are in no hurry to buy. The excerpt ends mid-discussion.
This establishes the topic and mixed purchase context. A buy recommendation,
speaker names and the segment ending remain unresolved. The two original
picks remain pending review. No cloud inference, retry, or review mutation.
Private machine reports are under .ffw-work/quality-independent/ff542-dec26
and ff542-dec26-tail/reports. Next: check from 34:40 through the topic
handoff for a final buy/watch disposition before considering a limited addition.

### December 26 FF542 handoff follow-up

Master baseline `8f98c10`; no open issues or PRs and no active production
writer. Pinned local small.en decoded the full 34:40–37:20 window for FF542.
At about 35:59 one speaker argues there is a viable entry point for Cool but
Rude, citing sold volume relative to available listings. The other speaker
maintains the disagreement around 36:02. Around 36:14 they hand off to a Final
Fantasy card that the ASR renders phonetically as Summon: Leviathan. This
supports a qualified entry thesis from one speaker and a separate later topic.
Precise printing, speaker identity and the later card's disposition remain
unverified. Keep both existing picks pending review. Before a limited addition,
check 37:15 through the next handoff for the later card's purchase context and
verify its identity. Private machine reading:
.ffw-work/quality-independent/ff542-dec26-handoff/reports. No episode retry,
cloud inference or review mutation.

Archive validation, 75 scoped assertions and 11 review journeys passed. At
03:22:37 UTC all three live catalogs matched 167 episodes and 640 picks.
The latest scheduled run 52026137639 had a failed publish job after the
transcription 503 and a successful Pages deployment. This checkpoint only
changes documentation and does not trigger a new Pages build.

### December 26 FF542 later recommendation

Master baseline 7262719. With approved host networking, the pinned local
small.en reader decoded all 240 seconds from 37:15 through 41:15. In the
overlapping earlier reading, the name is phonetic, but the 4UU Saga's bounce
and attack-triggered draw effects match [Summon: Leviathan, FIN 361](https://www.cardkingdom.com/mtg/final-fantasy-variants/summon-leviathan-0361-borderless-foil).
At 37:22–37:40 the main speaker revises a proposed entry from $15 to about
$13 and projects $25 in roughly six months. Around 38:09–38:29 the speaker
repeats the entry and discusses alternative printings without withdrawing the
borderless foil thesis. Another speaker describes buying a small quantity
as part of a wider order around 38:38. The Dune discussion begins around
39:27. These are machine-derived source anchors. Speaker names remain unknown.

The two existing picks remain pending review. Next: prepare a limited
Summon: Leviathan addition against the current extraction, preserving the
existing picks and unresolved Cool but Rude disposition. Private report:
.ffw-work/quality-independent/ff542-dec26-resume/reports. No cloud inference
or episode retry.

Archive validation, 75 scoped assertions and 11 review journeys passed.
The GitHub connector returned no open issues or PRs. Host-network checks
matched remote master and showed no active production writer in recent runs.
At 04:00:27 UTC all three served catalogs matched 167 episodes and 640 picks.
Existing run 52026137639 had a failed publish job and successful Pages job.
This documentation-only checkpoint needs no new Pages build.

### December 26 FF542 limited addition

From master baseline 99bc73c, added Summon: Leviathan (FIN 361 borderless
foil) through a durable correction bound to the December 9 extraction.
The listening link starts at the approximate 36:14 handoff. The pick
records the roughly $13 entry and $25 projection in about six months.
The two original recommendations and extraction are preserved. FF542
remains pending review, with speaker identity and Cool but Rude unresolved.
The original machine section boundary still predates the added pick.
Archive validation, 75 scoped assertions, six limited-correction tests,
11 review journeys and exact preservation of the two original picks
passed. No episode retry or cloud inference. Next: retain FF542 in review
and reassess fresh R2 evidence on the next pass.

Closeout: master f23d394. The [deploy-only run 52056108567](https://github.com/courtjester15/ManaIntel/actions/runs/52056108567)
passed publish and Pages. At 04:22:56 UTC all three live catalogs matched
167 episodes and 641 picks with zero findings. Scratch preview and apply
both reported 0 MiB.

### December 27 BB644 checkpoint audit

Master baseline a8ecf34. No open issues or PRs. The scheduled
[FF472 run](https://github.com/courtjester15/ManaIntel/actions/runs/52064134517)
stopped on a Lite transcription 503. The next
[BB644 run](https://github.com/courtjester15/ManaIntel/actions/runs/52190547674)
reused chunks 1–2 and saved chunk 3. Both Lite responses for chunk 4 reached
STOP but failed explicit clock validation. Both runs persisted their attempts
and deployed Pages. BB644 still has zero picks.

The BB644 checkpoint artifact contains exactly the three accepted chunks.
The transcript artifact contains no BB644 rejected payload. The ordinary
transcription path discards the parsed response at clock validation, before
the timing-repair rejection recorder can retain it. The specific invalid
clock shape and whether it is safe to interpret remain unknown.
Next: evaluate retaining the rejected ordinary clock payload under the
existing private transcript artifact policy, with a network-free replay of
the rejection path. Preserve strict clock validation and checkpoint binding.
No new episode attempt, inference or review mutation in this audit.

Archive validation, 75 scoped assertions and 11 review journeys passed.
At 03:13 UTC all three live catalogs matched 167 episodes and 641 picks.
This documentation-only audit requires no new Pages build.

### December 27 ordinary clock rejection replay

Direct master from 599038b, with no open issue or PR. Ordinary clock
rejections now capture the parsed response, model, episode, chunk and source
fingerprint in the existing private transcript diagnostics. A synthetic
numeric-clock replay stayed rejected across the configured attempts, saved
private evidence for each distinct model, and created no accepted checkpoint.
No production episode attempt or recovery. Next: inspect the first naturally
retained ordinary rejection. BB644's original clock shape remains unknown.

Archive validation, 75 scoped assertions and 11 review journeys passed.
Local discovery passed 331 of 334 tests under sandbox configuration. The
three nested Git cases passed on rerun with working subprocess access.

Closeout: master 00a95cb. The [deploy-only run 52216645449](https://github.com/courtjester15/ManaIntel/actions/runs/52216645449)
passed publish and Pages, including network-free tests and staged fidelity.
At 03:26 UTC all three live catalogs matched 167 episodes and 641 picks
with zero findings. No live inference or review changes. Scratch preview
and apply each reported 0 MiB.

### December 27 queue reconciliation

Master baseline b6a1b4d. GitHub showed no open issues or PRs. The latest
archive run was the 0.5.43 deploy-only run 52216645449, with successful
publish and deploy jobs. No later scheduled run has exercised rejection
capture. The November 16 dispatch still has no jobs or timestamp movement.
At 03:41 UTC all three served catalogs matched 167 episodes and 641 picks.
Archive validation, 75 scoped assertions and 11 review journeys passed.
No runtime or review changes. Next: inspect the first naturally retained
clock rejection and preserve uncertainty about BB644's earlier failure.

### December 27 clock diagnostics handoff

Master baseline 2dcb60f. No open issues, PRs or active production writers.
The last archive run, 52216645449, passed publish and Pages. No later
scheduled archive run has exercised 0.5.43. The old November dispatch still
has no jobs. The runbook now records how to identify a matching ordinary
clock rejection among restored artifacts and replay its sanitized shape
offline. BB644's earlier clock shape remains unknown. Next, use the runbook
on the first matching artifact from normal processing.

Archive validation, 75 scoped assertions and 11 review journeys passed.
All three live catalogs matched 167 episodes and 641 picks at 04:02 UTC.
This docs-only checkpoint needs no Pages build. Scratch reclaimed 0 MiB.

### December 28 zero-pick baseline

As of December 29 at 03:17 UTC on production `3ffb48b`, both configured feeds
matched the archive for all five newest releases and all three releases in the
trailing 14 days. The five had 6, 3, 4, 6 and 4 published picks in release
order. The December 11 and December 18 Brainstorm Brewery releases both use
episode number 730 and have different GUIDs. Archive validation passed, and all
three live catalogs matched 167 episodes and 641 picks with zero findings.

The attempt journals for the same window show 32 attempts on 13 distinct
episodes, including backfills. Four of the five most recently attempted
distinct episodes still have zero picks. All four were released in 2025.
The fifth, BB732, published six picks and remains in review. FF474 is the
additional zero among the 13. All 19 attempts on the five still-empty
episodes stopped during transcription or timing repair, before extraction.

| Episode | Latest evidence |
| --- | --- |
| BB644 | Chunk 4 was saved after the earlier clock rejection. Timing repair later stopped on Gemini 503s. [Run 52437004059](https://github.com/courtjester15/ManaIntel/actions/runs/52437004059) |
| FF473 | Timing repair saved progress and stopped with a bounded continuation required. [Run 52238968994](https://github.com/courtjester15/ManaIntel/actions/runs/52238968994) |
| FF472 | Lite returned 503 during transcription of chunk 3. [Run 52064134517](https://github.com/courtjester15/ManaIntel/actions/runs/52064134517) |
| BB646 | Lite returned 503 and the 3.6 repair fallback returned 504. [Run 51735570752](https://github.com/courtjester15/ManaIntel/actions/runs/51735570752) |
| FF474 | Timing repair saved progress and stopped with a bounded continuation required. [Run 50583275569](https://github.com/courtjester15/ManaIntel/actions/runs/50583275569) |

The two latest production attempts persisted their outcomes and deployed
Pages successfully. The nightly Codex schedule now explicitly prioritizes
this inspection. Next, inspect FF473's saved repair checkpoint and BB644's
new chunk and repair evidence before choosing a continuation. No new
provider calls or review changes were made in this audit.

### December 28 retained zero-pick evidence

Follow-up on master bf5b7e9. The two private checkpoint artifacts confirm
the attempt journals. Both episodes still have zero published picks and
stopped before extraction. Neither has a source-confirmed no-pick disposition.

- FF473 (April 27, 2025, SoundCloud track 2086119438) has six original
  chunks and completed repairs for chunks 1 and 3. Chunk 5 remains, with
  no repair checkpoint for it. The two-repair limit ended the
  [December 28 attempt](https://github.com/courtjester15/ManaIntel/actions/runs/52238968994).
  Lifetime attempts are six and the episode is quarantined. Next, check
  explicit continuation eligibility and available reserve for chunk 5
  before any exact-GUID dispatch.
- BB644 (April 18, 2025, feed post 15656) has all four original chunks.
  Repair chunk 3 has three saved quarter files and lacks a completed
  parent checkpoint. Gemini Lite 503s ended the
  [December 29 UTC attempt](https://github.com/courtjester15/ManaIntel/actions/runs/52437004059).
  The prior malformed clock shape remains unresolved. The journal sets
  normal periodic eligibility at December 31 02:58:32 UTC, subject to
  the existing selection and capacity gates.

Both runs persisted state and successfully deployed Pages despite the
processing failures. The served catalogs matched 167 episodes and 641 picks
at 03:22 UTC, with zero fidelity findings. Archive validation, scoped
evaluation and 11 review journeys passed. No open issues or PRs. This
checkpoint is documentation only. No dispatch, inference or review change.

### December 28 FF473 continuation preflight

On master dc39640, FF473 (SoundCloud track 2086119438) remains quarantined
after six lifetime attempts. The last attempt saved repairs for chunks 1 and
3 and stopped before extraction. Its exact [checkpoint artifact](https://github.com/courtjester15/ManaIntel/actions/runs/52238968994)
is available through January 11 at 06:26 UTC. Chunk 5 remains unresolved.
The Pacific December 28 ledger shows 5 Lite and 1 Flash requests, both
below the 32-request optional ceiling. Neither model has a daily exhaustion
flag and both recorded cooldowns cleared by 03:29 UTC. These are application
counts, with no guarantee of provider availability.

The main workflow supports exact-GUID checkpoint restore and incremental
repair, but incremental dispatch uses primary capacity and can spend the
16 requests reserved for primary work. Review mode enforces reserve and
revisits original chunks beyond this recovery. Inspected cleanup coverage
enforces reserve, but restores the latest shared cache by prefix and
cannot explicitly require this incomplete checkpoint artifact. No
dispatch was made. Next: evaluate a fail-closed exact-artifact incremental
continuation with optional accounting and a network-free preflight that
proves chunk 5 is the sole remaining repair. Preserve quarantine and the
existing review gates.

No open issue, PR or active production writer. The latest archive run
[52437004059](https://github.com/courtjester15/ManaIntel/actions/runs/52437004059)
failed processing BB644 and deployed Pages successfully. At 03:42 UTC all
three live catalogs matched 167 episodes and 641 picks with zero findings.
Archive validation and 11 review journeys passed. Documentation only.

### December 28 FF473 offline repair plan

On master 0b47211, replayed the current timing planner against the exact FF473
retained transcript from [run 52238968994](https://github.com/courtjester15/ManaIntel/actions/runs/52238968994).
The transcript matches the current prompt version. After the pipeline's
boundary filtering, clock heuristics flag no additional chunks. The tracked
timing adjustments began at chunks 1, 3 and 5. Validated repairs clear 1 and 3,
leaving chunk 5 as the only planned repair with this transcript. The paired
artifact has all six original checkpoints and completed repair parents for
1 and 3. This refines the prior preflight. Exact transcript restoration
with reviewed repair mode can use the existing optional budget without
revisiting the originally clean chunks on this input. Explicit transcript
reuse currently validates the GUID and transcript shape. Before any dispatch,
verify the retained source URL and prepared audio layout against current
inputs and exercise an offline preflight that stops if the plan differs from
chunk 5. The source audio, repair outcome and any extracted picks remain
unverified. FF473 remains quarantined and at zero picks.

No new production attempt, open issue or PR, or active writer. The latest
BB644 processing job failed and its Pages job succeeded. At 04:03 UTC,
all three served catalogs matched 167 episodes and 641 picks. Archive
validation, 75 scoped assertions and 11 review journeys passed. No dispatch,
inference or review change. Private artifact copies were removed. This
documentation-only checkpoint requires no Pages build.

### December 28 FF473 source and plan guard

On master 057c655, the live SoundCloud feed returned the same enclosure for
track 2086119438 as the retained [December 28 transcript](https://github.com/courtjester15/ManaIntel/actions/runs/52238968994).
Local preparation with the production 900-second segmentation settings
produced six chunks, matching the retained transcript count. This checked
layout. Cross-run byte fingerprints remain unverified.

An offline check using the timing planner accepted exactly chunk 5 and
rejected a copy with repair history removed, which planned chunks 1, 3
and 5. The check ran outside the workflow. Next, evaluate placing this
guard after actual input preparation and before the first provider call
in exact-transcript review mode. Keep FF473 quarantined and at zero
published picks pending gated recovery. No retry or review change.

There were no open issues, PRs or active production writers in the checked
inventory. The latest [BB644 run](https://github.com/courtjester15/ManaIntel/actions/runs/52437004059)
failed publish and succeeded in Pages. Archive validation and all 11
review journeys passed. At 04:23:36 UTC the three live catalogs matched
167 episodes and 641 picks. This documentation checkpoint needs no new
Pages build.

### December 29 zero-pick audit

At December 30 03:02 UTC on master 4407376, both live feeds matched the
archive by GUID for all five newest releases. The trailing 14 days contained
three releases, all with picks.

| Release date (UTC) | Episode | Feed ID | Picks |
| --- | --- | --- | ---: |
| Dec 25 | BB732 | 36685 | 6 |
| Dec 18 | BB730 | 36682 | 3 |
| Dec 18 | FF543 | 2459351604 | 4 |
| Dec 11 | BB730 | 36677 | 6 |
| Dec 4 | BB729 | 36668 | 4 |

The trailing 14 days had 32 attempts on 14 distinct episodes. Twenty
attempts were on the six 2025 backfills that still have zero picks.
All six stopped before extraction. The audit found no retained or unpublished
pick result, unexplained empty extraction, or source-confirmed no-pick episode
among these six.

| Released (2025 UTC) | Episode / feed ID | Attempts | Latest terminal cause |
| --- | --- | ---: | --- |
| Apr 11 | FF471 / 2075835096 | 1 | Repair chunk 1: Lite and Flash 503s after a timing rejection and partial split progress. [Run 52653471476](https://github.com/courtjester15/ManaIntel/actions/runs/52653471476) |
| Apr 20 | FF472 / 2080784742 | 5 | Lite 503 on original chunk 3. [Run 52469182774](https://github.com/courtjester15/ManaIntel/actions/runs/52469182774) |
| Apr 27 | FF473 / 2086119438 | 6 | Repair limit reached after saving chunks 1 and 3. [Run 52238968994](https://github.com/courtjester15/ManaIntel/actions/runs/52238968994) |
| May 3 | FF474 / 2088575925 | 2 | Repair limit reached with progress saved. [Run 50583275569](https://github.com/courtjester15/ManaIntel/actions/runs/50583275569) |
| Apr 18 | BB644 / 15656 | 3 | Repair chunk 3 stopped on Gemini 503s. [Run 52437004059](https://github.com/courtjester15/ManaIntel/actions/runs/52437004059) |
| May 2 | BB646 / 15662 | 3 | Repair chunk 3 hit Lite 503 and Flash 504. [Run 51735570752](https://github.com/courtjester15/ManaIntel/actions/runs/51735570752) |

The new FF471 artifact holds four original checkpoints and a repair split
plan, one quarter and three adaptive checkpoint files for chunk 1, with
no completed repair parent. The private diagnostics contain the rejected
Lite repair payload. The journal records nine invalid bounds in a
225-second clip. This is a repair rejection. The artifact inventory
contained no ordinary clock rejection payload. FF472 restored original
chunks 1 and 2 and saved no new original chunk. Neither check assessed
source audio. The next FF471 diagnostic is offline replay of chunk 1's
retained split plan to identify the unresolved span. The FF473 guarded
chunk-5 continuation remains open.

Both new runs succeeded at durable persistence and Pages deployment despite
failed publish jobs. The latest cleanup found no eligible validated repair
cohort. At 03:01:49 UTC all three served catalogs matched 168 episodes and
641 picks with zero findings. Archive validation, 75 scoped assertions
and 11 review journeys passed. No open issues or PRs. This is a docs-only
checkpoint. No inference, episode retries or review changes were made.

### December 29 FF471 split replay

On master 61c9087, replayed the production timing-repair path against FF471
(SoundCloud 2075835096) using the exact retained fingerprint and 899.964-second
split plan from [run 52653471476](https://github.com/courtjester15/ManaIntel/actions/runs/52653471476).
With media preparation stubbed and provider calls intercepted, the loader
reused quarter 1 and reached its first uncached request on quarter 2,
224.991–449.982 seconds into chunk 1. Quarters 3 and 4 have no saved quarter
checkpoints and were beyond the replay stop. FF471 remains at zero before
extraction. This establishes the resume point under the retained fingerprint.
Current prepared-audio compatibility and source accuracy remain unverified.
Next, verify current input binding and budget before any bounded continuation.
Keep FF473's guarded chunk-5 continuation open.

Archive validation passed. At 03:22 UTC all three live Pages catalogs matched
168 episodes and 641 picks. The latest run failed publish and succeeded in
Pages. No open issue or PR or newer production run was observed. This is a
documentation-only checkpoint. No provider calls, dispatch, or review change.

### December 29 FF471 input binding check

On master f265bb8, the current SoundCloud feed returned FF471 (track
2075835096), and its enclosure prepared to four chunks with the production
900-second target. The production fingerprint function, using the current
transcription prompt and Lite configuration, returned a different fingerprint
from the four original checkpoints in
[run 52653471476](https://github.com/courtjester15/ManaIntel/actions/runs/52653471476).
Local FFmpeg was Windows 9.0.2. The run installed Ubuntu 7:8.0.1-3ubuntu2.
The mismatch could come from media preparation or another fingerprinted input.
The exact artifact is available through January 13 at 01:22 UTC. Next,
reproduce the original runner preparation and compare the fingerprint offline
before considering a continuation.

The Pacific December 29 ledger recorded 8 Lite and 1 Flash requests, below
the 32-request optional ceiling per model. Both recorded cooldowns cleared
and neither model was marked daily exhausted. Provider availability and
recovery eligibility remain unverified. FF471 remains at zero before
extraction. No dispatch, provider calls or review changes. FF473's chunk-5
guard remains open.

Archive validation and all 11 review journeys passed. At 04:01 UTC all
three served Pages catalogs matched 168 episodes and 641 picks. The FF471
run failed publish and succeeded in Pages. No open issue, PR or active
production job was observed. Documentation only.

### December 31 zero-pick audit and BB643 checkpoint replay

At January 1 04:10 UTC on production b2621bc, both feeds matched the
archive by GUID for the five newest releases.

| Release date (UTC) | Episode | Feed ID | Picks |
| --- | --- | --- | ---: |
| Dec 25 | BB732 | 36685 | 6 |
| Dec 18 | BB730 | 36682 | 3 |
| Dec 18 | FF543 | 2459351604 | 4 |
| Dec 11 | BB730 | 36677 | 6 |
| Dec 4 | BB729 | 36668 | 4 |

The strict trailing 14 days contained two releases, both from Brainstorm
Brewery and both with picks. Separately, the attempt journals record 31
attempts on 14 episodes. Nine attempts were on four still-empty 2025
backfills. All four stopped before extraction.

| Release date (2025 UTC) | Episode / feed ID | Attempts | Latest terminal cause |
| --- | --- | ---: | --- |
| Apr 11 | BB643 / 15653 | 1 | Lite 503 on original chunk 2 of 4. [Run 52693614318](https://github.com/courtjester15/ManaIntel/actions/runs/52693614318) |
| Apr 27 | FF473 / 2086119438 | 4 | Bounded repair limit with chunk 5 outstanding. [Run 52238968994](https://github.com/courtjester15/ManaIntel/actions/runs/52238968994) |
| May 2 | BB646 / 15662 | 3 | Lite 503 and Flash 504 during repair. [Run 51735570752](https://github.com/courtjester15/ManaIntel/actions/runs/51735570752) |
| May 3 | FF474 / 2088575925 | 1 | Bounded repair limit after saving progress. [Run 50583275569](https://github.com/courtjester15/ManaIntel/actions/runs/50583275569) |

No source-confirmed empty episode, unexplained empty extraction, or
unpublished pick result was identified among these four. BB643's failed
publish persisted its outcome and Pages succeeded. Since the prior audit,
FF471 published four picks, BB644 five and FF472 five. All three runs
passed publish and Pages. BB644 and FF472 remain pending review.
[FF471](https://github.com/courtjester15/ManaIntel/actions/runs/52875143853),
[BB644](https://github.com/courtjester15/ManaIntel/actions/runs/52914432805),
[FF472](https://github.com/courtjester15/ManaIntel/actions/runs/53068626030).

The exact BB643 artifact expires January 13 at 06:20:56 UTC. Offline,
the current restore and loader accepted only original chunk 1 under the
artifact's recorded fingerprint and four-chunk layout. The loader rejected
a mismatched fingerprint and chunk count. No original chunks 2–4 or repair
checkpoints were restored. Next, compare the fingerprint of the current
prepared enclosure with the retained fingerprint before considering a
continuation. Current media binding and source accuracy remain unverified.
No provider call, retry or review change.

The December 29 FF471 owner was verified finished after a usage-limit
failure. Its abandoned lock record and unpushed b732b53 commit were
preserved locally. The latter's runner replay is superseded for recovery
by FF471's successful publication. Master was aligned with b2621bc,
preserving all production archive and state changes. No open issue or PR.
Archive validation and all 11 review journeys passed. At 04:21 UTC the
three served catalogs matched 169 episodes and 655 picks. Private scratch
copies were removed and cleanup reclaimed 0 MiB. Documentation only.

### January 1 zero-pick audit and FF474 checkpoint

At January 2 03:21 UTC on production 9c36e1c, the five newest releases
from the two live feeds all matched the served archive by feed GUID.

| Released (UTC) | Episode / feed ID | Picks |
| --- | --- | ---: |
| Jan 1 | BB733 / 36688 | 2 |
| Dec 25 | BB732 / 36685 | 6 |
| Dec 18 | BB730 / 36682 | 3 |
| Dec 18 | FF543 / 2459351604 | 4 |
| Dec 11 | BB730 / 36677 | 6 |

The strict prior 14 days contained BB733 and BB732, both with picks.
Separately, 31 journaled attempts covered 15 distinct episodes. Six
attempts were on the three 2025 backfills that still have zero picks.
All three stopped before extraction. Their publish jobs failed and
Pages jobs succeeded.

| Released (2025 UTC) | Episode / feed ID | Attempts | Latest terminal cause |
| --- | --- | ---: | --- |
| Apr 11 | BB643 / 15653 | 1 | Lite 503 on original chunk 2 of 4. [Run 52693614318](https://github.com/courtjester15/ManaIntel/actions/runs/52693614318) |
| Apr 27 | FF473 / 2086119438 | 4 | Bounded repair limit with chunk 5 outstanding. [Run 52238968994](https://github.com/courtjester15/ManaIntel/actions/runs/52238968994) |
| May 3 | FF474 / 2088575925 | 1 | Bounded repair limit with chunk 4 outstanding. [Run 50583275569](https://github.com/courtjester15/ManaIntel/actions/runs/50583275569) |

FF474's exact private checkpoint contains all five original chunks and
completed repair parents for chunks 1 and 2. Chunk 4 has no repair
checkpoint. The journal shows a rejected clock during repair, followed
by successful repair of chunk 2. The configured repair limit ended the
attempt. The checkpoint and paired transcript expire January 3 at
approximately 04:58 UTC. Next, replay the exact FF474 transcript's
repair plan offline before expiry and check that only chunk 4 remains.
Current prepared-media binding is unverified. BB643's current feed
enclosure matches the archived URL; prepared-byte binding to its
retained checkpoint remains open. No source-confirmed empty episode,
unexplained empty extraction or unpublished pick result was identified.

[BB733](https://github.com/courtjester15/ManaIntel/actions/runs/53102928483)
and [BB646](https://github.com/courtjester15/ManaIntel/actions/runs/53227749420)
published two and three picks respectively, with successful publish and
Pages jobs. All three live catalogs matched 170 episodes and 660 picks.
Archive validation and 11 review journeys passed. No source-audio check,
provider call, retry or review mutation. No open issues or PRs. This
documentation-only checkpoint needs no new Pages build.

### January 1 FF474 offline repair replay

On master ce93991, the retained transcript for FF474 (SoundCloud
2088575925) from [run 50583275569](https://github.com/courtjester15/ManaIntel/actions/runs/50583275569)
matched the current transcription prompt. The current timing planner
with the five-chunk layout and completed repairs for chunks 1 and 2
selected only chunk 4. Removing those two recorded repairs in the
offline control selected chunks 1, 2 and 4. FF474 still has zero picks
after the repair limit ended processing before extraction.

Current prepared-media binding and source accuracy remain unverified.
Next, compare the current enclosure and prepared-audio binding to the
retained checkpoint before its January 3 04:58 UTC expiry. Any recovery
remains subject to the existing eligibility, reserve and review gates.
No provider calls, retries or review changes.

No newer archive run or open issue or PR. BB646 publish and Pages both
passed in run 53227749420. At 03:41:35 UTC all three live catalogs matched
170 episodes and 660 picks. Archive validation passed. Documentation only.
