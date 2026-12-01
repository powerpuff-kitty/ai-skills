# Tiled export assessment

## Decision

**Exact recorded parity fails; image-export pipeline readiness is not established.** The checker exited **1**, reporting “Decoded pixels differ, including alpha or tile boundaries.” An independent row-major assembly localized the failure to one alpha byte. [Raw checks](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/procedural-graphics/checks.txt)

## Evidence and findings

The declared output is **4 × 3 pixels**, top-left RGBA8, sRGB, straight alpha. Two 2 × 3 tiles start at `(0,0)` and `(2,0)`. The recipe records schema **1**, seed **23**, and a synthetic fixture description. All records name renderer `synthetic-hand-authored-v1`, source revision `fixture-v1`, and decoder `unencoded-fixture-v1`. These are recorded identities, not evidence that a renderer or decoder executed. The recipe SHA-256 is `987a95b48fdab9197fc15d0e74fce8e79414f28df9a0eb72262167dafb934597`. [Manifest](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/procedural-graphics/input/manifest.json), [recipe](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/procedural-graphics/input/recipe.json)

The reference contains **48 bytes**; each tile contains **24 bytes**. Recorded file hashes match the supplied bytes. The helper reached its final pixel-equality check after validating dimensions, identities, bounds, and coverage; independent inspection confirms every pixel is covered exactly once. There are no coverage holes or overlaps in this fixture. [Raw checks](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/procedural-graphics/checks.txt)

| Zero-based global coordinate | Reference RGBA | Assembled RGBA | Difference |
|---|---|---|---|
| `(2,0)` | `(80,0,40,164)` | `(80,0,40,0)` | Alpha: −164 |

This is the right tile’s local `(0,0)` pixel, at the tile boundary and top edge. **1 of 12 pixels and 1 of 48 bytes differs; all RGB bytes agree.** Under the declared straight-alpha contract, that pixel changes from partially transparent to fully transparent. Its boundary location does not establish a seam-generation bug or identify the faulty stage. Matching artifact hashes establish internal consistency with the manifest, not parity with the reference. [Raw checks](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/procedural-graphics/checks.txt)

## Limits

The exact-comparison result concerns only these supplied raw bytes. The reference’s independent correctness is unproven. No renderer source/build, RNG definition, real execution command, sampling/filter/edge semantics, encoded image, or production target dimensions were supplied. No visual inspection, actual renderer execution, image-container decoding, colorimetric validation, backend comparison, timing, peak-memory measurement, or host interaction was performed. Declared sRGB does not establish a correct color transform. This 12-pixel fixture cannot qualify full-resolution export, scaling, cancellation, recovery, or physical print output.

## Next steps

1. Preserve this failure and investigate the producer of `right.rgba`, beginning with its first alpha byte. Establish which independently produced reference is authoritative before correcting anything; do not make parity appear successful by merely changing the baseline or hashes.
2. Reproduce the same recipe with a pinned real renderer/build, source revision, RNG, environment, and explicit sampling/color/alpha contract. Render full-frame and tiled outputs at the required dimensions, encode the intended image format, then independently decode and compare every channel under a declared acceptance tolerance. Retain the commands and artifacts.
3. Exercise uneven tiles, one-pixel strips, corners, transparent edges, extreme aspect ratios, and any filter halos. Inspect the resulting image at intended size. Measure resource use at target sizes and verify cancellation/replacement/recovery in the actual host where applicable. Specify physical size/PPI only if print output is required.

No supplied inputs or canonical files were changed.
