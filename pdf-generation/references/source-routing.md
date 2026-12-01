# Source routing

## Contents

- [Choose the source route](#choose-the-source-route)
- [Generated documents and source listings](#generated-documents-and-source-listings)
- [HTML and Markdown](#html-and-markdown)
- [Office documents](#office-documents)
- [Images, vectors and scans](#images-vectors-and-scans)
- [Typesetting and notebooks](#typesetting-and-notebooks)
- [Requirements that change the route](#requirements-that-change-the-route)

## Choose the source route

Use an existing project generator when it satisfies the task. The following are
candidate routes, not guaranteed installed dependencies or equivalent renderers.

| Source / intent | Candidate route | Resolve before generation |
| --- | --- | --- |
| New programmatic report, invoice or table | ReportLab/Platypus; existing project PDF library | Flow/pagination, fonts, repeated headers, totals, tagging capability if required |
| Existing JavaScript web page, dashboard or chart | Browser print, e.g. available Playwright Chromium | App readiness, chosen state, fonts/images, print media and pagination |
| Static HTML/CSS template | WeasyPrint or compatible browser print | Supported CSS, base URL, local resources, page rules, no assumed JavaScript execution |
| Markdown and structured prose | Pandoc plus an explicit installed PDF engine | Engine/template, math, citations, code wrapping, fonts, relative assets |
| DOCX/ODT | Native export or LibreOffice Writer export | Tracked changes, comments, fields, page breaks, fonts and linked resources |
| XLSX/ODS | Native export or LibreOffice Calc export | Selected sheets, print areas, scaling, formulas, hidden content and page count |
| PPTX/ODP | Native export or LibreOffice Impress export | Slides, notes, hidden slides, orientation and loss of motion/media |
| PNG/JPEG/TIFF/scans | img2pdf or an available image-to-PDF pipeline | Order, frames, orientation, physical size, DPI and OCR requirements |
| SVG | Compatible vector PDF exporter, e.g. Inkscape/CairoSVG | Fonts, external resources, filters/clipping and vector fidelity |
| Typst/LaTeX project | Existing source compiler and build configuration | Fonts, packages, bibliography, asset paths and selected PDF profile |
| Jupyter notebook | nbconvert PDF or WebPDF route | Stored vs newly executed outputs, engine availability, large outputs |
| Code shown in a PDF | Escaped source listing via HTML/Pandoc/typesetting | Indentation, wrapping, optional line numbers; no execution required |

An existing PDF requiring merge, redaction, form filling, encryption or signature
changes needs a separate scoped workflow. Do not rasterize it as a generic repair.

## Generated documents and source listings

For flowing ReportLab documents, use Platypus paragraphs, tables and document/page
templates instead of positioning every line manually. Set explicit table widths
and repeat header rows; decide how oversized rows should split. A canvas is useful
for controlled drawings and running page elements. Register actual fonts that
cover the characters; include styles used by the document. Confirm their license
permits the requested embedding/distribution.

The ReportLab [example](../assets/reportlab-example.py) demonstrates synthetic data,
Unicode, a multipage table, a code listing and a real link. It is not a production
template, a tagging implementation or a compliance certificate. Ordinary installed
ReportLab should not be assumed to provide its separately documented commercial
accessibility features.

“Turn this Python file into a PDF” normally means a source listing unless context
clearly requests executing a generator. Escape code in HTML/XML text contexts;
preserve indentation and distinguish visual wrapping from changed source lines.
Never execute arbitrary uploaded code to discover what it would print.

## HTML and Markdown

A browser can render a web application's JavaScript before printing. Wait for a
task-specific ready condition, font loading, completed images and chart rendering;
`networkidle` by itself is not a general application-readiness contract. Freeze the
chosen data/view state and disable transient controls/animations in the print view.
Choose print or screen media deliberately; browser PDF commonly uses print CSS.
Set paper size/margins/backgrounds and CSS page-size preference explicitly.

WeasyPrint is a static renderer. It does not execute the JavaScript that creates
a chart or fills a client-rendered report. Provide already rendered compatible
HTML/SVG or select a browser route. Check the actual engine's CSS support. Set a
base URL for in-memory HTML so local images/styles resolve, and avoid unexplained
fetching of private or third-party resources.

Pandoc is a converter with several PDF backends. Record the chosen engine rather
than relying on a machine's default. LaTeX, HTML/CSS and Typst routes interpret
templates/styles differently; a fallback must be checked as a new output. Preserve
bibliography/CSL files, figures and language settings. A Markdown-to-PDF command
alone does not demonstrate that math, syntax highlighting or long tables fit.

## Office documents

Inspect the source in its native format before conversion. Reuse its layout unless
the user requests redesign. A headless LibreOffice process can export files but
does not guarantee identical pagination to another office suite.

- **Documents:** identify whether tracked changes and comments should appear;
  verify section breaks, headers/footers, page fields, citations and substituted fonts.
- **Spreadsheets:** record sheets and print ranges, orientation, repeating rows,
  scale-to-page settings and totals. Distinguish stale cached values from results
  calculated by the chosen engine; do not refresh external connections silently.
  Preserve formula semantics and report unsupported-function differences.
- **Presentations:** decide slide/notes/handout mode and inclusion of hidden slides.
  Check crops, fonts, speaker notes, links and wide slide geometry. Animations,
  embedded video and transitions become static/lost features, not working controls.

Do not routinely enable LibreOffice `SinglePageSheets`: it can ignore print ranges
and include hidden sheets. Select export filters/options based on the source.
Use a unique temporary user profile to avoid collisions with another running
office session. Do not overwrite or repurpose the user's home/profile directory.

## Images, vectors and scans

For raster images, decide each file's page order, EXIF orientation, frame handling,
page size and fit policy. An image's pixel dimensions alone do not establish its
intended paper size. Prefer direct/lossless embedding when the selected converter
supports the format. Avoid arbitrary upscaling or forced JPEG recompression of text.
Check transparent regions against the intended background and do not crop silently.

For SVG, use a compatible vector exporter and inspect filters, masks, clipping,
linked assets and text shaping. Scripting, animation and interactive behavior are
not preserved by static SVG-to-PDF conversion. Prefer text/vectors to screenshots
when they remain faithful; disclose rasterization required for unsupported effects.

Wrapping scanned pages in a PDF does not make their text searchable. OCR is a
separate requested operation with language, accuracy and review requirements.
Keep the original image visible when adding a text layer and verify representative
text, numbers, page order and rotations; extracted OCR is not source authority.

## Typesetting and notebooks

Respect an existing Typst/LaTeX build and its fonts, included files and bibliography.
Use the project compiler and required passes; do not enable unrestricted shell
escape or execute included scripts as a generic workaround. Review compilation
warnings and the final pages. Exact output can depend on tool/font versions;
record them without promising byte-identical builds unless tested.

For notebooks, `nbconvert --to pdf` uses a LaTeX route, while `--to webpdf` requires
a browser route. Inspect stored outputs first. Exporting an `.ipynb` does not
authorize executing cells, accessing credentials or refreshing source data.
If execution is requested, keep it a separately recorded step. Check wide tables,
long output, code wrapping and static replacements for interactive widgets.

## Requirements that change the route

Select a capable exporter before starting when tagged structure, a specific PDF/A
or PDF/UA profile, exact print production settings or a small size limit is required.
Do not add a compliance label or compress destructively after the fact to conceal
an unsuitable route. Preserve the editable source while making a checked variant.
Use the [verification gates](verification.md) and report any untested requirement.
