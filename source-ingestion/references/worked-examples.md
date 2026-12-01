# Worked source workflows

These are synthetic adaptations of repository methods, not copies of production
records or claims that the originating systems were revalidated by this skill.

## Harbor observations plus descriptive enrichment

An observation from `harbor-tracks` gives vessel `v-07` revision `r4`, event time
09:00 and receipt time 09:02. At 09:30 a registry adds a vessel name. The position
still belongs to 09:00. If the freshness budget is five minutes at 09:30, that
position is stale even though the name lookup succeeded. An unknown event time
remains unknown rather than becoming 09:02 or 09:30.

Use `(provider, record ID, revision)` for observation replay identity. Store the
name as a separately attributed field. Preserve cooldown reservations in shared
state. If a timed-out request succeeds upstream but the response is lost, bounded
retry must not create another observation or reset first-seen. An access refusal
keeps the previous observation visibly stale; it does not return a fabricated empty
harbor. Validate the delivered API and consumer's age/state labels as well as storage.

The local [telemetry fixture](../tests/fixtures/telemetry-source.json) and
[normalization](../tests/fixtures/telemetry-normalized.json) contain a receipt,
an unknown clock and duplicate pagination records. The lineage helper checks only
the declared capture-to-normalization relationship; it does not implement a collector.

Pattern provenance: [Traffic API provider and cooldown contract](https://github.com/powerpuff-kitty/traffic-api/blob/48813ba9914f22ff6379c8ea8d8d7c8588e9c763/docs/providers.md).

## Research bulletin archive and corrected articles

A permitted bulletin export contains article `a-1` revision `1`, published in
January and captured in December. Keep January as publication time and December
as receipt time. Reprocessing the same capture preserves first-seen and the existing
revision. A corrected revision `2` can coexist with revision `1` under the accepted
history policy; deduplicating only by article ID would erase evidence.

Keep source catalogue, access/retention grant and poll state distinct. A grant's
expiry stops new collection and triggers the documented retention workflow. It
must not delete a payload still legitimately referenced by another retained record.
Stage the export, compare its source revision and hashes, then promote it. Test a
source change during export and an interruption after database commit but before
queue acknowledgment. Verify rights and live availability separately from replay.

The [bulletin source](../tests/fixtures/bulletin-source.json) and
[normalization](../tests/fixtures/bulletin-normalized.json) demonstrate separate
revisions and unknown source time. They contain no real publisher content.

Pattern provenance: [NWS archive/revision/recovery contract](https://github.com/powerpuff-kitty/nws.broker/blob/74861ca60ce52dcfbbb3346fe6206ad7dd976f88/.agentic/docs/operations/feed-archive.md).
