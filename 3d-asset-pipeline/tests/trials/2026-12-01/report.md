# Geometry export acceptance review

## Decision

**Do not accept the submitted asset-and-record pair yet.** The required preservation of semantic object identity is contradicted by the inspection records. This is a demonstrated evidence-consistency failure, while actual identity loss in the OBJ bytes is **not** demonstrated.

## Observed evidence

- The supplied helper, run against [manifest.json](input/manifest.json), exits **1**: `semantic_ids changed in a preservation-only round trip`. Its raw output is preserved in [checks.txt](checks.txt).
- [source-inspection.json](input/source-inspection.json) declares `semantic_ids: ["panel"]`; [candidate-inspection.json](input/candidate-inspection.json) declares `["mesh-0"]`. Both identify their inspector as `hand-recorded-synthetic-fixture/v1`. Equal mesh counts do not resolve this identity mismatch.
- Direct text inspection of [source.obj](input/source.obj) and [candidate.obj](input/candidate.obj) finds **`o panel` in both**. Their noncomment lines are identical: three positions, three UV coordinates, one normal and one indexed triangle. The candidate adds only `# round-trip fixture`. Consequently, claiming that the candidate renamed its OBJ object to `mesh-0` would contradict the supplied bytes.
- The helper successfully verifies both artifact hashes, both inspection hashes and inspection-to-artifact bindings before reaching the semantic comparison. This binds the records to exact files; it does not establish that the hand-recorded measurements are correct.
- Both records declare the same metre/Y-up/right-handed local frame, three matching control positions, counts of one mesh/three vertices/one triangle, zero decoded texture bytes, matching attribute/material digests, credits and geometry-export permission. Recorded resources fit the manifest's 100-vertex and 1,024-byte texture budgets. These are declarations. The helper stops at the semantic mismatch, before its later credit and control comparisons.

## Evidence required to reconsider acceptance

1. **Resolve the semantic discrepancy through inspection.** Define the stable identity represented by `panel`, and demonstrate how the supported importer/exporter preserves it in the target application. Determine whether `mesh-0` is an erroneous record, a generated runtime label with a preserved separate identity, or an actual target-side loss. Supply a traceable source-to-target identity mapping if labels differ; the existing files contain no such mapping.
2. **Regenerate trustworthy inspection evidence.** Record the inspector/importer/exporter and target versions, options, extraction method and explicit coordinate policy. Derive records from the actual delivered artifacts, then update their hash bindings as appropriate. Do not simply replace `mesh-0` with `panel` to make the checker pass.
3. **Verify the supported exchange.** Provide format/parse validation and an actual target import/export round trip that checks object identity, positions, topology, normals, UVs and scale/orientation. Include useful diagnostic rendered views. The text comparison supports preservation in these simple OBJ files but is not a target-tool or renderer test.

## Remaining limits

The synthetic-ownership statement and geometry permission are declared, not independently substantiated. OBJ text does not independently establish the declared units or geographic registration. Runtime loading/disposal, allocation behavior, GPU memory and device performance have no evidence here; they should remain unverified, with additional tests required only if those properties enter the acceptance contract. No input or canonical skill files were changed.
