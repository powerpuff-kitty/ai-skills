# Optional independent-control comparison

Use [check_controls.py](../scripts/check_controls.py) to compare already computed
coordinates against a selected control set in one declared frame. It performs no
reprojection, geodesic calculation, raster sampling or datum conversion. The review
format is local to this helper; adapt the project's existing output deliberately.

From this skill folder:

    python3 scripts/check_controls.py tests/fixtures/terrain-controls.json tests/fixtures/terrain-candidate.json
    python3 -I -m unittest discover -s tests -p 'test_*.py' -v

## Supported inputs

Both objects have integer `format_version: 1`, a non-empty `frame`, `axis_order`,
`units`, and `points`. They must declare the same frame, ordered two or three distinct
axes and one non-empty unit per axis. A 3D result also requires the same resolved
`vertical_reference`; a 2D result leaves it null/absent. Literal unknown/unverified/
unspecified frame or vertical-reference labels are unavailable evidence. The checker
cannot determine whether another supplied label is truthful or technically sufficient.

The controls object also contains `control_source`, `fit_ids` and `axis_tolerances`.
The source identifies the external/accepted control evidence; inspect it separately.
Keep declared fit IDs disjoint from all control IDs. Tolerances are finite,
non-negative numbers in **each axis's declared unit**, chosen before evaluation.
The check does not combine degree/height errors into a made-up distance. Longitude
wrapping must be normalized according to the agreed frame before comparison.

Each control point has unique non-empty `id` and `expected`, a numeric coordinate
array or explicit null for a declared nodata sample. Candidate points have the same
ID set and `coordinates`, also numeric or null. Retain null/observed status exactly.
At least one actual numeric control is required; nodata-only or empty inputs cannot
establish coordinate accuracy. Integer inputs outside ±(2^53−1) are rejected
before conversion so distinct exact integers cannot round into a false pass.
Choose a suitable local frame or a precision-preserving tool for larger integers.
Booleans are not coordinates or tolerances. NaN,
infinity, duplicate IDs and dimension mismatches are unavailable input.

Inputs are UTF-8 JSON, at most 1 MiB per file and 10,000 points. Duplicate object
keys and non-finite numeric literals are rejected. The helper reads only its two
explicit input files and writes no files. The output retains both byte hashes.

## Results and interpretation

- Exit **0**, `pass`: declared metadata and supplied per-axis controls agree within tolerance.
- Exit **1**, `conflict`: mismatched metadata/IDs, fit-control overlap, changed nodata,
  or an exceeded tolerance. Arithmetic overflow is a conflict, not NaN-filled success.
- Exit **2**, `unavailable`: missing/malformed/unsupported or insufficient input.

CLI argument errors also exit 2 with usage. Per-axis residuals are absolute numeric
differences; they are not geodesic errors, RMSE over a region or calibrated uncertainty.
The result cannot prove the controls were independent, the CRS label is correct,
the transform selected the right grid, or that unsampled geography meets the tolerance.
Verify those claims from source/tool records and appropriate project checks. A fitted
point cannot become withheld evidence by removing its ID from a manifest.
