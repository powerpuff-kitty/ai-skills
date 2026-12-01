# Rendering and export method

## Establish pixel meaning

Record the recipe bytes, seed, schema, RNG and renderer/build identity before
changing code. An editable recipe is a replay contract only for the declared
renderer and supported environment. Preserve an old renderer or provide an explicit
migration when an algorithm changes; a new host protocol need not change image math.

Specify pixel centers, origin, composition coordinates, edge policy and aspect fit.
A preview may use fewer samples, but a final export must execute the final-resolution
path. Keep output dimensions independent from the display canvas and device-pixel
ratio. State whether contain adds transparent margins or stretch changes composition.

Specify linear versus encoded color computations, source/output gamut, transfer
function, straight versus premultiplied alpha, bit depth and clipping/mapping policy.
A matching profile name does not prove a correct transform. Preserve high-precision
source values even when the displayed/copyable color is rounded. Recompute normals,
filters or gradients in the declared space instead of treating RGB bytes as universal.

## Tiles, physical size and resources

A pixel at global `(x, y)` must sample the same composition in full-frame and tiled
paths. Seed random fields from stable global coordinates; resetting a generator per
tile changes the image. Include filter halos and discard them correctly at assembly.
Test uneven tile sizes, corners, one-pixel strips, transparent edges and extreme ratios.

Pixels per inch describes image sampling; printer dots per inch describes a printer.
For a declared physical size, derive pixel dimensions using an explicit rounding rule.
Increasing density metadata cannot create detail. Check the actual decoded pixel
size, density metadata, fit, color interpretation and target printer requirements.
Do not silently reduce resolution to pass a memory limit.

Budget rendered buffers, copies, encoder state, tile halos, layers/iterations and
retained instances. A row-based encoder can still retain a full image or final Blob.
Measure peak process/runtime memory separately from a conservative admission estimate.
For numerical comparisons declare exact equality or justified tolerances before
viewing candidate results; preserve failures rather than accepting a new baseline.

## Bounded RGBA evidence checker

From this skill folder:

```sh
python3 scripts/check_rgba_tiles.py tests/fixtures/manifest.json
python3 -I -m unittest discover -s tests -p test_evidence.py -v
```

The fixture manifest is the complete example format. Required inputs are one recipe,
a reference RGBA file, and tiles; paths are relative to the manifest. Each file has
an exact SHA-256. Every frame/tile repeats recipe hash, renderer identity, source
revision and real pixel dimensions. Contract v1 is top-left, straight-alpha, sRGB,
8-bit RGBA. `decoder_id` identifies the recorded decoding/export step.

The helper reads actual RGBA bytes, checks exact coverage without holes/overlaps and
compares assembled bytes including alpha. It rejects boolean/non-finite dimensions,
changed identities, malformed JSON, traversing paths and oversized inputs. It uses
Python's standard library; no renderer is installed or run. Limits are 1 MiB JSON,
16 MiB per artifact/full RGBA image, 8,192 per axis and 1,024 tiles. These are checker
limits, not production output limits or a measured memory promise.

Exit 0 means these recorded checks pass; exit 1 means invalid/inconsistent evidence;
exit 2 means missing inputs, unsupported version or symlinked paths. A raw dump is
only as trustworthy as its provenance. Retain the renderer command/build and an
independent decoder when exporting real images. This checker cannot validate a PNG
container, ICC transform, visual quality, actual renderer execution or host behavior.
