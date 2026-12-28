# ManaIntel Production Runbook

## Prioritized review queue

Open **Review queue** in the site navigation or dashboard. The queue derives
navigation hints from effective published evidence using the existing conservative
issue classifier. It orders coverage/timing ahead of intent/scope, then
identity/printing, then unspecified reasons; newest episodes come first within
each priority. Original statuses are displayed and unchanged. Machine-checked
output can retain warnings; its inclusion does not establish a new regression.

Filter by show or issue and search episode titles/numbers, cards and reasons.
The URL preserves those filters. Category counts overlap because one episode can
have several issues. Expand **Recorded reasons** for evidence-specific listening
links; timestamps themselves may need checking. **Review episode** opens the
existing correction workspace with its durable override/revision protections.
Saved corrections without approval stay in the queue; human approvals are
excluded. Unknown reasons never count as resolved. Unfinished processing belongs
to the linked recovery view. Opening either view performs no model calls,
retries or approvals. This queue is not an independent source-accuracy score.

## Automated service

GitHub Actions runs `.github/workflows/ffw.yml` at 20:17 UTC for fresh backfill and at 00:17 UTC for bounded failed recovery. It reads both public podcast feeds:

`https://feeds.soundcloud.com/users/soundcloud:users:201003125/sounds.rss`

`https://feeds.feedburner.com/brainstormbrewerypodcast`

The production stages are feed discovery, eligibility-first selection, durable queueing, streamed temporary download, ffmpeg normalization/splitting, provider transcription, Cards to Watch boundary detection, schema-constrained extraction, validation, bot commit, and Pages deployment. The checked-in workflow is intentionally free-tier-only: scheduled processing and the low-pick queue select the responding Gemini `gemini-3.5-flash-lite` model for transcription and extraction. The identical fallback setting is deduplicated, so the adapter does not call the same model twice as two providers. Manual dispatch retains `gemini-3.6-flash` as an explicit availability-test option, with Flash Lite fallback, but does not automatically probe the repeatedly unavailable model on every episode. It does not configure or use OpenAI. The OpenAI adapters remain dormant for a possible future explicit paid opt-in.

Before publication, `FFW_TARGETED_VERIFICATION_ENABLED=true` permits up to `FFW_TARGETED_VERIFICATION_MAX_PICKS` focused second-listen checks for card-name/transcription ambiguities. Each check sends only a short excerpt around the pick timestamp. A correction is accepted only when the second listen supplies a name that Scryfall verifies exactly; unavailable verification remains non-fatal and the pick stays in review. Printing and foil ambiguity is not auto-approved.

After a successful episode attempt, ManaIntel checks up to `FFW_CARD_RESOLUTION_BATCH_SIZE` uncached card names against Scryfall. Exact matches are projected as canonical names; fuzzy matches are only review suggestions. Resolution failures do not fail podcast ingestion. Run `manaintel resolve-cards --limit N` for an explicit historical sweep or add `--refresh` after a resolver-version change.

MTG Fast Finance boundary detection is bidirectional. Show-outline mentions of Cards to Watch do not count as a section start, regardless of when the agenda occurs; when multiple markers remain, the marker most closely followed by recommendation language wins. A separate pick-wrap phrase or structural transition into the weekly feature named by the episode title/show notes supplies end evidence only after pick language has occurred. Independent ending evidence improves section confidence; without it, extraction is conservatively capped at 20 minutes after the trusted start and remains a diagnostic warning when extraction still yields approved picks. Transcript sequence, not provider timestamps, owns structural ordering because malformed chunk timestamps can collapse at a chunk boundary. A weak start, missing section, empty extraction, or pick-level ambiguity remains `needs_review`, and a generic topic word inside a pick discussion is not sufficient to close the section.

Brainstorm Brewery applies the same start-evidence rules to Breaking Bulk, Bulk to Binder, and Pick of the Week. Intro/agenda mentions are excluded, the first credible recommendation marker starts the section, and recommendation language can supply the start when the host does not repeat a segment label. Because Breaking Bulk and Pick of the Week can be separated by a long topic discussion, the detector preserves both blocks and trusts an ending only after the last recommendation marker or cue; otherwise it caps the tail at 20 minutes and leaves the result reviewable.

One concurrency group serializes all writers. The 20:17 UTC `next` run scans newest to oldest and processes at most one untouched eligible episode. `complete`, `needs_review`, and `failed` records skip before download or provider calls, so new releases take priority. The 00:17 UTC `retry_then_next` run selects at most one episode: the newest due retry first, otherwise the newest untouched episode across both feeds. Both automatic runs therefore advance the same newest-to-oldest cursor without an episode-age cutoff. It never attempts both. Retryable errors cool down for six hours and stop after three total episode attempts. A runner crash after an external API response but before the next durable Git commit can cause a repeated API call; file-backed Git state cannot guarantee exactly-once external billing.

The October 16 schedule experiment targets evening provider availability: triggers at 4:17 p.m. / 8:17 p.m. EDT aim for actual starts around 6–8 p.m. / 10 p.m.–midnight if the observed 2–4-hour GitHub delay persists. Fixed UTC schedules shift to 3:17 p.m. / 7:17 p.m. EST in winter. Starts may be prompt, much later, or missed; do not treat lag as a guaranteed offset. The two triggers are four hours apart: a new failure may still be cooling down at the second run, which then considers an untouched episode instead. The existing low-pick queue times and successful-primary gate remain in place. Compare actual model-call times and usable episode outcomes after two weeks of ordinary processing; do not manufacture calls to fill the sample.

### Periodic provider recovery (0.5.32)

The three-attempt rule above still bounds semantic/model-output and ambiguous
failures. Explicit transient-provider outages (HTTP 500/502/503/504 or supported
network timeouts/disconnections) now renew eligibility after 48 hours at lifetime
attempts 3–5, then weekly from attempt 6. This uses the existing daily retry
slot; it adds no workflow or provider budget. New untouched releases within seven
days take priority. Eligibility is reassessed on selection, including legacy
outage records; source metadata and lifetime counters are preserved. Catalogs
project the same eligibility without changing original failure evidence.

Manual-review gates, quota/configuration errors, ambiguous shared-capacity stops,
synthetic episodes, semantic empty extractions and exhausted repair budgets do
not gain this exception. Missing or invalid failure timestamps cannot renew.
Every new attempt still respects the shared capacity ledger, provider cooldown,
repair limits and checkpoint fingerprints. A new semantic/manual failure stops
periodic recovery. Repeated pure outages back off rather than disappearing from
consideration. Status shows lifetime attempts, backoff and eligible-after/since,
without promising a queued job. No episode is approved by this scheduling policy.

### Rejected duplicate extractions (0.5.33)

Duplicate pick IDs or recommendation keys now fail prepublication validation.
The candidate is saved as `.ffw-work/reprocess-reports/<episode>.rejected.json`
and uploaded through the existing private reprocessing artifact (14 days).
Inspect conflicting fields and source evidence before correcting or retrying;
do not merge ambiguous records automatically. The failure is manual_intervention,
so provider-outage renewal cannot bypass it. Existing published files survive a
failed forced replacement. A journal reporting complete is insufficient recovery
evidence: full archive validation, durable persistence and Pages must also pass.

## One-time GitHub setup

1. Open the repository, then **Settings -> Secrets and variables -> Actions -> New repository secret**. Name the production secret exactly `GEMINI_API_KEY` and paste a valid Google AI Studio API key. Do not add an OpenAI key for the checked-in production workflow.
2. Open **Settings → Actions → General → Workflow permissions**. Select **Read and write permissions**, then save.
3. Open **Settings → Pages → Build and deployment → Source**. Select **GitHub Actions**.
4. If GitHub pauses the first deployment, open **Actions → ManaIntel automated archive → the waiting run → Review deployments**, approve `github-pages`, and continue.

## Controlled live validation

Manual live runs are intentionally capped. For one Brainstorm Brewery episode, use `next`, `source=brainstorm-brewery`, `batch_size=1`, leave `force_guid` blank, and set `deploy=true`. The workflow rejects zero, blank, negative, and over-cap batch sizes so a manual run cannot accidentally process the full RSS feed. The limit counts eligible episodes after durable-state filtering, not the newest feed positions.

The first Gemini validation attempt used `gemini-2.5-flash`, which returned `404 NOT_FOUND` for this key because that model was not available to new users. That run also demonstrated why provider-wide failures must stop the batch: the old `episode_limit=0` default meant "all episodes" and published roughly 500 failed live records. The archive/state cleanup commit removes those generated failure records and keeps the synthetic fixture archive only.

Provider-wide failures include missing or invalid keys, unavailable models, quota exhaustion, transient provider capacity, and provider schema capability errors. They stop the current batch so one outage does not burn through multiple episodes. Missing credentials, unsupported models, and incompatible schemas are non-retryable configuration failures. During transcription, quota (`429`), disconnect, timeout, and `5xx` errors receive the configured primary retries and one request on the same-key fallback model. If both models fail, the episode remains retryable after the normal cooldown. Episode-specific bad input, such as oversized or empty audio, is quarantined and does not stop unrelated work.

The fallback uses the existing `GEMINI_API_KEY`; it requires no second account or repository secret. `FFW_TRANSCRIPTION_FALLBACK_MODEL` disables fallback when blank. `FFW_GEMINI_TRANSIENT_RETRIES` and `FFW_GEMINI_RETRY_DELAY_SECONDS` control primary-model retries and delay. Successful state records retain the actual model for every chunk, including mixed-model transcripts.

### Free-tier retry caution

Each successful transcription chunk is written atomically under ignored `.ffw-work/chunk-checkpoints/`. GitHub Actions restores and saves that directory through its private cache, so a later scheduled attempt resumes at the first missing chunk. A fingerprint covers the episode GUID and audio URL, audio bytes, prompt, model pair, and chunk size; stale or corrupt checkpoints are ignored. Checkpoints are cleared after the episode publishes successfully, while extraction failures retain the completed transcription chunks. A `429 RESOURCE_EXHAUSTED` response skips further retries on that model and tries the same-key fallback at most once. Do not manually dispatch more runs after both Gemini models report quota exhaustion that day.

Never put the API key in `.env.example`, state, archive output, workflow inputs, issue text, or logs.

Since 0.5.29, each processing run also uploads `checkpoints-<run>-<attempt>`
with the existing 14-day private diagnostic retention. This covers partial
transcription and split/adaptive repair work that is absent from a full-transcript
artifact. To restore it explicitly, set `reuse_checkpoint_run_id` and the exact
`force_guid`; only that episode's original chunks and timing-repair directories
are merged. Audio/prompt/model fingerprints still decide whether a saved response
can be reused. `reuse_transcript_run_id` remains separate and requires a complete
retained transcript; use both inputs when recovering a partially repaired transcript.
Older runs have only the cache for partial chunks. Inspect checkpoint reuse events
and the resulting episode, not just a successful workflow. Recovery does not reset
the three-attempt cap or bypass manual source/timing checks. After a shared cooldown
is recorded, transcription/extraction preserve the originating provider error and
stop without a futile delayed reservation; a 503 overload is not daily quota exhaustion.

## Controlled historical backfill

Open **Actions → ManaIntel automated archive → Run workflow** and choose:

- mode: `backfill`
- batch_size: `3`
- force_guid: blank
- deploy: enabled

The job attempts all three sequentially, validates the production-only catalog, commits durable changes with `chore(ffw): publish automated episode updates`, and deploys the site. A partial episode failure remains visible in processing status and the run summary.

## Recovery

### Read the processing health report

The dated baseline is [HEALTH_REPORT.md](HEALTH_REPORT.md); its structured report and saved GitHub metadata are [state/health-baseline.json](../state/health-baseline.json). A fresh report appears in the primary and low-pick workflow job summaries and `health-<run-id>-<attempt>` artifacts (30 days). It is read-only, uses no transcription/extraction calls, and writes only temporary report files during workflows, so it does not itself create archive changes or publication churn. Reporting is non-blocking if GitHub metadata is unavailable; unknown evidence stays unknown. The baseline in Git is a dated snapshot, not a continuously rewritten dashboard.

```powershell
$env:PYTHONPATH = 'src'
python -m ffw health-report --days 14
python -m ffw health-report --days 14 --github --output-json .ffw-work/health/report.json --output-markdown .ffw-work/health/report.md
```

`--github` requires an authenticated `gh` CLI (Actions supplies its existing read-only Actions permission through `GH_TOKEN`). Collection makes at most three run-list reads and sixty job-metadata reads, prioritizing attempt-linked runs, with a ninety-second observation budget and a stop after three consecutive failed job reads. Truncation and failed reads are reported; no run logs or transcripts are fetched. Use `--workflow-evidence state/health-baseline.json --as-of <the-saved-as_of>` to reuse the saved observation payload offline. Exact regeneration also requires the same source version and journal/catalog inputs; later archive snapshots can legitimately change the backlog. The stored JSON keeps the original report inspectable without refetching mutable GitHub results.

Definitions:

- Initial, retry and forced attempts have separate denominators; skips/in-progress records are excluded from finished attempts. The window uses UTC attempt start time. The journals do not reconstruct earlier unjournaled history.
- A validated usable result is a new complete/needs-review extraction with picks, or an explicitly confirmed no-recommendations disposition, with successful validation. Preserved old output and unexplained empty results do not count. This measures processing, not independent transcription accuracy.
- Publication is verified only when the exact run attempt has observed successful persistence and a successful Pages job. Archive validation or an overall workflow conclusion alone is insufficient. A reporting workflow cannot yet certify its own future deployment.
- Current catalog/review counts are a separately dated snapshot. Machine approval is distinct from explicit human review. Legacy missing source IDs are reported as unknown rather than silently attributed.
- Model-response success and semantic timing rejection are separate counts. Terminal error categories are message-based summaries, not independent root-cause diagnoses.

The report exposes no-op/gated runs with successful Pages jobs so historical deployment churn is visible separately from processing. Since 0.5.37, a journal-only commit in the main workflow skips the Pages build, upload and deployment. Push and explicit deploy-only runs still publish after validation and artifact verification.

- Process one next eligible episode: dispatch `next` with `batch_size=1`.
- Process one source only: dispatch `next`, choose `mtg-fast-finance` or `brainstorm-brewery` in `source`, and keep `batch_size=1`.
- Process a controlled eligible batch: dispatch `backfill` with `batch_size` from 1 through 20.
- Use the bounded evening slot manually: dispatch `evening`; it retries one due failure or, if none is due, processes the newest untouched episode regardless of age. It never does both.
- Retry failed episodes only: manually dispatch `retry_failed` with a `batch_size` from 1 through 20. Cooldowns and the three-attempt cap still apply.
- Force one episode: choose any processing mode and provide its exact RSS GUID in `force_guid`; the override searches the full fetched feed and bypasses batch position limits.
- Validate locally: set `FFW_MODE=live`, then run `manaintel validate`.
- Rebuild production projections locally: set `FFW_MODE=live`, then run `manaintel render`.
- Inspect workflow health: open **Actions → ManaIntel automated archive**. The publish summary reports selector counts, episode outcomes, whether a durable commit was pushed, whether the public archive changed during processing, and the Pages upload outcome. The deployment job reports whether Pages served the artifact.

## Verify a no-op run

1. Confirm the next candidate is already terminal or there are no eligible feed records for the chosen policy.
2. Dispatch `next` with `batch_size=1` and leave `force_guid` blank.
3. In the run summary, verify `Selected: 0`, `Attempted: 0`, and `Public archive changed during processing: false`. A capacity deferral can have a selected episode and still have zero attempts.
4. Check the durable commit for the run journal. The journal can report `Durable outputs changed: true` while the public archive stays byte-identical.
5. Confirm **Decide Pages publication** reports `ready=false` and that Pages staging, upload and deployment are skipped. A changed, validated failure record from a scheduled run should report `ready=true` and deploy the current failure status even though the publish job reports the pipeline failure.

To republish an already-persisted archive after a failed upload or deployment,
dispatch `deploy_only`. It validates and publishes the current checkout without
processing an episode.

## Verify the review workbench

Run `node --test tests/test_review_ui.cjs` from the repository root. The synthetic
journeys exercise editor behavior, listening requests, and review payloads
without submitting a review. Push deployments and the saved-review workflow run
this check. For a user-facing change, also exercise the controls in Codex's
in-app browser where available. Record starting state, viewport, action and
result. Layout and native playback need their own checks.

## Verify publication fidelity

`manaintel validate` now compares catalog fields with a read-only reconstruction
from retained metadata, summaries, durable reviews and cached card resolutions.
Matching IDs/counts alone are insufficient. A `catalog_field_drift` error includes
a file and JSON field path. Inspect that field and its retained source before
rebuilding; do not guess a replacement value or clear a review gate.

Both Pages workflows also run a blocking staged check after copying the site.
For a matching checkout, verify the staged or served production catalogs with:

```powershell
python -m ffw verify-publication --site-dir _site
python -m ffw verify-publication --url https://courtjester15.github.io/ManaIntel/
```

The optional `--output-json <path>` saves a compact report. Exit codes are 0 for
matching catalogs, 1 for a mismatch/unreadable publication, and 2 for invalid
input. The public check makes three bounded JSON reads without credentials or
model calls. It checks release metadata, ignoring only the build-time value.
Compare the intended deployed commit; concurrent source/publication changes may
require resynchronizing and checking again. This verifies retained-data fidelity,
not source accuracy, browser appearance or playback.

To verify the JavaScript-free Picks pages, both source JSON feeds, and the
dataset guide against the same catalogs served by the dashboard, run
`python -m ffw.pick_exports --url https://courtjester15.github.io/ManaIntel/`.

Always read archive/report JSON as bytes with `json.loads(path.read_bytes())` or
use `path.read_text(encoding="utf-8")`. Windows locale-default reads and console
decoding caused the [November 15 false alarm](PUBLICATION_FIDELITY_2026-11-15.md).

## Human review workflow

The static site intentionally contains no repository credential. It prepares a compact payload for the authenticated review workflow:

1. Open a published machine extraction and select **Review episode**. Machine-checked complete episodes can also be reviewed; already human-reviewed episodes retain their existing review.
2. Leave valid picks on **Keep**, or choose **Exclude** or **Correct**. Add any omitted picks under **Missing picks**.
3. Choose **Approve the whole episode** only after checking all included picks. To correct a card name, printing or listening time, add an unattributed pick, or clear an unsupported entry target or speaker, choose **Limited correction — keep needs review** and include an evidence note. Choose **Prepare review payload**, inspect the published-value/result preview, then **Copy payload**.
4. Choose **Open review workflow**, select **Run workflow**, paste the payload into `review_payload`, and leave deployment enabled.
5. The workflow records the GitHub actor, rejects stale or malformed payloads, runs the test and validation suites, writes the durable file under `data/reviews/<source-id>/`, rebuilds effective projections, commits both, and deploys Pages.
6. Confirm the effective summary contains the intended picks. Whole-episode approval shows **human reviewed**; limited correction stays **needs review**, without human approval.

The editor supports mentioned-price context, explicit entry/exit targets, hold,
reasoning, caveats and optional end timestamps. Targets keep source wording,
currency and independently nullable bounds; **Clear this target** removes all
target fields. Blank pick speakers mean unknown attribution, never the show host
list. Invalid bounds/clocks and duplicate resulting identities stop before an
override is written. Editing the form clears the prepared preview and payload.

Existing effective corrections are loaded and carried forward by **Keep**. The
preview compares published values with the proposed result, including a deliberate
reversion of a saved correction. Payload schema 1.1.0 binds both the original
extraction expectation and `expected_review_revision`, a hash of the current
durable review or null. A concurrent review requires reloading and preparing
again. Legacy 1.0.0 stored reviews remain readable; legacy payloads can create a
first review but cannot overwrite a saved override. Limited corrections cannot
replace a durable human approval. The site still only prepares a payload; it
cannot authenticate or dispatch a workflow.

For local maintenance, run `manaintel apply-review --payload '<json>' --actor '<name>'`. This performs the same durable write and projection rebuild; validate before committing.

The original `summary.json` and `summary.md` are immutable machine output. Reviewed output is written to `effective.json` and `effective.md`; normal catalog and summary views prefer those effective files. Malformed or stale reviews must stop validation with a readable error. Never work around validation by editing `archive/index.json`, `archive/cards.json`, or generated Markdown directly.

## Timestamp playback and review listening

- Use **Listen to Cards to Watch** from an episode, or **Listen** on a specific pick. Episode links choose the earliest extracted pick; pick links preserve both `t=<seconds>` and `pick=<id>`.
- The summary and review pages share the same player. In review, each extracted or newly added pick can seek using the timestamp currently entered in its editor.
- Open the episode URL with `t=<seconds>` and optionally `pick=<id>` to share or verify specific context.
- If it does not seek immediately, wait for media metadata; seeking before `loadedmetadata` is not reliable.
- If autoplay is blocked, press Play once. This is expected browser behavior.
- If the enclosure host rejects seeking or byte ranges, use the displayed original episode link.
- If the enclosure URL is missing, expired, or redirected unsuccessfully, verify the current RSS entry before changing archive data.
- Do not download, commit, proxy, or mirror the podcast audio as a workaround.

## Retry one exact episode

The status view distinguishes a temporary provider outage from a capacity pause.
A capacity pause can mean either the application's configured request budget or
an observed provider refusal; inspect the explanation rather than assuming the
48-request application ceiling is the provider's quota. Remaining automatic
attempts include the three-total-attempt cap: capacity-interrupted attempts that
start processing still count. An eligible-after timestamp is a cooldown boundary,
not a scheduled start. Preserve saved progress and inspect evidence before using
an exact override; do not bypass cooldown or provider stops to consume the final
attempt immediately.

The status page shows each published failed attempt's reason, full attempt time,
and next action. Cooldown and eligibility are distinct from a queued/running job;
a later scheduled run still applies capacity and priority checks. Exhausted
attempts and quarantined/manual-intervention failures require retained-evidence
inspection before exact recovery. Saved repair progress does not itself reopen
automatic retries. The static page does not observe live workflow state.

The exact-episode backend is already available:

```bash
manaintel run --live --force-guid <rss-guid>
```

In GitHub Actions, choose a normal processing mode, enter the exact canonical GUID in `force_guid`, keep `batch_size=1`, and dispatch. Exact GUID selection searches the full fetched feed and processes only that episode, even when it is quarantined. Flash Lite is the default in `ai_model`; use the optional 3.6 model only for an explicit bounded availability test. To retry extraction without paying to transcribe again, enter the prior Actions run ID in `reuse_transcript_run_id`; the workflow downloads that run's private transcript artifact, verifies its episode GUID, and fails closed if it is missing or mismatched. Failed episode details in the static UI provide **Copy retry GUID** and **Open retry workflow** buttons. The UI intentionally contains no GitHub token and cannot dispatch an authenticated run itself.

## Retention and cost

### Availability and bounded recovery

Version 0.5.6 shares a model availability circuit across transcription, timing repair and extraction within each episode attempt. With a configured fallback, two transient primary failures or one quota response suppress further calls to that primary during the attempt. Output truncation and malformed JSON do not open the availability circuit. The next attempt starts with fresh model availability state. Optional second-listen verification preserves unresolved ambiguity if its model's circuit is open.

Each original audio chunk can be split into two halves once for truncation recovery. A transcription invocation permits at most eight actual rescue calls, including failed calls and fallback calls. Cached parent chunks and clips are reused without spending that budget. If it is exhausted, a later bounded retry resumes the saved progress. Since 0.5.7, targeted timing repairs use four shorter clips with integer-second timestamps and a per-clip clock reset. Timing repair permits two original chunks by default (three or four only for an inspected manual dispatch); its separate single-chunk transcription invocations remain bounded too. Rejected timing payloads are retained privately as `rejected-*.json.gz` alongside transcript artifacts, with sanitized numeric metrics in the attempt journal.

Timing budget exhaustion, incompatible retained transcripts and unusable replacement timing are classified `manual_intervention`, with no automatic retry date. Both normal retry selectors and the low-pick queue exclude those errors. Legacy records with the same manual-review message are also excluded even if their stored retryable flag is true. Exact-GUID dispatch remains the explicit recovery path after inspecting evidence. Do not raise the global repair limit or delete retained evidence to bypass this gate.

The October 15 inspection found that BB 667 needs four original chunks repaired: chunks 1, 3 and 4 have collapsed tails, and those tails masked missing coverage in chunk 2. The corrected detector excludes zero-length boundary tails from following-chunk coverage. Use the four-chunk manual budget only for this inspected recovery. BB 666's targeted repair of original chunk 2 succeeded in run 38841659910 and published three picks as needs_review for section-boundary uncertainty. Scheduled processing uses the responding Flash Lite model; a circuit breaker remains available for explicitly selected model/fallback pairs, but cannot ensure provider availability.

Attempt-log entries now show failed model-call counts and unavailable-model skips. Judge useful throughput by episode outcome and pick count; archive validation can succeed while persisting a failed episode record.

Raw MP3s and normalized chunks remain disposable in `.ffw-work/`. When `FFW_RETAIN_TRANSCRIPTS=true`, the pipeline writes compressed full timestamped transcripts under `.ffw-work/transcripts/`; the production workflow uploads them as private Actions artifacts with 14-day retention. Transcripts are never committed or copied to Pages. Forced episode reruns also retain the previous summary and a compact before/after comparison as private 14-day workflow artifacts, allowing the replacement to be evaluated without manual transcription diffing. A forced rerun that falls from one or more published picks to zero cannot erase the previous recommendations: the prior picks remain published, the episode returns to `needs_review`, and the rejected comparison records the publication guard. Published records retain only source metadata, timestamps, short evidence excerpts, model/version audit data, JSON, and Markdown.

A missing recommendation-section ending remains visible in section metadata but does not by itself require editorial review when all extracted picks are approved. Missing sections, empty extraction, and pick-level ambiguity still produce `needs_review`. Gemini segment timestamps are bounded to their source chunk and the count of timing corrections is retained in transcription metadata.

The production pipeline records Gemini provider/model/chunk/duration metadata when available and does not fabricate a cost estimate. OpenAI cost monitoring is irrelevant unless the dormant adapter is explicitly enabled in a future deployment.

Since 0.5.8, every new Gemini transcription requests explicit `MM:SS.mmm` strings and converts them to elapsed seconds in code. This applies to original chunks, truncation rescue, and targeted timing repair. It avoids the numeric second/MMSS ambiguity observed in the retained BB 666 rejection from run 38840331812. The published transcript/summary contract remains numeric seconds; legacy retained transcripts and old successful episode outputs are preserved. New audio requests use the new prompt fingerprint.

### Inspect an ordinary clock rejection

For a processing run on 0.5.43 or later, check the failed attempt for the
episode and model, then open that run attempt's `transcripts-<run>-<attempt>`
artifact in protected local storage. The artifact can include restored
diagnostics from prior runs. Look for `rejected-*-clock-*.json.gz` with
`kind: rejected_transcription_clock`. Match `episode_guid`, `model`, and
`metrics.chunk` to the failed attempt, and compare `metrics.fingerprint`
with a source-bound checkpoint from that attempt when available. The
filename's chunk index starts at zero. The metrics chunk number starts at one.

Inspect clock field types and formatting locally. Replay the malformed
shape offline with a sanitized fixture against the strict clock parser and
confirm that rejection creates no accepted checkpoint. Keep the raw payload
in private storage. Record only the run, model, chunk, clock shape and
remaining uncertainty in shared notes. If the artifact is missing, check
the upload job and the attempt journal for an evidence-write failure.
If the payload cannot be tied to the failed attempt, leave the clock shape
unresolved and await matching evidence through normal processing.

Clock fractions accept full decimal precision. For targeted repair only, version 0.5.10 permits a final segment that starts inside the clip to end at most three seconds past its physical duration; its end is trimmed to the measured duration. The correction is journaled and counted, and the episode stays needs_review. Earlier out-of-bounds segments, starts outside the clip, larger overruns and backward clocks remain failures.

### Review automation (0.5.13)

New attempts persist `processing.review_issues` with independent codes, evidence reasons and extraction/section/pick paths. Unknown reasons remain unresolved. A catalog-backed audible name correction clears only identity-only reasons; mixed printing, intent, timing or coverage concerns remain reviewable. Out-of-audio picks skip name inference until alignment is repaired. Source disagreement and conditional prices belong in caveats/targets only when an explicit recommendation is supported; uncertain commentary remains reviewable. Existing records are not automatically approved.

Retained transcripts now record `transcription_prompt_version` separately from the extraction `prompt_version`. Legacy transcripts with the known unchanged transcription identity remain reusable. A change to actual transcription policy must advance the transcription identity; extraction-only prompt changes must not force fresh audio calls.

Run one bounded retained-transcript pilot before expanding a recovery cohort. Compare every prior pick and printing, inspect candidate/preservation reports and remaining issue codes, and retain old publication if coverage regresses. Name-only automated verification is not independent source-accuracy evidence. Large mixed transcript windows need alignment/coverage repair; do not relax gates merely to clear the queue.

0.5.14 additionally rejects automatic replacement of known printing/foil identities during forced reprocessing. Candidate evidence/comparison is retained privately; old recommendation records and stable IDs survive the regression. Use an explicit evidence-backed correction/override for deliberate variant corrections. A bounded FF 495 pilot motivated this guard; its original records were restored while preserving a supported new boundary and unresolved timing.

### Bounded cleanup rollout (0.5.15)

Exact-GUID dispatch accepts `timing_repair_limit=incremental` to repair at most two suspect original chunks and retain progress before stopping. `review` additionally revisits all original chunks behind legacy timing corrections. When the two-chunk cap leaves additional suspects after successful repairs, the saved-progress disposition is retryable after the existing cooldown and within the existing episode-attempt cap. Existing manual-intervention records remain excluded. Repository variable `FFW_INCREMENTAL_REPAIR=true` permits this mode for future scheduled processing after pilot validation. These inspected modes do not increase the per-chunk eight-call rescue cap. A rejected quarter may subdivide into two shorter clips, at most two levels deep; successful children and the subdivision plan persist so the parent rejection is not repeated on resume. Cleanup reuses matching retained evidence whenever available; older records without retained transcripts may take a fresh pass under the same sixteen-request run cap. Overruns relative to the stated audio duration now identify the affected final original chunk. Original timing-adjustment counters remain audit history; the timing warning clears only after every original chunk has validated audio repair with no current trimming. Other review reasons stay independent. Unique exact full-quote matches (at least eight normalized words, no repeated match) may align published picks to repaired audio text. `identity_start_seconds` preserves the prior pick ID while playback uses the corrected timestamp; explicit human edits retain the established review behavior.

Every Gemini request in the main and cleanup workflows reserves capacity in `state/request-capacity.json` before transmission, including schema fallback requests and failures. Counts are per model and America/Los_Angeles date, bootstrapped from retained attempt events on rollout. Application ceiling: 48 requests/model/day; optional work stops at 32 total to reserve sixteen for primary work, and uses at most sixteen/run. These are application limits, not provider entitlements or a remaining-quota meter. Explicit daily-limit responses stop that model until the Pacific day changes; generic 429 and overload stop all writers for thirty minutes. Runner termination before Git persistence can lose reservations, so exact-once accounting is not guaranteed.

The optional-run request cap is shared across all models, including failed calls and fallback calls. For a GitHub run it spans Pacific midnight as well; switching models or entering a new quota day does not renew the run's allowance. Per-model daily limits, cooldowns and the primary-work reserve remain independent checks. Preflight estimates do not consume calls. Local invocations without a GitHub run ID retain their existing Pacific-day scope.

The existing optional workflow now has nightly opportunities at 04:17 and 05:17 UTC (00:17/01:17 EDT; 23:17/00:17 EST). Actual starts may be delayed; there is no wall-clock cutoff. Shared per-request Pacific-day accounting, primary reserve, provider cooldown and the two-episode/day cap apply at the actual execution time, including across midnight. Repository variables `FFW_CLEANUP_ENABLED=true` and `FFW_CLEANUP_ISSUES=timing,boundary` enable only pilot-validated issue cohorts. With rollout disabled, scheduled optional processing skips; manual legacy low-pick dispatch remains available. Each enabled selection targets needs-review records last processed over fourteen days ago, preferring retained evidence and then oldest processing time. It excludes failed/manual-gated records and already attempted cases; at most two episode attempts/Pacific day. A continuation is allowed after six hours only if a previous incomplete attempt saved a newly repaired original chunk, or saved a new validated clip before hitting a request budget, with three cohort attempts maximum. Unchanged failures and remaining review reasons become blocked for inspection. Cleanup commits validated outputs then dispatches the existing deploy-only Pages workflow. The successful-primary gate is replaced by per-request capacity reservation. Enable only demonstrated cohorts after bounded FF 495/537 and BB 663 pilots; expand request budgets only after useful throughput is observed.


Exact inspected pilots can be recorded in `state/reprocess-queue.json` under `inspected_pilots`, with a reason/evidence reference, `ready` status, repair mode and at most three cohort attempts. They are explicit per-GUID exceptions after evidence inspection, never a general bypass for failed/manual-gated records. FF 495 is the full review pilot; FF 537 has only one additional retained-progress publication recovery after its inspected 503 stop. Human overrides remain excluded. A coverage pilot can finish with usable needs-review picks while a review pilot finishes only when the review actually clears; these dispositions are reported separately. New validated checkpoints before a request-budget stop permit a six-hour-delayed continuation; unchanged semantic failures stop the cohort. The nightly queue keeps its two-attempt/Pacific-day cap even for inspected pilots. The shared provider cooldown applies to all of them.


A request-budget stop with proved new saved progress is an expected `deferred` cleanup disposition: the workflow can finish successfully while its attempt journal still truthfully records a failed/incomplete episode attempt. The job summary states disposition, published status/picks, saved progress and next action. A blocked semantic failure or failed archive validation still fails the workflow. Workflow success alone never establishes a usable extraction or cleared review.


October 19 rollout variables are enabled for the bounded trial. Production and Pages verification: run 39361221335; safe outside-window cleanup verification: run 39361222070. Inspect `inspected_pilots` and the cleanup disposition summary before expanding budgets. FF 495's duration discrepancy is based on its stated duration, not an independent measurement of the original audio; the pilot must preserve that uncertainty if actual audio and metadata disagree.


0.5.16 timing diagnostics: new transcripts record zero-based `timing_adjustment_chunks` so clean chunks do not need retranscription to clear another chunk's warning. Latest successful audio repairs supersede historical adjustment counts for that chunk; legacy aggregate-only evidence remains conservative. Validated repair clips may trim at most one second of final endpoint rounding without a review flag; the segment must start inside the clip and all existing bounds/content checks still pass. Material endpoint drift above one second is rejected and refined by bounded subdivision; cached legacy material trims also trigger refinement instead of perpetual reuse. Maximum-depth failures stay gated. Private checkpoints retain trim diagnostics. This does not approve existing review records or certify semantic accuracy.

Explicit historical artifact recovery requires `force_guid` and restores only that episode into the shared transcript cache. Other episodes from the historical artifact cannot overwrite newer retained progress. FF section detection accepts an explicit first-selection handoff and "move on over to" the advertised topic; existing topic/start guards remain. Quote alignment preserves additional newly extracted recommendations.

Production persistence fetches and rebases the workflow commit before pushing, with at most three push attempts. The generated `state/episode-attempts.md` is regenerated from combined durable JSON journals to avoid a cancelled-run journal race; no archive/state conflict is automatically resolved. If rebase or bounded push fails, retain artifact evidence and account for all observed calls before another live recovery.

### Missing host attribution on a published episode

Use the main workflow's manual `timing_repair_limit=hosts` only with an exact `force_guid` after inspecting retained evidence. It preserves the current publication and uses two bounded readings of the original introduction and recommendation section to recover empty host fields. It does not re-extract cards or repair timestamps. An existing retained transcript with established, clean timing is required; human-reviewed episodes are refused. Both readings must agree, with transcript-supported source quotes; unresolved attribution stays empty. Existing known hosts are never overwritten. Shared capacity stops apply before download and before each model call. Inspect the private `reprocessing` artifact and public accepted `host_attribution` evidence before any further attempt; no unchanged blind retries. Successful metadata recovery does not clear other review reasons or certify the full episode.


### Scheduled recovery priority (0.5.20)

Both scheduled triggers use the retry-aware selector. Unprocessed releases published within seven days take priority; otherwise the next eligible failed episode precedes older untouched backfill. Retries retain the six-hour cooldown, three-attempt cap, manual-intervention gates and shared request accounting. A saved-progress pause means durable transcript work can resume, not that an Actions job is currently queued or running. Split-recovery call-budget exhaustion with saved resumable clips is a local bounded pause, not provider quota exhaustion. Inspect the latest attempt and source evidence before forcing a continuation or changing any limits.

### Inspected non-speech tails and corrections without approval

A manually inspected final audio chunk may have a durable record under
`data/audio-dispositions/`. It is bound to episode GUID, source URL, SHA-256 of
all downloaded source bytes, final chunk index and measured physical duration.
A changed source, conflicting retained speech or wrong interval fails closed.
Retained/model-supplied markers are cleared and revalidated on every attempt.
This is an explicit episode-specific technical disposition, never a general
empty-transcript acceptance rule. It always leaves a source-coverage review warning.
No local VAD/Whisper dependency is added to production; compact inspected evidence
is durable and raw audio/transcripts stay private.

A limited name correction retains the original pick ID. Catalog resolution
uses the effective name, and the original name remains in the source extraction.
An episode with a saved review must be updated through the review workflow.
An exact rerun stops before audio download because a replacement extraction would
invalidate the saved review's expectation.


### Model-local cooldown and fallback

Since 0.5.39, normal transcription, extraction and adaptive repair clips can move to a distinct configured fallback when the primary is cooling down. Each actual attempt still reserves capacity and consumes the shared optional-run allowance; repair fallbacks also consume the rescue-call allowance. Preflight skips an already-cooled model without sending a request. Explicit daily quota exhaustion and shared budget stops do not authorize another model attempt. If no model is available, stop without a call; preserve an observed original provider error when alternatives are also cooling down. Malformed-clock refinement, source-bound checkpoint reuse, permanent-error stops and all publication/source-quality gates remain in force. This control-flow repair does not change the configured model defaults.

The main archive workflow sets `FFW_REPAIR_FALLBACK_MODEL` to Gemini 3.6 Flash
from 0.5.40. This setting applies to adaptive timing-repair clips. If it is empty
or matches the selected primary, the repair path uses the regular transcription
fallback when distinct. Existing validated repair checkpoints remain reusable.
Inspect the model and outcome in the per-call repair events during ordinary runs.
