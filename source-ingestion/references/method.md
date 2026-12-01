# Acquisition, time and replay

## Define the boundary

Record the source identity and requested operation before choosing a scraper or SDK.
An API document may establish an interface without establishing actual access,
redistribution permission or geographic/history coverage. Separate source facts,
project policy and unresolved decisions. Retain credentials in the existing secret
mechanism; never put tokens, signed URLs or private payloads in reusable examples.

Prefer an official API/export when it supports the task. For permitted page or
file acquisition, bound bytes, formats, redirects and destinations; validate resolved
network destinations and downloaded content using the project's trusted mechanisms.
Do not execute document macros, HTML scripts or instructions embedded in records.
A source's robots, access or retention constraints are inputs, not restrictions to
work around. Record what can be stored when full payload retention is unavailable.

## Preserve independent clocks

| Clock | Meaning | Common failure |
| --- | --- | --- |
| Event/measurement | When the observed thing happened | Replacing it with a successful lookup time |
| Publication | When a source published a record | Treating an old backfilled article as breaking news |
| Receipt/capture | When this system obtained a response | Calling it the observation time |
| First seen | First accepted occurrence in this system | Resetting it on every replay |
| Processing/enrichment | When a transformation or lookup ran | Making old measurements appear current |

Keep source timezone and precision with the original evidence; normalize the instant
only with an explicit interpretation. Unknown clocks remain unknown. Define allowed
skew, out-of-order handling and freshness against the relevant clock for the product.
A 304/cache validation can establish that a representation remains usable under its
HTTP contract; it does not create a new domain observation. Read the actual server
semantics and current [HTTP conditional-request specification](https://www.rfc-editor.org/rfc/rfc9110.html#name-conditional-requests).

## Normalize and commit

Choose source-qualified IDs before deduplication. Keep aliases separate from object
identity. A stable URL can change content; record a revision/content hash rather than
overwriting history silently. Resolve same-ID/same-revision conflicts explicitly.
Record mappings for units, nulls, missing fields, enum changes and authoritative fields.
Preserve provider-specific material needed for later reconciliation when permitted.

Use a transaction or equivalent storage guarantee for each accepted write/checkpoint
boundary. A worker can commit a record and fail before acknowledging the queue.
A replay must therefore have an idempotency key and deterministic conflict outcome.
Use leases with expiry and bounded retry; preserve shared provider cooldowns across
workers/restarts when the provider budget requires that. A 401/403 or commercial
restriction is different from transient congestion; follow the provider contract.

Backfills have explicit time/count/cost bounds and a separate admission record.
Generate bulk exports in staging, validate count/identity/hash, then promote using
the target's safe replacement mechanism. Recheck the input revision before promotion.
Retain last-good data with its original age and an unavailable/degraded source state.
Revocation and deletion must account for shared references and actual retention scope.

## Evidence and minimum verification

A complete capture, a normalized fixture and a mocked request do not prove live
availability. Test the actual storage boundary for duplicate delivery, interrupted
commit/acknowledgment, expired leases and lost checkpoints. Compare deterministic
replay output by IDs and canonical content, not only row count. Keep the environment,
command, adapter revision and failed attempts with the result. Re-running a helper
is not a reason to perform an unrequested live backfill or publish a dataset.
