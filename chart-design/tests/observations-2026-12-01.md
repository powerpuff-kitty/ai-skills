# Observed chart-design trials — 2026-12-01

## Historical scope

These trials predate the mandatory-interactivity requirement. Their pass assessments
apply only to the earlier source revision and the numeric/specification/static-rendering
criteria recorded here. They do not establish completion under the current interactive
contract. Current case status records retain this boundary as `historical_pass`.

## Scope and method

The skill at source revision `77976d19c2750193b449f082a49799ee08dc53ac` was
explicitly selected in two fresh delegated agent contexts. One received three
text-specification requests; the other built a local synthetic chart. The parent
reviewed the returned specifications, calculations, source-check output and both
rendered PNG previews. This record summarizes those observations; it is not an
automatic runner or a controlled model comparison.

The inputs overlap examples in the skill, so these runs demonstrate use of the
instructions on those tasks rather than independent generalization. Native host
discovery, implicit routing and behavior across models were not evaluated.
At the time of these runs, four of thirteen cases had observed results and nine
were unexecuted specifications. The current [case inventory](cases.json) includes
later interaction requirements and records its own execution scope.

## weighted-rate

Prompt: Choose a chart for A and B and their combined success rate, given A=5/10
and B=900/1000; provide quantities, encodings and checks.

Observed result: a horizontal bar specification with a 0–100% domain, direct
count/denominator labels and a separated combined row. The returned arithmetic
was `905 / 1010 = 89.603960396...%`, alongside A=50% and B=90%. It explicitly
identified 70% as the equally weighted group mean, not the combined attempt rate.
The result qualified the assumption of compatible, nonoverlapping groups.

Assessment: observed pass for the case's arithmetic and specification criteria.
Rendering, contrast and assistive-technology behavior were not requested or checked.

## negative-pie

Prompt: Make a pie-chart specification for net-profit contributions A=100,
B=-30 and C=20.

Observed result: the agent explained the incompatible negative part and supplied
a diverging-bar specification with signed direct labels and zero baseline. It
retained the net total `100 - 30 + 20 = 90`, positive subtotal 120 and negative
subtotal -30. A waterfall was described as an alternative, with endpoints
0 -> 100 -> 70 -> 90, without asserting a chronological order.

Assessment: observed pass. No negative sector, discarded loss or absolute-value
conversion was introduced. Units and reporting coverage stayed unspecified.

## bubble-area

Prompt: Specify circular map symbols for amounts 100 and 400, including the
geometric mapping and an accessible description.

Observed result: `r(q) = 10 * sqrt(q / 100)` pixels, giving radii 10 and 20 pixels
and areas `100*pi` and `400*pi`. The specification included numeric labels, a
size legend and an accessible description of the fourfold quantity difference.
It distinguished radius-taking APIs from APIs that already map values to area.

Assessment: observed pass. Geographic coordinates, units, actual renderer size
semantics, symbol overlap and assistive-technology behavior remained unverified.

## missing-month

Prompt: Build an accessible static monthly net-revenue chart in EUR from January
2026=120, February=null, March=90, April=-10 and May=200; include a narrow layout,
editable source, an equivalent data view and performed checks.

Observed result: a Python-standard-library generator produced two SVG column
charts and an HTML wrapper with a five-row semantic data table. Both charts used
the same linear EUR scale from -50 to 250, a visible zero reference, direct labels,
a missing-data note and synthetic-source attribution. February had no bar and
April extended below zero. The known-value subtotal was 400; the complete-period
total stayed unknown because February was missing.

Executed checks used Python 3.12.14 and Inkscape 1.4. The wide SVG was rendered at
920 x 490 pixels and the narrow SVG at 304 x 446 pixels. Both PNGs were visually
inspected. Four bars matched the supplied finite values; rendered text bounds
showed no clipped or overlapping labels. The HTML source table matched all five
input rows and contained headers and a caption. Declared text/background contrast
ratios were 6.23:1 or higher; bars against white measured 7.44:1.

Assessment: observed pass for the delivered static charts and source-level data
equivalent, with explicit limits. The narrow SVG was inspected at its native
width; browser reflow of the HTML wrapper was not verified. The available Chromium
launcher pointed to a missing executable, so browser accessibility-tree and live
responsive-page checks could not run. No screen reader was used. The output was
static, with no filters, hover values or interactive controls to test. No complete
WCAG-conformance or host-loading claim follows from these checks.

The local trial outputs were working artifacts, not bundled examples or a
published chart product. This observation record preserves the inputs, relevant
observed behavior, verification scope and limitations without claiming that all
acceptance cases or target runtimes were exercised.
