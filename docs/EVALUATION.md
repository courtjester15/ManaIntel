# Representative quality evaluation

R2 first batch, October 16, 2026. These offline checks exercise known failure shapes, not model accuracy. All new spoken examples and card labels are invented minimal cases; no private transcript excerpts or audio are committed.

Run with `PYTHONPATH=src python -m unittest discover -s tests -v` (set the environment variable using your shell).

| Risk / incident lesson | Executable evidence | What it establishes |
| --- | --- | --- |
| FF 494 weak or incomplete section evidence | `test_representative_evaluation.py`: both shows without an explicit ending; `test_production.py`: FF 532 late agenda | Locating a section does not silently remove boundary uncertainty. These are analogous cases, not a source replay of FF 494. |
| BB 666/667 separated recommendation segments | `test_representative_evaluation.py`: early Breaking Bulk and late Pick of the Week with intervening discussion | Both recommendation windows survive selection; absent ending remains reviewable. Does not prove every spoken pick was transcribed. |
| Missing recommendation content despite plausible clocks | `test_representative_evaluation.py`: full text has a pick missing from timed segments; `test_520_regressions.py` | Timing can pass while content coverage fails. Evidence remains unchanged; adding the missing timed text clears the signal. |
| BB 666/667 bad clocks and repair failures | `test_transcript_timing.py`; `test_reliability.py`: explicit clock schema, repair bounds, retained rejected payloads, incremental repair reuse | Compressed, clamped and missing chunk coverage is detected; repair evidence is retained and published results survive later failures. |
| Ambiguous card names | `test_production.py`: targeted second listen requires catalog verification; `test_reliability.py`: unavailable verification preserves ambiguity | An unavailable check cannot automatically approve an uncertain name. Catalog spelling alone does not prove audio identity. |

## Limits and next action

Structural checks (JSON/schema/archive validation) and these semantic guard checks are distinct from independent source accuracy. This inventory is not a passing percentage for Gemini or a claim of representative statistical coverage. It does not establish that an entire episode is complete, or that names, attribution and quotations match audio.

R2 remains in progress. Next: add a small independently checked expected-pick inventory for both shows, using only suitable sanitized evidence and explicit unknowns. Compare candidate extraction against that inventory before changing model/prompt defaults under R4. Do not generate inference calls simply to fill an evaluation sample. R3 can proceed independently while evidence is collected.

## Review automation regression batch (0.5.13)

`tests/test_review_issues.py` adds twelve tests: mixed identity/printing/intent/scope/timing reasons cannot be cleared by name confirmation; identity-only correction retains original reason; unknown prose abstains; boundary reasons survive; out-of-audio/out-of-section picks receive independent issues; explicit recommendations may retain source caveats; casual advertised-topic handoff needs supporting terms and cannot cut off another pick; wrong audio indices make no inference request. `test_reliability.py` checks extraction prompt changes do not invalidate unchanged transcription evidence.

Offline replay of the five previously inspected retained snapshots changes FF 495 from an unbounded 638–1839 section to an advertised-topic-bounded 638–1406 section. FF 494, FF 510, BB 666 and BB 721 retain their warnings. This is boundary behavior evidence, not proof of transcript accuracy; FF 495's saved transcript contains interleaved material and its timing concerns remain unresolved.

0.5.14 preservation cases cover lost/simplified printing, lost known foil state, case-only equivalence, candidate multiplicity, unknown-to-specific printing, and end-to-end forced rerun preservation of exact records/IDs. FF 495's live retained-transcript pilot exposed this gap; its old records were restored, with candidate evidence kept in the private comparison artifact. Timing remains unresolved and no human/source accuracy approval was manufactured.

## October 23: scoped expected-pick inventory

`tests/fixtures/evaluation_inventory.json` records seven expected picks: four from FF537's cards-to-watch discussion and three from BB667's late Pick of the Week. An agent inspected retained transcript discussion separately from candidate summaries, then wrote sanitized paraphrases, explicit field expectations, navigation windows and private-snapshot hashes. No private transcript excerpts or model response payloads are added. Explicit aliases preserve the known raw Ojer spelling and Fire Crystal naming variation without general fuzzy matching.

This is **transcript-checked evidence, not independently verified audio ground truth**. Source transcripts remain model output. All per-pick voice attribution, exact audio alignment and full-episode completeness are unscored; BB667's earlier Breaking Bulk is outside this case. FF537's two-reading audio recovery remains separate model-derived evidence, not a gold host label. R2's independent source-accuracy gate remains open.

Run the read-only comparison from the repository root:

```powershell
python tools/evaluate_picks.py
python tools/evaluate_picks.py --case bb667-pick-of-the-week --candidate path/to/candidate-summary.json
```

The command emits JSON and exits 1 for findings, 0 when the scoped assertions match, and 2 for invalid input. A zero exit is not whole-episode approval. Candidates must match the case's episode GUID. Missing picks and ambiguous multiplicity are findings; the tool never chooses a convenient duplicate. Unlisted fields and additional recommendations are unscored rather than counted as correct or incorrect. Comparison does not mutate archive data, overrides or review states.

Initial production comparison (October 23): FF537 matches 19 scoped assertions. BB667 has two findings across 12 assertions: Fire Crystal's 2.50-to-5 historical price movement is stored as an entry target, and its explicit full-art preference is absent from printing. These are retained-transcript findings, not audio-certified corrections; publication remains unchanged. The comparison intentionally exits 1 on this baseline. Unit tests exercise omissions despite unchanged pick count, lost variant details, historical-price confusion, bad clocks, duplicate ambiguity, wrong-episode rejection and explicit unknowns. Tests do not require the production baseline to be clean.

Next: verify the two BB667 findings against source audio before a durable correction; extend independent checks to both shows before comparing model/prompt defaults. Do not spend inference calls merely to fill the sample.

October 31 follow-up: the retained BB667 snapshot still matches the recorded hash;
both findings were reproduced. A [prepared review packet](BB667_REVIEW.md) now
records exact before/after fields and the source listening window. A local
unapplied candidate passes the 12 scoped assertions while preserving all three
recommendation identities and other fields. Independent audio listening is not
available in this session, so publication and review states remain unchanged.

November 1 audio follow-up: a separate local Whisper small.en reading of BB667
source seconds3680-3750 corroborated the historical-price interpretation and
full-art preference. A durable correction without approval now changes only
printing and entry_target; original extraction and all pick IDs are preserved.
The corrected pick/episode remain needs_review and are not human reviewed.
The inventory points to the effective summary: all12 scoped BB assertions pass,
as do FF537's19. This does not establish independent human gold labels, host
accuracy or full-episode coverage. See BB667_REVIEW.md for method and limits.


November 6 price/hold batch: added ff538-prices-and-hold, covering two
recommendations and 14 assertions. Inspected retained discussion separates past
150/100/120 prices from current circa 95, proposed sub-100 entry, 200 exit and a
six-to-twelve-month horizon; the other recommendation explicitly endorses a
five-dollar entry. Sanitized expectations preserve the raw transcript name as an
alias, without certifying catalog identity. Existing independent local ASR clips
corroborate selected current-price/name and five-dollar-entry discussion; they do
not cover the entry/exit/hold sentence at 1527-1538 seconds. The case therefore
remains transcript-checked, with partial ASR scope and hashes recorded separately.
No new source-audio or model calls were made for this evaluation. All three cases
pass 45 scoped assertions. A regression mutation removes the hold and substitutes
a historical price into entry, producing two separate findings. Next R2 step:
independently check the uncovered price/hold sentence and broaden the sample
before changing extraction defaults. No approval or accuracy claim.


## November 13: before/after regression comparison

The read-only evaluator can compare a candidate against a saved baseline using
the same inventory and evidence limits:

```powershell
python tools/evaluate_picks.py --case bb667-pick-of-the-week --baseline before.json --candidate after.json
python tools/evaluate_picks.py --baseline-archive path/to/baseline/archive --archive path/to/candidate/archive
```

Each result includes baseline and candidate findings, newly regressed assertions,
resolved assertions and assertions still unresolved. Field checks for a missing or
ambiguous pick are **blocked**, never treated as fixed. `expected_assertions`
keeps the full scoped denominator visible; `checked_assertions` excludes blocked
checks. The assertion ledger distinguishes passed, failed and blocked checks.
Changes are compared by explicit card, rule and expectation, rather than finding
counts, so fixing a printing while breaking a clock reports both changes.

Exit status remains 1 whenever the candidate has findings, including unchanged
baseline findings; 0 means the scoped candidate checks pass, and 2 means invalid
input. A baseline with the wrong episode is rejected. Both inputs are read-only.
This does not score additional picks, unlisted fields, whole-episode completeness
or independent source accuracy. Run archive/schema validation separately.

All three current cases compared against themselves pass 45 scoped assertions
with zero changes. Regression tests cover a vanished pick with a known bad
printing, a printing/clock tradeoff, CLI exit status and wrong-episode rejection.
This provides the offline comparison mechanism for R4; R2's independent source
verification and any model/prompt change remain outstanding. No runtime version
bump is needed for this developer-tool change.


## November 26 bounded source audit

Four source windows were decoded and read separately with faster-whisper
small.en. The inventory records clip bounds and decoded PCM and transcript
hashes for scored windows. The source readings are machine evidence.

- **Fast Finance 538, 1495-1590 seconds.** The source corroborates a sub-$100
  entry, a $200 exit thesis, and a six-to-twelve-month horizon. The Japanese
  Silver Scroll foil context and publisher checklist identify Akroma's Will.
  The correction fixes the name and clears attribution on that pick.
  Its prices were already correctly recorded. [Wizards card checklist](https://media.wizards.com/2026/downloads/card-sets/SOS_Cardlist_04172026.pdf)
- **Fast Finance 539, 890-1380 seconds.** Sensei's Divining Top and Esper
  Sentinel have separate price discussions at roughly 15:20 and 15:35. The
  unopened Odds and Ends deck is explicitly endorsed around $170-$173 as an
  alternative to acquiring those singles. The previous comparison treated that
  sealed-product recommendation as unconfirmed. The correction adds the deck
  and separates the single-card starts. [Wizards decklist](https://magic.wizards.com/en/news/announcements/secret-lair-commander-deck-odds-and-ends-decklist)
- **Brainstorm Brewery 678, 3040 seconds to the enclosure end.** The Ulamog
  handoff starts at about 50:45. The source decodes to 3252.192 seconds total,
  consistent with the feed duration. The previous 3253-second start was
  unplayable. Two other late picks still need source checks.
- **Brainstorm Brewery 651, 1510-1750 seconds.** This window contains card
  mechanics and artwork discussion. The limited sample leaves the zero-pick
  episode in needs_review.

The runner completed the four source readings before cancellation. Its artifact
was copied to protected local scratch and deleted from the public GitHub
repository. The temporary Actions entry was removed. The independent mode can
run from a local checkout with ffmpeg and faster-whisper using
python tools/quality_comparison.py --phase independent. Windows Application
Control blocked a subsequent local ASR import for the extra BB678 window.
No Gemini requests or episode-processing retries were made.

All 63 scoped assertions pass. The source corrections preserve existing
pick IDs and original extraction files. No full-episode approval was added.

The new FF539 cases also rescore the four retained November 24 candidates without
fresh inference. Across 14 assertions, Lite baseline was 1 passed, 4 failed and
9 blocked; Lite candidate 2, 4 and 8; alternative Flash baseline 10, 1 and 3;
alternative Flash candidate 11, 3 and 0. The latter recognizes both the deck and
the final card, but misses the three scoped listening-start windows. On FF538,
Lite retains the name error while alternative Flash has strict string and
currency differences alongside matching numeric bounds. These raw-response
comparisons support further investigation and leave production defaults in place.

## December 1 extraction replay and listening-start cases

Run the retained extraction experiment from a directory containing its
`journal.json` and `extract-*.json` responses. It uses the inventory and
published archive in this checkout by default. Supply `--archive` and
`--inventory` to replay against a different complete snapshot.

```powershell
python tools/replay_evaluation.py .tmp/quality-batch/extraction
python tools/replay_evaluation.py .tmp/quality-batch/extraction --variant gemini-3.6-flash/candidate --format json
python tools/replay_evaluation.py .tmp/quality-batch/extraction --case ff539-final-pick-source-check --case ff539-odds-and-ends-source-check
```

The Markdown report shows each model/policy's coverage, the full assertion
denominator and the subset of cases scored by every selected variant. JSON also
includes per-case findings, changes relative to the published summary, and
response hashes. An unrun case, a stopped request and a logged response with
no retained file are distinct outcomes. A missing or duplicate recommendation
in an available response fails its presence check and blocks its dependent
checks. The replay checks response GUIDs and journal pick counts. It exits 0
when all selected checks pass, 1 when any fail or coverage is incomplete,
and 2 on invalid input. The tool reads local files and makes no provider calls.

On the retained November 24 extraction run, FF539 was the only episode with
both policies on both models. Across its 14 common assertions, Flash Lite
passed 1 under the baseline policy and 2 under the candidate policy. Flash
passed 10 and 11, respectively. Both Lite variants omitted the final
recommendation. The Flash candidate included it and the published sealed-deck
recommendation but still missed all three listening windows in the Odds and
Ends case. The two candidate policies covered five cases each, with 34/60
and 45/60 assertions passed. These are raw responses. Normalization, durable
corrections and the difference in coverage limit comparisons with publication.
[Retained extraction run](https://github.com/courtjester15/ManaIntel/actions/runs/45542633716)

The inventory also reuses November 24's independent local ASR and separate
short-clip transcription for FF504 (Narset's Reversal and Avatar Kyoshi),
FF507 (Sol Ring), and BB678 (Witty Roastmaster and Bringer of the Last Gift).
The five approximate handoff windows reproduce five clock failures on
the original summaries and pass on the effective summaries. The inventory
now covers nine cases and 73 scoped assertions. Raw transcripts stay in
retained local evidence. BB678's two unresolved late clocks, voice attribution
and whole-episode completeness remain outside these cases.
[Source-check scope](QUALITY_BATCH_2026-11-24.md)

## December 3 BB653 identity check

The retained BB653 transcript at 16:36-17:18 describes a white uncommon from
Portal Three Kingdoms with an Eighth Edition reprint using the same art. Its
phonetic name and the publisher's reprint history identify Peach Garden Oath.
The two catalog entries share an illustration ID. The name-only durable
correction preserves the pick ID, listening link, printing description and
original summary. BB653 stays in review. The scoped case checks the name and
the discussed set. Direct source-audio verification, clocks, attribution and
the rest of the episode remain open. [Wizards reprint history](https://magic.wizards.com/en/news/making-magic/good-core-2003-07-07)
[Portal Three Kingdoms card](https://scryfall.com/card/ptk/15/peach-garden-oath)
[Eighth Edition card](https://scryfall.com/card/8ed/34/peach-garden-oath)

## Run one independent source window

With ffmpeg and faster-whisper available on the local analysis machine, target
one archived episode and one source-audio window. The final two arguments are
start and duration in whole seconds. For example, the following reads BB678
from 45:00 through 50:40 for the two unresolved late picks.

```powershell
python tools/quality_comparison.py --phase independent --clip brainstorm-brewery 678 2700 340
```

The default output is isolated by source, episode and window under
`.ffw-work/quality-independent/`. The output includes a private machine
transcript, a clip and a PCM hash. Keep these in local scratch. Omitting
`--clip` runs the existing set of independent audit windows. This path uses
a local model and neither calls Gemini nor changes the archive.
