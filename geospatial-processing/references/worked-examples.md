# Worked spatial workflows

Both examples use invented controls and named synthetic local frames. They model
repository failure modes without distributing private source data or pretending
that synthetic points validate real Belgian or global coordinate transformations.

## Regional terrain assembled into a local scene

Two regional rasters have different vintages and measured coverage. Preserve their
source identities and actual vertical references. For each requested sample, retain
its contributing source, sampling method, original height and derived scene height.
A shared local origin can make display coordinates compact. It does not resolve an
unknown datum in an older building dataset.

Suppose accepted withheld controls in `site-local-v1` are `(10,20,3)` and
`(40,50,5)`, with per-axis tolerance 0.1 m. A declared nodata sample remains null.
A candidate `(10.02,19.98,3.01)` passes that control comparison; `(10,20,33)` fails
height. Filling the declared hole with `(0,0,0)` fails even if the scene looks smooth.
Use the [terrain controls](../tests/fixtures/terrain-controls.json) and
[candidate](../tests/fixtures/terrain-candidate.json) for the offline check.
These points test a local-frame result, not an EPSG conversion.

Pattern provenance: [Urbelga source/terrain contract](https://github.com/powerpuff-kitty/urbelga/blob/34134c175795a637f2db05850e515f1e9fe86d62/docs/DATA_SOURCES.md)
and [world/local registration contract](https://github.com/powerpuff-kitty/urbelga/blob/34134c175795a637f2db05850e515f1e9fe86d62/docs/REALITY_CONTEXT.md).

## Route observations crossing a tile boundary

A transport layer displays positions in a target local metric frame and clips them
into two adjacent tiles. Define ownership of the boundary, retain source-qualified
vehicle IDs and source clocks, and verify that clipping neither duplicates nor drops
objects. Keep predicted movement separate from reported observations. A map refresh
must not create a new measured position or imply complete fleet coverage.

The [route controls](../tests/fixtures/route-controls.json) and
[candidate](../tests/fixtures/route-candidate.json) use a synthetic 2D metric frame.
A swapped-axis result fails known controls even though every value is a plausible
number. Exact metadata can be present in both good and bad results; controls add
independent numeric evidence. The checker only inspects the supplied control IDs;
add real topology/tile-seam and downstream tests for the actual route implementation.

Pattern provenance: [Traffic API collection and benchmark contract](https://github.com/powerpuff-kitty/traffic-api/blob/48813ba9914f22ff6379c8ea8d8d7c8588e9c763/docs/collection-and-benchmark.md).
