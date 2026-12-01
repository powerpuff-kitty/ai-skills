# Chart specification and verification

Use only fields needed for the task. This is a working record, not a canonical schema.

## Task

Operation (select/build/review):
Question and reader decision:
Audience, destination, viewport/export requirements:
Chosen form and rationale; closest alternative:

## Evidence and transformations

Data source/query/revision and observation cutoff:
Row grain, keys, population, filters and excluded/missing counts:
Approved metric, units, aggregation, denominator and timezone:
Transformations (grouping, binning, normalization, smoothing, sampling):
Uncertainty meaning/method and geographic/flow rules where applicable:
Synthetic/observed status and authorization scope for shared outputs:

## Encoding

| Field/quantity | Mark/channel | Type and unit | Scale/domain/baseline | Label/format/order |
| --- | --- | --- | --- | --- |

Colour meaning and non-colour cues:
Missing/zero/undefined treatment:
Title, summary, units, source note and limitations:
Accessible description/data equivalent:
Narrow-layout and supplementary static-export behavior:

## Required interactivity

Value-inspection mechanism and task-relevant exploration action:

| Reader task | Control/action | State changed | Effect on data, scales and denominators | Keyboard/touch equivalent | Reset/empty behavior |
| --- | --- | --- | --- | --- | --- |

Shared source/state and derivation of chart, details, table, summary and export:
Current-view versus full-data export scope:
Stable record IDs, selection removal, focus retention and resize behavior:
Loading/error handling and stale-response prevention where applicable:

## Implementation and evidence

Renderer/version, editable source/spec and output locations:

| Check | Evidence (calculation, artifact or observed interaction) | Status and remaining gap |
| --- | --- | --- |
| Data and totals/rates reconcile | | |
| Marks/scales match encodings | | |
| Target-size rendering/export | | |
| Narrow layout and relevant states | | |
| Labels, colour cues and contrast | | |
| Actual exploration control and value-inspection paths | | |
| Chart/details/table/summary/current-view export agreement | | |
| Keyboard and touch operation; visible focus | | |
| Empty/missing states, selection removal and reset | | |
| Resize with active filters/selection | | |
| Actual assistive-technology use, if performed | | |

Use performed / failed / not checked / not applicable accurately.
Review findings and recommended fixes, if requested:
Interpretation supported by the evidence; unresolved inputs and limits:
