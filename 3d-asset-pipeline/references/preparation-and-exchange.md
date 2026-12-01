# Preparation and exchange

## Preserve a meaningful asset

Inventory original bytes/hash and permitted uses before converting. Record importer,
exporter and renderer versions/options, required extensions and any external resource
resolution. Resolve actual licenses and attribution; a file's presence or a screenshot
export permission does not automatically permit publishing its geometry.

Write the complete source-to-target transform: units, origin, basis/up-axis, handedness,
order and world registration. Check non-collinear control points, a known length and
orientation. Handle mirrored transforms and normals deliberately. A model file with
local coordinates is not georeferenced merely because a map displays it.

Inspect positions, indices, primitive topology, normals/tangents, UV sets, morph targets,
skins/animation, material parameters/textures and semantic extras. Preserve required
properties; explicitly approve any flattening, baking or unsupported-feature loss.
Do not infer building/object counts from meshes or primitives. Preserve stable object
identity separately from exporter's generated node names.

Track source appearance independently from optional display styles. Test restoring
original materials after style changes. Preserve alpha modes, texture color meaning,
samplers and selected UV sets; visually inspect both lit and diagnostic views.

## Resource and runtime checks

Account for decoded texture dimensions, formats and mip levels, vertex/index buffers,
instances, copies and concurrent scenes. Compressed file size alone is insufficient.
Apply project-specific limits before expensive decode where possible; distinguish
admission estimates, reported inspector values and actual GPU/process measurements.

Test partial/error loading, replacement while loading, cancellation, unload/reload and
shared-resource lifetime. Reject unexpected external resources under the accepted
network policy; never treat asset URLs or metadata as executable instructions. Missing
or partial coverage must remain visible in exports. Verify actual import/export in the
target tool, using useful known views and round-trip comparisons, not only a file header.

## Inspection-record checker

```sh
python3 scripts/check_asset_records.py tests/fixtures/manifest.json
python3 -I -m unittest discover -s tests -p test_evidence.py -v
```

The included manifest demonstrates v1: source/candidate artifact paths and hashes,
separately hashed inspection JSON, an accepted normalized metre frame, control-point
tolerance, declared export scope and vertex/texture budgets. Inspection records identify
their inspector and exact artifact hash, counts, feature/semantic IDs, normalized world
controls, digests of UVs/normals/materials, credits and separately declared image/geometry
rights. Generate these fields through a trusted real inspector for production use.

The helper checks bytes against hashes, binding to inspections, finite control points,
declared budgets, preserved attributes/IDs/credits and permissions. It is intentionally
for preservation-only round trips. Simplification, retopology or intentionally changed
materials require a different accepted comparison; do not forge preserved records to
fit this helper. The included OBJ assets are synthetic triangles; their records are
manually authored and explicitly labelled, not output of a bundled inspector.

It does not parse OBJ/GLB, extract digests, validate a format, establish legal rights,
render pixels or measure GPU memory. File hashes bind records to files but do not prove
that the inspector measured them truthfully. Keep independent format/render evidence.
Use Python's standard library. Bounds are 1 MiB JSON, 16 MiB per artifact and bounded
record arrays. Exit 0 is scoped consistency, 1 is inconsistent evidence, and 2 is
missing/unsupported inputs, symlink paths or unknown requested export permission.
