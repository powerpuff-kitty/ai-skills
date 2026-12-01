# Data and encoding checks

## Contents

- [Data contract](#establish-the-data-contract)
- [Aggregation and percentages](#aggregation-and-percentages)
- [Time and comparisons](#time-and-comparisons)
- [Visual encoding](#visual-encoding)
- [Distribution and uncertainty](#distribution-and-uncertainty)
- [Geography and flow](#geography-and-flow)

## Establish the data contract

Record one row's meaning, key fields, source/query revision, extraction cutoff,
units, coverage, filters and approved metric definitions. Inspect actual values,
not only column names. A numeric identifier is nominal; a calendar date is temporal;
an ordered severity label is ordinal. Explicit field types avoid accidental sums,
lexicographic date sorting and misleading continuous scales.

Check duplicate keys at the intended plotting grain. Multiple rows can be valid
observations; do not discard them merely because one label repeats. Define any
aggregation before use and retain raw/eligible/excluded counts. Join cardinality,
unit conversion and geography matching can change totals; reconcile after each.

Keep absent, unknown, suppressed, censored and observed-zero states distinct.
Do not turn parsing failures or an empty filtered result into zero. Suppression
must also apply to tooltips, accessible tables, downloads and derived totals.
Never expose private source rows just because an aggregate chart is authorized.

## Aggregation and percentages

Distinguish counts, sums, rates, weighted means, medians and percentiles. Do not
average subgroup percentages without their weights when estimating a combined
rate. For a synthetic example, 5 successes in 10 and 900 in 1,000 combine to
905 / 1,010 = 89.60%, not the unweighted mean of 50% and 90% (70%). That unweighted
mean answers a different question about equally weighted groups.

A zero denominator is undefined, not 0%. Name the denominator and coverage for
every percentage; state whether change is relative percent or percentage points.
From 20% to 25% is +5 percentage points and +25% relative change. Undefined or
zero-baseline relative changes need an explicit alternative, not infinity hidden
by formatting. Preserve useful precision in computation and round at display.

Conventional part-to-whole charts require compatible, exclusive, nonnegative
parts of a defined whole. Keep omitted categories in a named residual only when
it can be calculated. A residual is not a value to invent to make 100%. For signed
profit contributions, prefer diverging bars or a reconciled waterfall. A zero
total has no conventional composition to plot.

## Time and comparisons

Parse timestamps, sort chronologically and declare timezone and bucket boundaries.
Use event time versus ingestion time deliberately. Check calendar versus elapsed
windows, daylight-saving boundaries, incomplete current periods and varying
exposure. A stock snapshot is not a flow; summing daily balances is not monthly
revenue. Cumulative series and period increments must be labelled distinctly.

Use proportional temporal spacing for irregular intervals when elapsed time
matters. Keep missing intervals visible as gaps/annotations. Interpolation,
smoothing, resampling, downsampling and moving windows change the evidence:
state the method and retain meaningful spikes, extrema and discontinuities.
Compare panels on common domains where comparison requires it; explicitly label
independent scales. Do not select date ranges solely to strengthen a desired story.

## Visual encoding

For bars and magnitude area charts, use zero as the reference; for signed values,
extend around zero. A range bar or Gantt interval encodes a start and end rather
than magnitude from zero; label those endpoints appropriately. For lines, dots
and intervals, a nonzero domain can clarify variation if its limits are visible.
Do not clip observations silently. Prefer aligned panels to unrelated dual axes.

Use logarithmic scales only for an appropriate multiplicative question and valid
positive domains; label the scale and its ticks. Do not delete zeros or negatives
to make a log chart run. If a signed transform is justified, name it and explain
its interpretation. Use colour sequentially for ordered magnitude, diverging
around a meaningful reference, and categorically for unordered groups. Distinguish
missing values from the low end of a numeric palette.

For circles representing quantity q >= 0, area must be proportional to q, so
radius is proportional to sqrt(q); for squares, side length follows sqrt(q).
Verify the plotting API's size semantics before transforming: some APIs already
accept area. Avoid applying the square-root transformation twice. Label the legend.

## Distribution and uncertainty

Specify histogram edges, boundary inclusion and normalization. With unequal bin
widths, frequency is conveyed by area: density = count / (sample_size * bin_width)
for a unit-integral density histogram. A density's height is not a probability at
an exact value. Compare bins/support consistently across groups.

Name KDE bandwidth/support treatment and box-plot quartile/whisker conventions.
Do not reconstruct a distribution from just a mean, median or a few quantiles.
Retain outliers unless a documented data-quality or scope rule excludes them.
Sampling and jitter need disclosure and cannot justify population-level claims.

Intervals need a named meaning and method: SD, SE, confidence, prediction,
quantile range or supplied bounds. Preserve supplied bounds and verify low <=
estimate <= high where that interval definition requires it. Do not silently let
a renderer calculate a different interval or call arbitrary bounds a 95% CI.
Separate observations from forecasts and uncertainty from scenario variation.
Plots reveal patterns, not causality or statistical significance by themselves.

## Geography and flow

Check coordinate reference system, region IDs, boundary vintage and join coverage.
Choose a choropleth for a suitable normalized measure; use proportional symbols
for totals when that better answers the question. Normalize only with a valid,
compatible denominator. Spatial concentration alone does not measure per-person
risk. Disclose map classification breaks, no-data regions and positional aggregation.

For flows, verify edge identity, direction, time window and units. Reconcile incoming
and outgoing quantities when conservation is intended; explicitly model external
sources/sinks, losses or storage changes instead of forcing equality. Distinguish
repeated transitions from unique people/items and layout crossings from relationships.

Consult the primary references in [Sources](sources.md) when a method needs further
support. These checks guide presentation; unresolved domain definitions stay with
the relevant analysis owner.
