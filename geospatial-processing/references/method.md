# Spatial processing method

## Establish coordinate meaning

Record source and target definitions, not only a remembered EPSG number. Use the
actual tool's CRS inspection and operation-selection facilities. Axis conventions
can differ between authority-defined CRS and visualization APIs; inspect both.
Preserve richer definitions when a simplified string loses datum or axis information.
See the [PROJ FAQ](https://proj.org/en/stable/faq.html) and the exact installed tool's
operation documentation. Record versions and grid dependencies with the result.

| Property | Resolve before claiming |
| --- | --- |
| Axes and order | Longitude/latitude versus latitude/longitude; easting/northing; renderer up-axis |
| Units | Degrees, radians, metres, feet; distinguish horizontal and vertical units |
| Horizontal reference | CRS, datum, operation, area of use and accuracy evidence |
| Height reference | Ellipsoidal, named orthometric datum, local offset or unknown |
| Time | Observation/vintage versus download time; coordinate epoch when relevant |
| Geometry status | Observed, derived, estimated, simulated, missing or rejected |

An offset to make a local scene's minimum height zero is a change of origin, not a
vertical datum conversion. A measured vertical reference can require an appropriate
geoid/vertical operation; absence of its grid must remain visible. A convenient
visual match cannot qualify a survey-grade claim.

## Process deliberately

- Preserve originals and create versioned derived outputs. Capture command, parameters,
  selected operation, input hashes, tool/runtime versions and necessary data grids.
- Inspect valid region and coverage before request or batch planning. Bound area,
  resolution, tile count, bytes and working memory. Keep partial source results
  distinguishable from a complete result containing zero observations.
- Choose resampling based on variable meaning. Categories require category-preserving
  treatment; continuous values need an explicit interpolation/aggregation policy.
  Resampling does not increase the original measurement resolution.
- Preserve nodata masks; a display fallback may fill gaps only as a separate estimated
  layer with its own status. Do not turn unknown terrain into measured zero elevation.
- Inspect clipping, rings/holes, self-intersections, duplicate features, boundary
  inclusion and seam behavior. Do not change topology merely to satisfy a serializer.
- For geographic extents, handle the project's actual antimeridian/polar requirements.
  A global geometry cannot be reduced to ordinary min/max longitude without checking
  its wrap convention. Use an appropriate geodesic or projected measurement method.
- Keep geometry, attributes, IDs, time and rights together through tiling and joins.
  Display zoom, source resolution and verified geographic accuracy are different claims.

## Validate independently

Choose known controls from a separate authority or an accepted independent fixture.
Document control uncertainty and project tolerance; do not select tolerance after
seeing the residuals. Record fitting points separately and keep withheld checks
withheld. Agreement between two implementations is useful consistency evidence,
not automatically ground truth. Inspect coverage across the actual region rather
than using a single convenient point to certify every coordinate.

Use negative variants deliberately: swapped axes, wrong scale, missing grid, wrong
local origin, duplicate boundary features, repaired holes or filled nodata. Verify
that the appropriate check fails. For stochastic/scientific models, distinguish
numerical convergence, implementation agreement and observation-based validation;
this spatial procedure does not establish a model's scientific skill.

Keep actual runtime and rendered inspection separate. Static metadata review is
still useful when the GIS runtime or licensed source is unavailable; report it as
such and leave the unperformed transformation/field checks explicit.
