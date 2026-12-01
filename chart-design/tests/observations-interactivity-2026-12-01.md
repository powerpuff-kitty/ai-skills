# Interactive chart evidence — 2026-12-01

## Scope

Implementation snapshot: `dec7b9f19c794d897e9431ab2d7fa71df52731fd`.
This record separates an explicit skill-selection trial, executable state tests,
source review and unavailable browser checks. The older
[initial observations](observations-2026-12-01.md) predate mandatory interactivity
and do not certify this contract.

## interactive-selection-contract

A fresh delegated agent was given the chart-design entrypoint and asked to choose
a chart for an operations manager on desktop and phone, using West=13 delivered
of 40 packages and East=91 of 130, plus a combined result. The request did not
explicitly ask for controls and did not provide expected answers.

Observed specification:

- Horizontal bars with a common 0–100% domain and a separately labelled aggregate.
- West=32.5%, East=70.0%, combined=104/170=61.17647...%, displayed as 61.2%.
- A persistent row-details panel available through click/tap and native keyboard
  controls, without requiring hover.
- A rate/count view switch. Count mode uses values 13, 91 and 104; the declared
  denominators remain 40, 130 and 170 because this is a presentation change.
- Reset restores rate mode and clears the selected detail; resize/view changes
  retain coherent selection. Chart, summary, table and details share state.
- Mobile label placement, visible focus, data limitations and implementation
  acceptance checks were stated. No UI or assistive technology was claimed tested.

Assessment: observed pass for this selection/specification case. The procedure
was read from the implementation working tree; subsequent navigation links and
the example's focus fix do not change the evaluated selection instructions. This
single instructed trial is not a host-discovery, implicit-routing or model-comparison
result and does not establish interactive build execution.

## State and export tests

Command: `node --test chart-design/tests/test_interactive_example.cjs`.
Observed result: **12 tests passed, zero failed or skipped** against the published
implementation snapshot. The tests cover:

- Period and negative-value filtering, row counts, totals and selected-record reconciliation.
- Missing values, observed zero, negative amounts, all-missing input and empty scopes.
- Reset and immutable source data.
- CSV contents matching the filtered view, missing status and untrusted text handling.
- Invalid keys, periods and nonfinite values.
- The state policy for mixed focus/hover inspection and explicit activation.

The fixture's initial known-value subtotal is 400 EUR and its complete total is
unknown. Q2 contains -10, 200 and 0, totaling 190 EUR. Negative-only filtering
produces -10 EUR. Empty views contain no records and have unknown totals.
These are JavaScript state/data assertions, not rendered control observations.

## Source review and regression

Independent review identified a focus/hover/resize conflict: hovering another mark
could change selection while focus stayed behind; redraw could then restore the
old focused selection. The implementation now makes an actively focused visible
mark own inspection until focus or explicit activation moves. Hover still inspects
other marks when focus is outside the chart. The state regression tests pass, and
the browser runner includes the full mixed-input sequence for future execution.
Actual browser focus behavior remains unverified.

## Browser checks

Command: `python3 chart-design/tests/test_interactive_example_browser.py`.
Observed result: exit **2**, JSON status **unavailable**, because Playwright's browser
executable is absent. The system Chromium path is a launcher without its browser
binary. A separate bounded standard Playwright installation attempt was blocked by
an HTTP 403 download response; no browser was installed.

The runner contains actual-input checks for keyboard/pointer inspection, filtering,
selection removal, chart/table/summary/CSV reconciliation, empty/reset states,
narrow resize/focus retention and emulated touch. None of those browser assertions
ran past startup in this environment. No rendered interaction, browser layout,
screen-reader, physical-device or native skill-loading pass is recorded.

## Packaging

Frontmatter/naming, local Markdown/HTML resource resolution, JavaScript and Python
syntax, standalone copy identity and whitespace checks passed. These checks
establish package integrity only. The example is runnable source with browser
interaction verification pending; the skill requires that gap to remain explicit.
