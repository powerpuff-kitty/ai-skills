# Multilingual and long-document export

Start from the actual source language, script, locale, font rights and target
renderer. A font name or Unicode string in a source file does not establish glyph
coverage, shaping, reading order or PDF text extraction. Keep the editable source
and route/version alongside the final PDF. Use office-native export for a DOCX
layout when that route meets the target requirements; use a shaping-capable engine
for complex scripts, and verify its installed dependencies before committing to it.

## Worked editable fixture

The [source generator](../assets/multilingual-example.py) writes a synthetic DOCX
with English, French, Japanese and Arabic samples in regular/bold, a link and a
70-row ledger. It requires python-docx and names DejaVu Sans, Noto Sans CJK JP and
Noto Naskh Arabic. Confirm those actual font files are available; substitution must
be recorded, not silently counted as success. The generator does not fetch fonts,
export PDF, translate supplied documents or certify language quality.

```bash
python3 assets/multilingual-example.py --output /absolute/work/multilingual.docx
```

Export that source using the isolated-profile [office recipe](recipes.md#office-export).
Then use the [inspection helper](../scripts/inspect_pdf.py), extract text to check
each `ROW-001` through `ROW-070` once, inspect page count and URI annotations, and
render every page. Check each continuing table page has its repeated header and
consistent columns. Row 017 remains missing, row 018 zero, row 019 negative and
the total unknown. Never infer a grand total by dropping the missing row.

For script inspection, compare source and rendered representative text in each
weight, including Arabic joining/direction and Japanese glyphs. Examine the actual
extracted logical text separately; a visually correct Arabic line can have a
different extraction order. Do not equate an English substring pass with successful
complex-script rendering. Retain the difference and use a second renderer or a
capable font/shaping path if a discrepancy matters to search/accessibility.

## Other source routes

Markdown can use an approved Pandoc template then a named PDF engine or explicit
DOCX/office fallback. Set language, code font and table layout in the retained
source/template; changing engines changes pagination. For HTML, test the actual
print layout, async readiness and font loading. For programmatic reports, use
flowing layout primitives and repeated headers instead of manually guessing each
page break. Code listings are escaped content unless execution was requested.

Keep footnotes with their references, split lengthy tables without losing headers,
avoid fixed row heights that clip scripts, and test long names/URLs rather than
shrinking body text indiscriminately. Check first/last rows on every page, consecutive
record identities and unintended blank pages. PDF/A and PDF/UA each require their
own exact-profile validation; neither a font-embedding flag nor this fixture proves
conformance. The [observed conversion](../tests/observations-multilingual-2026-12-01.md)
records actual checks and remaining limits.
