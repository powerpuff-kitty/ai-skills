# Interactivity is part of the chart

## Contents

- [Contract](#required-interaction-contract)
- [Controls by task](#match-controls-to-the-question)
- [Shared state](#one-state-consistent-representations)
- [Keyboard and touch](#keyboard-touch-and-focus)
- [Evidence](#evidence-required)
- [Example and checks](#portable-example-and-checks)

## Required interaction contract

Give every chart a meaningful exploration path. Provide value inspection through
pointer, keyboard and touch access, plus at least one action that changes the
analytical view, comparison or selection. A stable details panel can be clearer
than a floating tooltip. Choose actions that help answer the reader's question;
decorative animation, a download link or tooltip-only hover is insufficient.

For each action, state its purpose, control, accepted input methods, state change,
effect on data/scales/denominators, visible feedback and reset/empty behavior.
Selection counts when it reveals relevant detail, compares records or highlights
related data; a purely decorative highlight does not meet the exploration need.
Do not fabricate granular records to implement a requested drilldown.

## Match controls to the question

| Chart/task | Useful actions | Meaning to preserve |
| --- | --- | --- |
| Category comparison | Sort, search/filter categories, select items to compare | Natural category order where meaningful; counts and denominators |
| Time series | Change time window, inspect points, toggle series; zoom when useful | Calendar gaps, incomplete periods and the stated metric window |
| Scatter/bubble | Select records, filter groups, brush a region with a non-drag alternative | Pairing, symbol-area scale, sampling and hidden observations |
| Distribution | Select ranges, compare groups, adjust justified bins | Explicit bin settings, normalization and sample sizes |
| Composition | Select/isolate parts or compare groups | Whether hidden parts stay in the denominator; a visible residual when appropriate |
| Hierarchy | Drill into a node, follow breadcrumbs, navigate back/reset | Parent/child totals and the current aggregation level |
| Flow/network | Select nodes/edges, highlight connected flows, inspect quantities | Direction, edge weights and the distinction between focus and filtering |
| Geography | Select features, filter layers, inspect details; navigate/zoom as useful | Boundary/version, classification breaks, missing regions and symbol scale |
| Estimates/uncertainty | Inspect bounds, compare selected series/windows | Interval meaning, coverage and method |

Zoom and pan are useful when the data needs them. A small bar chart may be better
served by sorting and record inspection. The chart specification should explain
why the selected control helps, without requiring the same controls on every form.

## One state, consistent representations

Keep source data separate from interaction state. Derive the visible dataset and
presentation from both, then render the chart, details, table, summary and exports
from that same result. Use stable IDs for records, categories and series.

Separate presentation changes from population changes. Reordering bars does not
change totals. Hiding a series must not silently renormalize shares. Zooming an
axis does not redefine an overall rate. Recalculate a denominator only when the
declared metric/filter semantics require it, and display the changed scope.

Label scale behavior: fixed domains aid comparisons across filters; fitted domains
can reveal detail but need explicit ticks and consistent baseline rules. Retain
meaningful selection and focus on resize. When a filter removes a selected record,
clear or reconcile its details instead of showing a stale value. If data loads
asynchronously, prevent older responses from overwriting the latest selected state.

Define what Reset restores: filters, selected series, sort order, domain and detail
selection as appropriate. Show an honest no-results state when the chosen scope
is empty. An empty scope, missing observation and observed zero remain distinct.
For a missing-only selection, retain its missing records in the equivalent view.

Offer exports with explicit scope. A current-view CSV must use the current filters,
chosen series and declared ordering; a full-data export needs a distinct label.
Keep units, missing status and precision usable, and apply the same authorization
and suppression rules across chart, detail, table and export. Static images/PDFs
supplement the interactive artifact; they do not supply its exploration behavior.

## Keyboard, touch and focus

Prefer appropriately labelled native buttons, selects, checkboxes and inputs.
Use visible focus and selection indicators beyond colour. Essential actions must
work with keyboard and touch without requiring hover or precision dragging.
Provide click/tap controls for actions otherwise offered through drag or gestures;
a keyboard alternative alone does not help every pointer user.

For dense plots, use deliberate navigation such as roving focus, previous/next
record controls or an equivalent searchable data view. Avoid thousands of tab
stops. Keep focus stable through redraws and allow users to leave the chart without
a trap. Announce relevant filter/selection results without noisy continuous updates.

When a tooltip is used, make relevant content accessible on focus/tap, persistent
long enough to read, dismissible where required and hoverable when it overlaps
content. Keep interactive buttons out of an element treated only as a tooltip;
use an appropriate panel/dialog pattern when the content itself needs controls.
Use Escape for dismissal where applicable and preserve the triggering focus.

## Evidence required

Exercise the implemented path with actual input in the intended runtime:

1. Inspect at least one value through the supported input paths.
2. Change a meaningful control and compare chart, details, summary, table and export.
3. Check missing/negative/empty states applicable to the data, then reset.
4. Repeat essential actions with keyboard and touch; inspect focus and narrow layout.
5. Resize with an active selection/filter and check that state remains coherent.

Retain the input action, expected state, actual result, runtime and observed limits.
State-unit tests check transformations; DOM tests check wiring; browser/application
tests check actual interaction and layout. None alone establishes screen-reader
usability. Unavailable runtime evidence stays unverified, even if a static render
or source-level test passes. The [rendering guide](rendering-and-accessibility.md)
describes delivery options and the [sources](sources.md) include primary access guidance.

## Portable example and checks

Open the [local example](../assets/interactive-example/index.html) with its sibling
JavaScript and CSS files. It demonstrates period/negative-value filtering, record
inspection, reset and a synchronized table/CSV using synthetic monthly data.
It is a reference implementation, not a required framework or a certified UI.

Run the [state/data tests](../tests/test_interactive_example.cjs) with
`node --test chart-design/tests/test_interactive_example.cjs` from the directory
containing the skill folder. The [browser checks](../tests/test_interactive_example_browser.py) use optional
Python Playwright and an available Chromium executable; invoke the file with
`python3`, optionally supplying `--browser-executable /path/to/chromium`.
The runner returns 0 for passed exercised checks, 1 for failure and 2 when runtime
tooling is unavailable. It never installs tooling or turns an unavailable browser
into a pass. Manual runtime verification is an alternative when documented.
