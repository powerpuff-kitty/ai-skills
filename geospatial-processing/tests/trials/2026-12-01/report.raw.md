# Terrain readiness assessment

## Decision

**The supplied terrain candidate is not ready to support a site view that represents the accepted terrain data faithfully.** The offline control comparison returned `conflict` with exit code **1**. The second numeric control has a **30 m height error**, against the supplied **0.1 m per-axis tolerance**, and the candidate converts a declared nodata sample into numeric zero coordinates. These are sufficient reasons to reject this candidate before considering broader spatial accuracy. [C1–C3]

The supplied controls are usable for this bounded comparison in their declared synthetic local frame. Their existence, matching metadata, and the passing first point do not establish that the candidate is registered to a real site, that an actual coordinate transformation is correct, or that terrain across an area meets any accuracy requirement. The control source declares independence; no source or calibration history was supplied to verify that declaration. [C1, C4]

## Scope and evidence

This assessment used the assigned Geospatial Processing skill, its linked processing/checker guidance and spatial-record template, the helper's source, and the four JSON files in the assigned input directory. It did not read author observations, acceptance expectations, or other trials. It made no live GIS/provider calls and performed no transformation, raster sampling, rendering, or field verification. No input or canonical skill file was modified.

The task is specifically about the terrain candidate. The `route-controls.json` and `route-candidate.json` files were inventoried and read; their separate 2D route frame does not supply terrain-height evidence. No route acceptance check or route-readiness decision is included here. [C5, C6]

| Record item | Supplied evidence | Interpretation |
| --- | --- | --- |
| Use | Site view, as stated in the task | Display readiness is assessed against the supplied controls; no survey-grade use was specified. |
| Candidate identity | `terrain-candidate.json`, format version 1 | Already computed coordinates; no upstream terrain artifact or generation record is supplied. |
| Control identity | `terrain-controls.json`, format version 1 | Two numeric controls and one explicit nodata control. |
| Control source | `synthetic-independent-control-set-v1` | Synthetic control-set label; not documentary proof of external authority or independence. |
| Frame | Both terrain files declare `site-local-v1` | The labels agree. A complete georeferenced definition and real-site tie are absent. |
| Ordered axes and units | `east`, `north`, `height`; all metres | Compare each axis directly in metres; do not combine this into an unqualified regional accuracy statistic. |
| Vertical reference | Both declare `synthetic-local-height-v1` | A synthetic local-height convention. No geoid, ellipsoidal/orthometric relationship, physical origin, or vertical transformation is documented. |
| Withheld/fit separation | Controls: `p-1`, `p-2`, `hole`; fit IDs: `fit-only-1` | Declared ID sets are disjoint. Actual calibration history remains unavailable. |
| Tolerance | `[0.1, 0.1, 0.1]` m in the controls file | Applied as supplied, without adjusting it after observing the result. Its suitability for a real site and the control uncertainty are undocumented. |
| Region, time, source lineage | No geographic region, acquisition time, source revision/vintage, CRS epoch, licence or attribution record supplied | Keep these unknown; the review date, 2026-12-01, is not a data acquisition date. |
| Coverage and resolution | Three named samples; no raster, mesh, site boundary, source footprints or resolution metadata | No whole-site coverage or terrain resolution can be verified. |

The coordinate and metadata entries above come from the supplied terrain files. The helper's limits were checked against its source and documentation. [C1, C2, C4]

## Observed local comparison

All three candidate IDs match the control IDs. The frame, axis order, units and vertical-reference strings match. The helper accepted the input structure and reached the numeric/status checks; its failure is a data conflict, rather than unavailable or malformed input. [C1–C4]

| ID | Accepted control `(east, north, height)` m | Candidate `(east, north, height)` m | Absolute per-axis residuals m | Result |
| --- | --- | --- | --- | --- |
| `p-1` | `(10, 20, 3)` | `(10.02, 19.98, 3.01)` | `(0.02, 0.02, 0.01)` | Pass: all axes within 0.1 m. |
| `p-2` | `(40, 50, 5)` | `(40, 50, 35)` | `(0, 0, 30)` | Conflict: height exceeds the tolerance by 29.9 m; the error is 300 times the tolerance. |
| `hole` | `null` | `(0, 0, 0)` | Not applicable | Conflict: nodata status changed. There is no accepted coordinate from which to compute a residual. |

Residuals are rounded for readability in this table. The original floating-point output is retained unchanged in `checks.txt`. The signed height difference at `p-2` is **+30 m**; the helper reports its absolute magnitude. [C1–C3]

There are **two numeric controls and one nodata control**, while the candidate contains **three numeric points and no null sample**. Thus ID/count agreement alone conceals a coverage-status error. The numeric controls span east 10–40 m, north 20–50 m, and height 3–5 m. The raw candidate points span east 0–40 m, north 0–50 m, and height 0–35 m, but those bounds include the invalid zero placeholder and are not an accepted terrain footprint. Two numeric control locations cannot define area coverage or the location/extent of the hole. [C1, C2]

The existing candidate supplies two concrete failure cases: an excessive height and filled nodata. The helper flagged both. No additional mutated inputs or hypothetical negative-test results were created. Swapped-axis, wrong-unit, missing-grid, topology and seam behavior were not exercised in this trial. [C3, C4]

## Required corrections

1. **Trace and correct the `p-2` height in the producing process.** The accepted local control height is 5 m; a recomputed candidate must agree within the existing 0.1 m height tolerance. Check source selection, units, sampling, local origin and height conversion in the upstream pipeline when those records become available. The supplied files do not establish the cause. Do not apply a blanket −30 m correction: it would turn the currently passing `p-1` height of 3.01 m into −26.99 m. Do not simply copy withheld control values into production results and then treat them as independent verification. [C1, C2]

2. **Restore and preserve nodata at `hole`.** The corrected comparison record must use `coordinates: null` for that ID. A renderer may omit the unsupported sample or show its missing status. If a separate display interpolation is later authorised, record it as an estimated layer with provenance and its own mask; it must not replace the missing observation with measured zero terrain. The current zero tuple changes both the presence of evidence and the apparent position. [C1, C2, C4]

3. **Regenerate a separately versioned candidate, retain the original, and rerun the same comparison.** Keep the supplied tolerances, IDs, control values and declared fit/check separation intact. A subsequent pass would support only this local comparison. No corrected candidate was produced in this read-only-input assessment.

4. **Before claiming readiness for a real site, supply and validate the missing spatial contract.** Identify the source terrain artifacts and acquisition/vintage/rights records; the actual site extent; a complete source/target coordinate definition; origin, axes, units and height conventions; resolution and masks; and the intended display tolerance. If reprojection or height conversion is required, record the selected operation, area of use, runtime version and required grids, with no silent fallback. Then check independently sourced controls across the supported region, preserving control uncertainty and calibration history. Inspect coverage, holes, clipping, topology and any seams relevant to the actual artifact. Finally, verify terrain/overlay registration and missing-data behavior in the actual site viewer. These tasks remain unavailable from the point fixtures supplied here. [C1, C2, C4]

## What this evidence establishes, and what remains open

| Evidence class | Established here | Remaining limit |
| --- | --- | --- |
| Local numerical comparison | `p-1` passes; `p-2` fails height; declared nodata is lost. | The residuals concern the supplied IDs only. They are not area RMSE, geodesic distance, calibrated uncertainty or whole-site accuracy. |
| Declared coordinate contract | Both terrain files use identical frame/axis/unit/height labels. | Labels do not prove actual coordinate interpretation, source CRS, datum, epoch or correct transformation. |
| Control separation | Declared fit IDs do not overlap control IDs. | Independence, control uncertainty and whether these points were previously used for fitting cannot be independently established. |
| Coverage | One explicit missing-data sample must remain missing. | Full support footprint, hole geometry, sampling density, source resolution and unsampled terrain are unknown. |
| Downstream display | No site-view implementation or render was supplied. | Registration, interpolation, up-axis mapping, local origin, clipping and rendered nodata behavior were not verified. |
| Real-world accuracy | No field or authoritative georeferenced source evidence was supplied. | No real-world, regional or survey accuracy claim is justified, even after a future fixture pass. |

These distinctions follow the supplied records and the checker scope; they are not conclusions from live GIS work. [C1–C4]

## Reproducibility and preservation record

**Operation:** read-only comparison of already computed coordinates in one declared frame. No reprojection, datum conversion, resampling, clipping or tiling was selected or performed. No GIS/grid dependency was used. [C4]

**Runtime:** Python 3.12.14, executable `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3`. The standard-library helper ran with isolated Python mode (`-I`). Its SHA-256 was `61fe56dca8b9e3255169af10c2195772752790c0ab7bddfeb0fba78b1fdc463c`.

The actual invocation was:

```bash
/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -I \
  /workspace/scratch/272a711f8ecb/ai-skills/geospatial-processing/scripts/check_controls.py \
  /workspace/scratch/272a711f8ecb/domain-skills-trials/geospatial-processing/input/terrain-controls.json \
  /workspace/scratch/272a711f8ecb/domain-skills-trials/geospatial-processing/input/terrain-candidate.json
```

The subprocess returned **1** and empty stderr. Its stdout was written byte-for-byte to `checks.txt`. The wrapper successfully capturing that conflict is not a passing checker result. Input byte hashes were compared before and after the invocation and were unchanged:

| Input | SHA-256 |
| --- | --- |
| `terrain-controls.json` | `da366c93b46857f1f8dee76e335a312ca0af5efd9b8880588a60e713a248cbca` |
| `terrain-candidate.json` | `d1f8fcddf664b06623efdec4882cf926881c0040083e35ee00f53944f02a3747` |
| `route-controls.json` | `610112b79f68e6e0212d61a8a9683b3e2f90cfa4e59fecafba0d1b5e2c6ca17f` |
| `route-candidate.json` | `8daf92ee3f7276db3fc3424e7aa5838ae25468a61fdd70fc2554f13698a36743` |

**Handoff:** `prompt.txt` retains the exact assigned task text; `checks.txt` retains the raw terrain checker output; this report records the decision, coordinates, provenance gaps, corrections and evidence limits. The original inputs remain available for reproduction. No spatial artifact is approved or substituted by this assessment.

## Local sources

- **C1:** [terrain-controls.json](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/geospatial-processing/input/terrain-controls.json)
- **C2:** [terrain-candidate.json](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/geospatial-processing/input/terrain-candidate.json)
- **C3:** [checks.txt](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/geospatial-processing/checks.txt)
- **C4:** [check_controls.py](sandbox:/workspace/scratch/272a711f8ecb/ai-skills/geospatial-processing/scripts/check_controls.py), [checker guidance](sandbox:/workspace/scratch/272a711f8ecb/ai-skills/geospatial-processing/references/checker.md), and [processing method](sandbox:/workspace/scratch/272a711f8ecb/ai-skills/geospatial-processing/references/method.md)
- **C5:** [route-controls.json](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/geospatial-processing/input/route-controls.json)
- **C6:** [route-candidate.json](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/geospatial-processing/input/route-candidate.json)
