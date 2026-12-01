# Telemetry ingestion readiness review

## Decision

**Do not use the supplied normalized artifact to drive a current live-position display.** It changes a measurement time to the processing/enrichment time and carries no position fields. The capture also provides no evidence of a current observation: `v-07` was measured 325 days before the declared processing time, while `v-08` has an explicitly unknown measurement time. The batch is declared `partial`, so it cannot establish complete coverage. These conclusions concern the supplied files, not an observed production service. [Source capture](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-source.json); [normalized output](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-normalized.json).

The capture is useful as retained evidence and as a regression fixture. After correcting the normalization and establishing the coordinate contract, its observations could potentially support a visibly historical or last-known-position view. Neither observation can be represented as demonstrably current on this evidence. A successful lineage check after correction would still not establish live readiness.

## Accepted scope and evidence boundary

The authorized operation was an offline review of the supplied telemetry capture and normalized output, using the explicit source-ingestion skill. I read that skill, its local method, examples, record template, checker documentation and checker source, and the task input files. I did not read other trial directories or the skill's test fixtures, tests, author observations, or expected answers. The bulletin files in the input directory are a different dataset; no bulletin helper run or bulletin result is used to establish telemetry readiness.

No live service was called, no production mutation was performed, and neither an input file nor a canonical skill file was edited. This report, `prompt.txt`, and the raw helper output in `checks.txt` are the review deliverables.

The supplied source is a local review export declaring provider `harbor-tracks`, capture time `2026-12-01T09:02:00Z`, and state `partial`. No endpoint, original network response, provider contract, adapter implementation, storage implementation, consumer implementation, acquisition grant, or transformation revision is provided. Its declarations can be checked for internal consistency; they cannot be independently authenticated as a faithful remote capture here. The skill's helper explicitly operates on this limited review format. [Source capture](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-source.json); [checker contract](sandbox:/workspace/scratch/272a711f8ecb/ai-skills/source-ingestion/references/checker.md).

## Findings and consequences

### 1. The normalization changes the meaning of the observation clock

For source-qualified observation `(harbor-tracks, v-07, r4)`, the capture declares `event_time: 2026-01-10T09:00:00Z`. Its normalized counterpart declares `event_time: 2026-12-01T09:30:00Z`, equal to both the batch's `processed_at` and that record's `enriched_at`. The source receipt time remains `2026-12-01T09:02:00Z`. This is a concrete mismatch, not a timezone representation difference. The files show equality with the processing/enrichment timestamps; without adapter code they do not prove which code path caused the replacement. [Source capture](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-source.json), `observations[0]` and `observations[2]`; [normalized output](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-normalized.json), `records[0]`.

At declared receipt, that measurement was **325 days and 2 minutes old**. At declared processing, it was **325 days and 30 minutes old**. A consumer calculating age from the normalized `event_time` would instead calculate age zero at processing. These ages are arithmetic over the supplied UTC instants, independent of the actual wall-clock time when this review ran. Refreshing descriptive information cannot create a new position measurement. The exact product freshness threshold has not been supplied and must not be inferred from the skill's illustrative examples. [Clock-preservation method](sandbox:/workspace/scratch/272a711f8ecb/ai-skills/source-ingestion/references/method.md).

**Required change:** preserve `2026-01-10T09:00:00Z` for `v-07/r4`; retain receipt, processing and enrichment as independent clocks. Do not repair the capture by assuming January is a typo. If an authoritative provider correction exists, it needs separate evidence and the project's correction/revision policy.

### 2. The normalized artifact contains no positions

The source observations contain `position: [12.5, 53.1]` for `v-07` and `position: [12.6, 53.2]` for `v-08`. The normalized records contain only source identity, record identity, revision and clock fields. They contain neither coordinates nor a declared reference to another position-bearing artifact. Consequently, this normalized file cannot independently provide marker locations. A separate join might exist in an actual system, but none is supplied or verified. The helper does not validate additional value fields and would not detect omitted coordinates. [Source capture](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-source.json); [normalized output](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-normalized.json); [checker scope](sandbox:/workspace/scratch/272a711f8ecb/ai-skills/source-ingestion/references/checker.md).

**Required change:** define and implement the position mapping or an explicit source-qualified join contract. Establish axis order, coordinate reference system, units, validity rules, null handling, and observation-level provenance from an authoritative project/provider contract. The numeric pairs alone do not establish that order or system. Add value-mapping verification; copying an unverified array into a conveniently named latitude/longitude field would not resolve the missing semantics.

### 3. Unknown time is preserved, but does not support a live claim

For `(harbor-tracks, v-08, r1)`, `event_time` is null in both files. This is correct preservation of the supplied unknown clock. Its December capture and enrichment timestamps do not establish when the position was measured. [Source capture](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-source.json), `observations[1]`; [normalized output](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-normalized.json), `records[1]`.

**Required change:** keep the null; introduce an explicit consumer policy for unknown-age positions. A historical view could label it “measurement time unknown,” or the product could exclude it from the current-position layer. Neither receipt nor enrichment should be substituted as a measurement time.

### 4. Partial coverage is preserved, but its downstream treatment is unverified

Both files declare `partial`. This is internally consistent and does not indicate a complete fleet snapshot. The files give no total expected count, pagination cursor, reason for partialness, acquisition window, or checkpoint. Thus the missing coverage and cause cannot be quantified from this evidence. [Source capture](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-source.json); [normalized output](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-normalized.json).

**Required change:** propagate the partial state into the delivered API and display. Absence from this batch must not be interpreted as a vessel's deletion or as an empty harbor. Preserve separately identified last-good observations with their original clocks and visible ages. Where available, record the partial reason and resumable coverage boundary; distinguish partial, valid empty, unavailable and restricted results.

### 5. Capture binding and identity reconciliation are consistent

The normalized `source_sha256` equals the SHA-256 of the exact 597-byte telemetry source file. There are three captured rows, including two identical copies of `v-07/r4`, and two unique source-qualified identity/revision tuples. The two normalized records preserve those tuples exactly; one identical pagination duplicate has been collapsed. Their receipt timestamps match the declared capture, processing follows capture, and the source state is retained. The helper reports only the event-time mismatch. These are useful positive findings, but neither a matching hash nor count reconciliation makes an incorrect timestamp or missing value mapping acceptable. [Raw check result](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/checks.txt); [source capture](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-source.json); [normalized output](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-normalized.json).

## Minimum target contract

| Field or state | Source meaning | Required treatment |
| --- | --- | --- |
| Provider, ID, revision | `harbor-tracks` plus `v-07/r4` or `v-08/r1` | Preserve the source-qualified tuple; deduplicate identical copies and resolve conflicting content explicitly. |
| Measurement time | January timestamp for `v-07`; unknown for `v-08` | Preserve the source instant or null. Use the measurement clock for position freshness. |
| Capture/receipt | Declared December capture time | Preserve separately; it records acquisition, not position age. |
| Processing | Declared normalization time | Preserve separately; replay must not refresh the observation. |
| Enrichment | Declared enrichment time | Keep separate and attribute any enriched fields to their actual source. The file alone does not establish that enrichment occurred. |
| Position | Numeric arrays in the capture | Retain through a documented, verified mapping or explicit join; resolve coordinate semantics before display. |
| Source state | `partial` | Carry into consumers; preserve last-good records and do not infer deletions from absence. |
| First seen | Not supplied | Preserve at the actual persistence boundary once defined; do not reset on replay. |
| Transform identity | Not supplied | Record adapter/config/mapping revision or digest and bind it to input and output artifacts. |

The first seven rows derive from the two telemetry files; the final two identify missing implementation evidence required to make reprocessing and provenance reproducible. [Source capture](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-source.json); [normalized output](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-normalized.json); [ingestion method](sandbox:/workspace/scratch/272a711f8ecb/ai-skills/source-ingestion/references/method.md).

## Verification performed

The helper was inspected and executed locally with Python 3.12.14 on Linux x86_64. Its combined output was redirected unchanged into `checks.txt`:

```bash
python3 /workspace/scratch/272a711f8ecb/ai-skills/source-ingestion/scripts/check_lineage.py /workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-source.json /workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/input/telemetry-normalized.json > /workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/checks.txt 2>&1
```

**Observed exit code: 1. Status: `conflict`. Failure: `event time changed or unknown clock was fabricated`.** The specific fault is the changed known clock for `v-07`; the `v-08` null was not fabricated. [Raw helper output](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/source-ingestion/checks.txt).

| Item | Exact SHA-256 |
| --- | --- |
| `input/telemetry-source.json` | `a36a81640152c3aab293fc1d5861193ab26b802f5e9e8c8b3189143c47740771` |
| `input/telemetry-normalized.json` | `b953b5a8fbea0525d9484aae526517096c6ac4c51a44929a9f16e4eb5cdddfe4` |
| Skill helper `scripts/check_lineage.py` | `70cb742004f50fc514d028cd5f181c8f9666fbba61950c33d16aa64c711e67f4` |
| Skill `SKILL.md` | `d453d7eb9d2c0a9730dc1dec16ec8cab0f4b4abf834c95234b95e3918f5942cc` |

The first two hashes are also retained in the helper result. The latter two identify the local skill/checker bytes used for this review; they are not the missing telemetry adapter or transformation revision. Independent local inspection calculated the two observation ages, confirmed the identical duplicate, and enumerated the normalized fields. [Helper implementation](sandbox:/workspace/scratch/272a711f8ecb/ai-skills/source-ingestion/scripts/check_lineage.py); [applied skill](sandbox:/workspace/scratch/272a711f8ecb/ai-skills/source-ingestion/SKILL.md).

| Evidence layer | What was actually established | What remains unestablished |
| --- | --- | --- |
| Supplied capture/normalization pair | Exact capture hash, counts, identity/revision correspondence, declared partial state, preserved receipt/null, and one changed event time | Authenticity of remote capture or completeness of provider coverage |
| Position mapping | Source arrays exist; normalized position fields are absent | Axis order, CRS, units, valid ranges, mapping fidelity and consumer joins |
| Transformation/replay | One delivered input/output pair was compared | Actual adapter behavior, deterministic regeneration, correction history, first-seen preservation and transformation revision |
| Storage/recovery | No storage evidence supplied or tested | Idempotent writes, transaction/checkpoint ordering, crash/acknowledgment recovery, leases and restart behavior |
| Live acquisition | Not exercised, as required by scope | Endpoint access, provider availability, paging completion, quota/cooldown behavior, current data or rights |
| Display/API integration | No consumer supplied or exercised | Freshness calculation, stale/unknown labels, partial-state presentation, last-good retention or deletion behavior |

No record was changed or rejected by a running ingestion system during this review. The count reconciliation is **3 captured rows → 2 unique revisions → 2 normalized records**. One of those two records has a clock conflict; both lack positions in this output; neither supplies evidence of a current measurement. Quarantining the conflicting output before promotion is a recommendation, not an action already taken.

## Required follow-up, in order

1. **Stop this artifact from being promoted as current position data.** Retain the immutable capture and conflicting normalization for diagnosis. If already consumed, identify and correct the affected derived records through the existing rollback/correction process; that production condition is unknown here.
2. **Repair the actual normalizer and regenerate from the unchanged capture.** Restore the original measurement time, retain unknown time, preserve source-qualified identities/revisions, and implement the verified position contract. Bind the regenerated output to the exact capture and transformation revision. No January-to-December source correction is supported by this evidence.
3. **Implement and verify the consumer's freshness and coverage policy.** Specify the freshness budget and permitted source-clock skew. Calculate age from measurement time, label historical/unknown data clearly, carry the partial state, and preserve last-good records without rejuvenating their clocks. Obtain genuinely recent measurement evidence before claiming any observation is live.
4. **Run targeted regressions against the real transformation and consumer.** Cover this old-measurement/new-enrichment case, null event time, identical pagination duplicates, conflicting same-ID/revision content, coordinate mapping, and partial batches preserving unaffected records. Rerun the lineage helper, while treating its pass as one bounded check. These tests were not run because no adapter or consumer was supplied.
5. **Before operational readiness, verify the missing boundaries.** With the actual storage code, exercise repeat delivery and interruption around commit/checkpoint acknowledgment, preserving first-seen and revision history. Under separately available authorized live access, reconcile a bounded provider capture and the delivered display/API, and verify acquisition/retention terms, paging, quotas, retry and recovery policy. None of those claims can be closed by the current files.

The next bounded offline step is to supply the telemetry adapter, position schema and freshness/display contract. That would permit a concrete implementation review and regression checks. On the evidence currently available, the delivered normalization is unusable as a live-position feed and requires both a clock correction and a position-data contract before further readiness assessment.
