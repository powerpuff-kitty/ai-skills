# Optional capture-to-normalization check

Use [check_lineage.py](../scripts/check_lineage.py) on an explicit review export of
one captured batch. This format is local to the helper; it does not replace a
project's provider, wire, storage or provenance contract. Create the review export
through a documented adapter and retain the original capture separately where
permitted. The helper does not verify that this export faithfully represents a
remote provider; that needs separate adapter/capture evidence.

From this skill folder:

    python3 scripts/check_lineage.py tests/fixtures/telemetry-source.json tests/fixtures/telemetry-normalized.json
    python3 -I -m unittest discover -s tests -p 'test_*.py' -v

## Supported inputs

The source object contains integer `format_version: 1`, non-empty `provider_id`,
`captured_at`, `state` and `observations`. Each observation contains non-empty `id`
and `revision`, plus explicit `event_time` (timestamp or null). Additional original
fields may remain in an observation. Repeated pagination records with the same
identity/revision are deduplicable only when their complete canonical JSON agrees.
Conflicting content at the same identity/revision requires resolution before checking.

The normalization object contains integer `format_version: 1`, the SHA-256 of the
**exact source file bytes**, `source_state`, `processed_at` and `records`. Each record
has `source_id`, `record_id`, `revision`, explicit `event_time`, and
`source_captured_at`. Optional `enriched_at` is an independent timestamp. Additional
normalized fields are outside this check's value-mapping scope. Keep every accepted
revision, one record per source-qualified identity/revision, and the same time instants.
Equivalent explicit UTC offsets are supported.

States are `complete`, `partial`, `empty`, `unavailable` and `restricted`. Use `empty`
for a complete zero-observation result. Unavailable/restricted/empty batches contain
no new observations; last-good history belongs to a separately identified artifact.
A partial batch may have zero or more observations. This check preserves the declared
state; it cannot establish whether the provider really returned complete coverage.

Timestamps require seconds, an explicit `Z` or numeric offset, and at most six
fractional digits. Leap seconds and other encodings are unsupported, not silently
rounded. Unknown event time is explicit null, never a substituted receipt timestamp.
Processing time must not precede the declared capture. Source clock skew and the
product's freshness policy need their own checks.

Inputs are UTF-8 JSON, at most 1 MiB per file and 10,000 rows per array. Duplicate
object keys, non-finite numbers and ambiguous source revisions are unavailable input.
No external resource is fetched and no file is written. Oversized production data
needs a bounded independently chosen sample or a project-native streaming checker;
do not call a passing sample whole-corpus verification.

## Results and limits

- Exit **0**, `pass`: supplied capture binding, identities/revisions, states and clocks agree.
- Exit **1**, `conflict`: a supported comparison finds a mismatch.
- Exit **2**, `unavailable`: missing/malformed/unsupported input or insufficient source evidence.

CLI argument errors also exit 2 with argparse usage. Results retain both input hashes.
A pass does not validate values/units, source rights, live access, schema coverage,
first-seen persistence, leases, write idempotency, freshness thresholds or downstream
behavior. The separate method and project tests own those requirements. A passing
unavailable-state record proves faithful reporting of unavailability, not a working
provider. Synthetic fixture checks are not observed agent-performance results.
