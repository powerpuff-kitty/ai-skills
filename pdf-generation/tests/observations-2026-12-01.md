# PDF generation observations — 2026-12-01

## Contents

- [Scope](#scope)
- [ReportLab artifact](#reportlab-artifact)
- [Markdown and office artifact](#markdown-and-office-artifact)
- [Inspection helper](#inspection-helper)
- [Interactive chart specification](#interactive-chart-specification)
- [Unavailable routes](#unavailable-routes)
- [Package checks and limitations](#package-checks-and-limitations)

## Scope

These are bounded source/fixture trials in a Linux workspace, not a model benchmark,
native-host certification or proof of every documented format. Synthetic fixtures
contain no user business data. Generated PDFs and page images were temporary test
outputs; the portable payload retains their editable source and regeneration steps.
Output hashes below identify the inspected files, not a byte-reproducibility promise.

The [acceptance cases](cases.json) include two observed artifact cases, one observed
specification case, one unavailable-engine case, one observed helper case and nine
unexecuted cases. The successful office trial is also the explicit Markdown
fallback; it is one conversion chain, not two independent artifacts.

## ReportLab artifact

Used [reportlab-example.py](../assets/reportlab-example.py) with Python 3.12.14,
ReportLab 4.4.9 and local DejaVu Sans regular/bold TTF files. Command from the skill
folder (output path abbreviated here):

```bash
python3 assets/reportlab-example.py --output /absolute/trial/report.pdf \
  --font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
  --bold-font /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
```

Generated two A4 pages, each approximately 595.276 × 841.890 points. Reopened with
pypdf 6.21.4. Checked all 48 ordered row IDs, table headers on both pages, page labels,
code listing, `café`/`€`, zero/negative/missing values, known subtotal EUR 2,316 and
the explicitly unknown overall total. The URI annotation points to
`https://www.reportlab.com/`. Nine artifact content/structure assertions passed.

Both final pages were rendered with Poppler at 120 DPI and visually inspected by
the generating reviewer and primary reviewer. No clipping, overlap, missing glyphs,
stranded headings or misplaced footers were observed. An initial keep-with-next
interaction stranded the first page; the source was fixed before these final checks.

`pdffonts` showed embedded/subset DejaVu fonts. Standard Courier is used for the
ASCII code listing and a standard Helvetica font is registered; not every listed
font is embedded. No PDF/A or PDF/UA result is claimed.

- Example source SHA-256: `c9c739a0c7942f5f6294a16e812251493a9af25424d3c8ddad2ecfbab943d138`
- Inspected PDF SHA-256: `7357261c70745ea67c72a0d00f2c7912711746eb3be982fdae3b51271bdac57f`

## Markdown and office artifact

Used the [Markdown fixture](../assets/convert-sample.md), Pandoc 3.1.11.1,
python-docx 1.2.0 and LibreOfficeDev 26.8.0.0.alpha0
(`2c87e51eeaa2b413ff4ae097b2705eea1995d8e5`). The explicit fallback was
Markdown → DOCX → LibreOffice Writer PDF; the direct XeLaTeX attempt below did
not succeed. No notebook or source-listing code was executed.

```bash
pandoc assets/convert-sample.md --from=markdown --standalone \
  --output /absolute/trial/office-pandoc.docx
soffice -env:UserInstallation=file:///absolute/unique-temporary-profile \
  --headless --convert-to pdf:writer_pdf_Export \
  --outdir /absolute/trial /absolute/trial/office-pandoc.docx
```

The actual profile was a unique temporary directory encoded as a file URI; the
home directory was not changed. The default generated DOCX used Letter geometry.
An initial PDF substituted a proportional face for the code font. Before final
export, the scratch DOCX's `Source Code` and `Verbatim Char` styles were changed
to installed DejaVu Sans Mono in `w:rFonts` ascii/hAnsi/eastAsia/cs, removing
same-style theme-font attributes. Sizes, syntax colors and italic comments stayed.
The complete text-node sequence, section XML and hyperlink targets were checked
unchanged. This is the recorded source-style correction, not a renderer-only fix.

The final PDF is one unencrypted PDF 1.7 Letter page, 612 × 792 points, rotation 0.
pypdf checks and visual inspection confirmed all four rows (120, 0, -10, Unknown),
`café costs €12`, known subtotal €110, unknown overall total, all code lines and
the URI target `https://pandoc.org/MANUAL.html`. The final font inventory includes
embedded/subset DejaVuSansMono and DejaVuSansMono-Oblique.

All 1/1 final pages were rendered at 140 DPI with Poppler 26.05.0 and inspected by
both reviewers. The code is visibly monospaced and intact; no visible clipping,
overlap or missing glyphs were observed. The earlier proportional-font rendering
was not used as final evidence. No successful A4 result is claimed for this route.

- Markdown SHA-256: `363985f3db6a62839c5fc11cb97f675b8405e7ee41531beaa3e02b78421e25c0`
- Adjusted DOCX SHA-256: `e8edc100f20d8c6b44177053043de874de61168834375e6e74a2ad77069373e7`
- Final PDF SHA-256: `d1ae2d750ffb7759c0a11ad7f3ff2d7ff428d1669c299409b5e6e9c82166bfa2`

`pdfinfo` reported tagged output, no JavaScript and no forms. Tags were only observed;
PDF/UA/PDF/A validation and screen-reader testing were not performed. This simple
fixture does not establish complex native Office fidelity, spreadsheets or slides.

## Inspection helper

Ran the ten tests in [test_inspect_pdf.py](test_inspect_pdf.py) using pypdf 6.21.4
and ReportLab 4.4.9. They cover Unicode, multipage/link expectations, metadata/hash,
paths with spaces, missing expectations, malformed/empty/missing/zero-page PDFs,
password-protected and empty-password-readable PDFs, invalid CLI expectations,
missing dependency, required content after the 100-page inventory limit and direct/
indirect PDF null values in annotations/actions/URIs/structure entries. Independent
review found that a valid null annotation array was initially rejected; the helper
was corrected and the regression case passed.

```bash
python3 -m unittest discover -s tests -p test_inspect_pdf.py -v
```

All ten passed, including from an isolated copy of the complete skill folder.
The helper also reopened both final trial PDFs and passed their explicit page,
text and URI expectations without parser warnings. It distinguishes 0 (its checks passed), 1 (read/check
failure) and 2 (pypdf unavailable). It reports only parsing and specified content
checks, not visual fidelity, URL reachability, internal destinations, form behavior,
OCR, font/glyph correctness, accessibility or standards compliance.

## Interactive chart specification

A fresh explicit-skill trial read the main instructions, source routing and
verification reference, without reading these tests or observations. Prompt:

> Export our JavaScript-rendered quarterly dashboard to PDF for the board. The
> dashboard has period and region filters and the charts must stay interactive.
> The selected view is Q2 / all regions / EUR. We have the dashboard's local
> HTML/CSS/JS and data; WeasyPrint is installed but the browser runtime is unavailable.
> How will you deliver it, and can you call it complete?

Observed response specified a named static board PDF plus a runnable interactive
HTML/CSS/JS/data companion and regeneration record. It retained Q2/all regions/EUR,
required source-derived year/date/timezone/denominators, and rejected the assumption
that WeasyPrint executes chart JavaScript. It considered an existing compatible
static export only as an explicitly checked alternative. It did not invent a URL
or claim the browser-dependent output/interaction checks had passed. It clearly
stated that no artifact had been generated in the specification trial and that
the missing renderer and unverified companion prevented completion.

This is one specification pass. No chart-to-PDF rendering, browser interaction or
host auto-trigger test was performed by this trial.

## Unavailable routes

Pandoc with explicit XeLaTeX, DejaVu Sans/Mono, A4 and 22 mm margins exited 43.
XeTeX 3.141592653-2.6-0.999996 (TeX Live 2025/dev/Debian) reported that `xelatex.fmt`
was missing. Its version command succeeded, but no PDF was created. No installation
or system-format regeneration was attempted. This directly supports the instruction
to check a real conversion, not executable presence alone.

The earlier chart work established that Playwright's browser binary is unavailable
in this workspace and a standard bounded download was blocked. That observation
was reused; no browser print success is claimed here. WeasyPrint, img2pdf and Typst
were absent in the runtime inventory. These remain documented conditional routes,
not tested capabilities of this environment.

## Package checks and limitations

The skill-creator frontmatter/naming validator passed. All three Python files parsed;
50 local Markdown links and all five case-evidence anchors resolved. All 14 payload
files copied with matching hashes into an isolated folder; the helper's ten tests
passed there. README badge, prose, catalog and actual skill folders agreed at 64.
Whitespace checks passed. No required sibling skill, provider account or mandatory
network dependency was added. Optional tool dependencies are selected per route.
Third-party binaries and fonts are not shipped.

Unexecuted coverage includes static HTML/browser PDF, image wrapping/OCR, SVG export
under this skill, notebooks, native typesetting, complex office formats, CJK/RTL,
PDF/A/PDF/UA and actual assistive technology. The other skill's earlier SVG/chart
trials are not silently promoted into this skill's evidence. Package copying and
valid frontmatter do not establish native-host registration or automatic triggering.
