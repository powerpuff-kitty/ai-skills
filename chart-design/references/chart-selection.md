# Choose a chart by the question

## Contents

- [Start with the task](#start-with-the-task)
- [Comparison and change](#comparison-and-change)
- [Distributions and relationships](#distributions-and-relationships)
- [Composition, flow and structure](#composition-flow-and-structure)
- [Geography and specialist forms](#geography-and-specialist-forms)

## Start with the task

Prefer position on a shared scale for precise comparisons. Use additional visual
dimensions only when the question needs them. These are selection heuristics, not
hard limits on category or series counts; inspect readability at the actual size.
Small multiples are a composition technique that can work with many chart types.
Pair every chart choice with the required [interaction plan](interactivity.md):
value inspection plus a useful way to explore, compare or select the data.

| Question | Starting choice | Required meaning |
| --- | --- | --- |
| Which categories are larger? | Sorted horizontal bar or dot plot | Comparable unit and aggregation |
| How did a measure change? | Line; columns for period totals | Ordered time and consistent windows |
| How do observations vary? | Histogram, strip plot or empirical CDF | Observations or sufficient distribution data |
| Are two measures associated? | Scatter plot | Paired observations at a declared grain |
| How is a total divided? | Stacked or 100% stacked bar | Compatible, nonnegative, nonoverlapping parts |
| How far from a reference? | Diverging bar, dot or bullet | Explicit baseline/target and direction |
| How uncertain is an estimate? | Point with interval or error band | Supplied or justified interval method |
| Where do quantities move? | Sankey or flow map | Defined edges, quantities and stages |
| How are entities connected? | Node-link diagram or matrix | Actual nodes/edges and edge semantics |
| Where is the geographic pattern? | Thematic map | Spatial question, valid geography and measure |
| When do intervals occur? | Gantt or interval plot | Start/end timestamps and timezone |
| What is the exact value? | Table; optionally with a compact chart | Units, precision and meaningful ordering |

## Comparison and change

| Form | Useful when | Check before using |
| --- | --- | --- |
| Horizontal bar | Comparing named categories, especially long labels | Zero baseline; preserve natural order when meaningful |
| Column | Comparing a few categories or discrete period totals | Period width and duration; labels must fit |
| Grouped bar | Comparing the same subgroups across categories | Shared units; reduce clutter with small multiples |
| Dot plot | Comparing values or ranks compactly | Label the domain; a truncated scale needs clear context |
| Lollipop | A sparse magnitude comparison benefits from a stem | Stem baseline and dot position must convey the same value |
| Diverging bar | Showing signed deviations from a reference | Name the reference; balance the scale where comparisons need it |
| Dumbbell | Showing paired values for the same entities | Same unit/population; label both endpoints and direction |
| Slope chart | Showing change between two comparable occasions | Exactly comparable endpoints; manage crossings and labels |
| Line | Showing ordered continuous change | Real temporal spacing; explicit gaps; no connection of unordered categories |
| Step | A state or tariff changes at known instants | State whether change applies before or after the boundary |
| Area | Emphasizing nonnegative magnitude over an ordered axis | Zero baseline; avoid overlapping opaque areas |
| Stacked area | Showing additive category totals across time | Stable categories and additivity; internal layers lack a shared baseline |
| Sparkline | A compact trend accompanies a current value | Show time coverage and meaningful scale context; do not hide extremes |
| Calendar heatmap | Revealing daily/weekly recurrence | Missing versus zero; calendar, timezone and exposure differences |
| Gantt / interval plot | Comparing task durations and overlap | Start/end, timezone, dependencies and incomplete intervals |
| Candlestick / OHLC | Showing supplied open/high/low/close windows | Low <= open/close <= high; session and adjustment conventions |
| Bullet graph | Comparing a metric to a target and contextual ranges | Meaningful target, direction of improvement and labelled ranges |
| Waterfall | Reconciling an opening value plus signed contributions to a closing value | Contributions must add; distinguish totals from increments |

## Distributions and relationships

| Form | Useful when | Check before using |
| --- | --- | --- |
| Histogram | Showing frequency over numeric intervals | Disclose bin edges; distinguish counts, proportions and density |
| Empirical CDF | Comparing cumulative distributions or thresholds | State the cumulative direction, units and sample sizes |
| Strip / beeswarm | Showing individual observations in small groups | Jitter is layout, not measured variation; disclose sampling |
| Box plot | Comparing median, spread and flagged observations | Name quartile/whisker rules; whiskers are not necessarily min/max |
| Density / KDE | Exploring a continuous distribution estimate | Bandwidth, support and sample size; it is not a smoothed time trend |
| Violin | Comparing estimated distributions across groups | Density settings, sample sizes and unequal group sizes |
| Ridgeline | Comparing several related distributions | Common scales; overlap cannot obscure important differences |
| Scatter | Examining paired numeric measurements | Units, row grain, missing pairs and overplotting; no causal claim |
| Bubble scatter | Adding a nonnegative magnitude to paired measurements | Area proportional to value; size legend and overlap |
| Hexbin / 2D binned heatmap | Showing concentration when points heavily overlap | Bin geometry, aggregation and count/density legend |
| Matrix heatmap | Comparing values across two categorical axes | Cell definition, ordering, colour scale and missing cells |
| Parallel coordinates | Exploring multivariate profiles | Normalize deliberately; axes and line density affect interpretation |
| Point with interval | Comparing estimates and uncertainty | Identify CI, SE, SD, prediction interval or supplied bounds |
| Error band / fan chart | Showing uncertainty across an ordered axis | Identify coverage and method; multiple bands are not extra observations |

## Composition, flow and structure

| Form | Useful when | Check before using |
| --- | --- | --- |
| Stacked bar | Showing totals and their components | Same units, additive parts; internal segments are harder to compare |
| 100% stacked bar | Comparing composition across differently sized totals | Show denominators or totals; similar shares can hide very different counts |
| Pie / donut | Showing a simple whole with few distinct parts | Nonnegative exclusive parts and a positive total; bars for close comparisons |
| Waffle | Communicating a coarse share using repeated equal cells | State rounding and the value of a cell |
| Marimekko / mosaic | Combining group size and within-group composition | Explain both dimensions; areas must reconcile with the intended joint measure |
| Treemap | Showing nested contributions within a hierarchy | Parent/child reconciliation; small areas are poor for precise comparisons |
| Sunburst | Exploring a shallow nested composition | Hierarchy and radial order; provide labels/alternative access for small sectors |
| Circle packing | Exploring nested groups with approximate magnitude | Area encoding and nesting; avoid precision claims from visual size |
| Funnel | Showing progression through defined stages | Unit, ordered eligibility, time window and stage denominators; counts alone do not prove progression |
| Sankey | Showing quantities transferred among stages/entities | Edge units and node reconciliation; explain sources, sinks, losses or storage |
| Alluvial / parallel sets | Showing categorical paths across dimensions or stages | Define whether widths represent counts or weights; avoid double counting |
| Chord | Summarizing a small directed/undirected flow matrix | Explain direction, edge width and totals; a matrix may be easier to read |
| Node-link network | Exploring relationships or connectivity | Position is layout unless explicitly encoded; distinguish weight from proximity |
| Adjacency matrix | Comparing many connections without edge crossings | Directedness, diagonal and ordering; provide readable row/column lookup |
| Tree / organization chart | Showing declared parent-child structure | Validate parentage; unweighted topology belongs to diagramming rather than numeric analysis |

## Geography and specialist forms

Use a map when location, distance, adjacency or spatial distribution contributes
to the question. Use a ranked bar/table when the task is simply to compare places.

| Form | Useful when | Check before using |
| --- | --- | --- |
| Choropleth | Comparing rates, ratios, averages or densities across areas | Matching numerator/denominator periods and boundaries; classification breaks and missing polygons |
| Point map | Showing actual observed locations | Coordinate reference system, precision, privacy and overlapping points |
| Dot-density map | Showing counts as equal-value dots allocated within areas | Dot value and placement method; allocated dots are not exact event locations |
| Proportional-symbol map | Comparing totals at locations/regions | Area proportional to magnitude; symbol overlaps and geographic anchors |
| Geographic heatmap | Showing estimated spatial concentration | Kernel/bandwidth, zoom behavior and exposure; density is not automatically risk |
| Flow map | Showing origin-destination quantities | Direction, units, shared scale and omitted minor flows |
| Connection map | Showing geographic links | Connectivity does not imply volume, actual route or travel time |
| Radar | Comparing a few profiles on explicitly comparable dimensions | Axis normalization/order and direction; do not interpret polygon area as a score |
| Polar area / rose | Showing cyclic bins with magnitude | Equal angles and area scaling, or explain a different geometric meaning |
| Streamgraph | Showing broad composition changes in exploratory work | Moving baseline impedes magnitude comparison; consider stacked area/small multiples |
| Spiral | Exploring many repeating cycles | Cycle alignment and geometry; validate against a rectangular time view |
| Gauge / multi-value gauge | Showing a bounded metric in an established instrument metaphor | Meaningful min/max/target; bullet or text is often more compact and comparable |
| Proportional-area symbols | Comparing approximate magnitudes | Area, not radius/side length, represents quantity; include a size legend |

Do not add 3D perspective or decorative geometry to quantitative marks when it
changes apparent magnitude or obscures values. If an unusual form is requested,
retain its semantic checks and supply a simpler equivalent when needed for access.
