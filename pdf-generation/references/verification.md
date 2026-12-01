# Verify the saved PDF

## Contents

- [Four separate gates](#four-separate-gates)
- [Content and layout checklist](#content-and-layout-checklist)
- [Chart export contract](#chart-export-contract)
- [Accessibility and archival profiles](#accessibility-and-archival-profiles)
- [Bounded reporting](#bounded-reporting)

## Four separate gates

1. **Integrity:** reopen the exact output path; verify page count, dimensions,
   rotation, requested ranges and expected metadata. Check for missing assets and
   encryption that prevents the recipient's intended use. A nonempty file or an
   engine exit code of zero is insufficient. A syntax checker can find structural
   problems but cannot establish content/semantic correctness.
2. **Content:** reconcile important text, numbers, table rows, formulas/results,
   references, figures and selected pages to the source. Check actual hyperlinks
   and required bookmarks. Extract text where appropriate; an image-only document
   needs visual checks or a separate OCR workflow. Never present OCR guesses as
   exact source text. Inspect any conversion warnings and explain actual losses.
3. **Visual:** render every page of the final PDF, inspect at readable resolution
   and zoom into dense regions. Check all layouts, including first/last pages,
   section changes, table breaks and overflow cases. A contact sheet helps find
   missing/blank pages but does not replace readable page inspection. Fix and
   rerender changed output; record the final file hash so evidence matches delivery.
4. **Conditional requirements:** for required PDF/A/PDF/UA, validate the selected
   profile and retain the result. For accessibility, inspect semantics, reading
   order and actual usability as well as automation. A profile flag or tag-tree
   presence is not a compliance certificate.

Use [inspect_pdf.py](../scripts/inspect_pdf.py) for a limited machine-readable
inventory and explicit page/text/link expectations. It does not render, run OCR,
test links over the network, certify accessibility or prove visual correctness.
Its successful checks are only one part of gates 1 and 2. Run an available renderer
for gate 3; if none is available, mark visual verification incomplete.

## Content and layout checklist

| Area | Inspect |
| --- | --- |
| Page geometry | Intended size/orientation, margins, no accidental blanks/cropping |
| Typography | Readable size, actual embedded/substituted fonts, accents, symbols, CJK/RTL shaping when used |
| Flow | Headings with following content, running headers/footers, page numbering, sensible breaks |
| Tables | Repeated headers, complete rows/columns, units, totals, missing vs zero, no tiny fit-to-page text |
| Code | Indentation, long-line wrapping, characters, continuation markers, complete listing |
| Graphics | Sharpness, aspect ratio, vector behavior where expected, labels/legends and source captions |
| Links/references | Correct embedded destination, descriptive text, citations and bibliography, internal destinations |
| Office export | Intended sheets/slides/ranges, hidden/comment/notes policy, fields and formulas |
| Scans/images | Order, rotation, transparency, page size, OCR scope if requested |

Text extraction may succeed when glyphs render incorrectly. Inspect representative
phrases in every font/script/weight used. If a font/subsetting issue or target-viewer
discrepancy is suspected, render with a second engine or check the intended viewer.
Do not claim universal viewer compatibility from one renderer.

Use `pdffonts` as an inventory of embedded fonts when available; font presence or
embedding alone does not establish correct shaping, glyph coverage or reading order.
Inspect the actual glyphs. Preserve enough font provenance to regenerate legally.

## Chart export contract

A PDF chart is a static snapshot of an interactive visualization. Retain:

- the principal question, title, source/revision, units and metric definitions;
- applicable time range/timezone, population, denominator and filters;
- visible series, sort/aggregation/scale decisions and missing/uncertain values;
- the exact state shared by chart, details/caption, summary and accompanying table;
- a usable interactive companion file, or a real authorized link to it;
- a concise description and readable data equivalent appropriate to the content.

Wait for the intended view to render before capture. Give the snapshot a meaningful
label, such as “Q2, all regions, EUR; captured 2026-12-01,” where those details are
true. Never invent a date, filter, value or companion URL. Export visible data
deliberately; do not capture a half-transitioned chart or silently change denominators.

Print output cannot retain web hover, filtering, brushing, zooming or JavaScript
event behavior. Hyperlinks and PDF form fields are separate features. They do not
satisfy the interactive-chart requirement. Prefer vectors when faithful, but keep
the runnable companion even if a high-resolution image is the only supported
snapshot route. Do not publish private chart data to obtain a link without authority.
For an offline delivery, name the companion and its launch instructions explicitly.

## Accessibility and archival profiles

Plan required semantics in the source: title/language, headings, logical reading
order, meaningful links, table headers, image/chart descriptions and usable text.
The exporter must preserve appropriate structure. Verify the saved document rather
than inferring capabilities from the source markup or an export option.

PDF/A concerns archival constraints; PDF/UA concerns accessibility. Select the
exact profile required by the recipient. Do not assume one implies the other.
An exporter supporting a profile can still create an invalid document for given
content/options. Keep the validator's version, selected profile and actual report.

veraPDF can validate machine-verifiable rules for supported profiles. Human review
is still necessary for meaning, alternative descriptions, reading order and actual
accessibility. Use scoped wording: “passed the selected automated profile; human
checks completed/not completed.” Ordinary ReportLab output must not be assumed
tagged or PDF/UA-capable because separate commercial documentation describes those
features. Tag-tree presence in the helper is only an observation.

Do not flatten existing interactive forms, alter signed documents or remove access
restrictions as an incidental conversion choice. Those operations need a separately
scoped workflow and appropriate authority; this skill's creation task does not
infer them.

## Bounded reporting

State which engine/version ran, which output was checked and what each check proves.
Separate process success, structural/content checks, page inspection and standards
or assistive-technology review. Mark unavailable checks as unavailable, not passed.
Report visual defects and fixable losses before calling the PDF ready.

For a large document, automate content/range reconciliation and use page images
to inspect every final page. If only a sample was inspected, disclose the scope;
sampling does not meet this skill's complete visual-verification condition.
Evidence should be concise and reproducible, not a transcript of every command.
