# Rendering and accessibility

## Choose an available renderer

Inspect the installed stack, actual versions and project conventions first. Reuse
an adequate existing chart component. Do not install a new package or require a
host-specific widget merely because it appears in this guide. Use a compatible
application component or interactive HTML/SVG/JavaScript artifact. A specification
is sufficient for `select`; a `build` result requires runnable interactivity.

| Destination | Candidate approach | Verification boundary |
| --- | --- | --- |
| Existing web application | Existing library/components and design tokens | Verify real interactions, resizing, loading and error states |
| Declarative, reusable charts | Vega-Lite/Vega when available | Check explicit types, transforms and version-supported marks |
| Rich application charts | Apache ECharts or another supported renderer | Accessibility options require configuration and runtime checks |
| Report/publication | Interactive companion plus supplementary static export | Inspect both interactive behavior and exported SVG/PDF/PNG |
| A small dependency-free chart | Deterministic SVG, JavaScript state and semantic HTML controls | Verify actual controls, consistent values and accessible equivalents |
| Missing renderer/runtime | Runnable interactive source plus data and instructions | Mark runtime interaction verification incomplete |

Use source-controlled or explicitly pinned dependencies already permitted by the
project; avoid undisclosed runtime CDN requirements. Confirm current APIs in the
installed package or official docs. The [source links](sources.md) are starting
points, not guarantees of the version in the target project. No Holistics account,
Harness executable or sibling skill is required.

Use deterministic geometry for quantitative charts. Generated artwork can support
a separate illustration, but cannot substitute for exact axes, labels or marks.
Escape untrusted labels and tooltip content; do not interpret a data label as HTML,
JavaScript, a file path or instructions to fetch a remote resource.

## Make the information accessible

Provide a concise accessible name and a visible or programmatically associated
summary of the question, main pattern and limitations. Add an equivalent long
description or structured data view when the chart's information needs one. Use
an HTML table with headers/caption for exact lookup; a very large dataset may need
an accessible filtered/paginated view plus an authorized download. Preserve the
important relationships and uncertainty, not merely a list of unlabeled values.

Never identify a category, trend or state solely by colour. Use direct labels,
marker shapes, line styles, patterns or another redundant visible cue. Preserve
those distinctions in grayscale exports and narrow layouts. An ARIA label does
not replace these visual cues for sighted users with colour-vision differences.

For a WCAG 2.2 AA target, check ordinary text at 4.5:1 contrast, qualifying large
text at 3:1, and graphical objects/UI indicators needed for understanding at 3:1
against adjacent colours where the criterion applies. Evaluate actual rendered
backgrounds and states. This does not require every pair in every palette to have
3:1 contrast; boundaries, labels and which graphics carry meaning matter.

Expose essential tooltip information without requiring hover. Make filters,
legend toggles, zoom/reset and selection operable by keyboard with visible focus,
accessible names and understandable state. Touch users need an equivalent way
to access values. Do not create thousands of tab stops for individual marks;
choose a usable navigation/data-view strategy appropriate to the chart.
Use non-colour cues for selected/dimmed series and keep summaries/tables synchronized.

Respect reduced-motion preferences and avoid animation that prevents reading or
accurate comparison. Chart legends, data labels and source notes must remain
legible at the actual viewport or print size. Simplify layout, facet or switch to
a table when density makes the original form unusable. Do not silently discard
categories when reducing the layout.

## Inspect actual output

Exercise the required actions against the [interaction contract](interactivity.md).
A static export or source inspection cannot establish interactive completion.
Use an actual browser/application runtime to check the controls, state transitions,
keyboard/touch equivalents and reset behavior. Keep unit-level state checks and
DOM wiring checks separate from rendered interaction evidence.

Check at the requested desktop/mobile sizes, themes and export formats that exist
in scope. Test a narrow layout rather than assuming a responsive container solves
label collisions. Inspect the finished artifact for clipped ticks, ambiguous
abbreviations, overlapping labels, disappearing small marks, inconsistent scales,
unreadable legends and misleading interpolation. Verify aspect ratio and margins.

Trace representative marks, extrema, totals and missing values back to the data.
Ensure chart, tooltip, accessible view and download agree after every implemented
filter. Preserve explicit no-data/loading/error states; an empty selection is not
a zero-valued result. Remove a selected record through filtering and verify that
its details clear or reconcile; check focus retention and resize with active state.
Record the browser, viewport, input actions and results. Where runtime checks cannot
run, mark interactive behavior unverified and preserve runnable source for follow-up.

For exports, inspect the exported file, not just its on-screen predecessor.
Verify text/font availability, page boundaries, contrast and sufficient resolution.
Retain editable code/spec and transformation details. SVG is scalable, but choosing
SVG alone does not prove accessibility; neither does a generated ARIA description.

Record data checks, spec validation, visual inspection, keyboard checks and actual
assistive-technology tests separately. Automated checks and source inspection cannot
establish complete WCAG conformance or screen-reader usability. When a check cannot
run, state the gap and provide the most useful artifact the environment supports.
