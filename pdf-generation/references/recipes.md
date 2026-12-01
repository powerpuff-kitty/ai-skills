# Generation recipes

## Contents

- [Use and dependency checks](#use-and-dependency-checks)
- [Programmatic PDF](#programmatic-pdf)
- [Markdown and explicit fallback](#markdown-and-explicit-fallback)
- [Office export](#office-export)
- [HTML and browser print](#html-and-browser-print)
- [Images, SVG and existing projects](#images-svg-and-existing-projects)
- [Inspect and render](#inspect-and-render)

## Use and dependency checks

Commands are patterns to adapt to the requested source and installed versions.
Paths beginning `/absolute/` are placeholders. Run skill-relative examples from
this skill folder, or resolve them relative to its actual installation. Quote
paths and use structured subprocess arguments when constructing commands.

Check only the route's dependencies. A package or `--version` response does not
prove the runtime is complete: browsers need a browser binary; XeLaTeX needs its
format/package data; office tools need usable fonts. Run a bounded representative
conversion and verify its saved artifact. Do not silently substitute engines or
interpret a missing tool as a passed check. Use approved installation mechanisms
only if needed; these recipes do not install dependencies.

## Programmatic PDF

The [synthetic example](../assets/reportlab-example.py) uses ReportLab/Platypus,
local regular/bold TTF fonts and no network resources:

```bash
python3 assets/reportlab-example.py --output /absolute/output/report.pdf
```

Use `--font /absolute/fonts/regular.ttf --bold-font /absolute/fonts/bold.ttf` to
pin the actual pair. Automatic discovery is a convenience; record the chosen paths
and versions for regeneration. The script requires ReportLab. It prints generation
facts, not a visual-validation result. Keep its missing total unknown, rather than
converting the missing amount to zero. Adapt style and content to the actual task.

## Markdown and explicit fallback

With a working Pandoc/XeLaTeX installation and the named fonts:

```bash
pandoc assets/convert-sample.md --from=markdown --standalone \
  --pdf-engine=xelatex --pdf-engine-opt=-no-shell-escape \
  -V 'mainfont:DejaVu Sans' -V 'monofont:DejaVu Sans Mono' \
  -V 'papersize:a4' -V 'geometry:margin=22mm' \
  --output /absolute/output/report.pdf
```

Preserve project templates, bibliography and figures. For HTML/CSS-oriented output,
select a compatible HTML PDF engine and print stylesheet deliberately. An engine
change is a new conversion with new layout checks.

If the direct PDF engine is unavailable, an explicit alternative is Markdown to
DOCX with Pandoc, then office export. This has different pagination and styles:

```bash
pandoc assets/convert-sample.md --from=markdown --standalone \
  --output /absolute/work/report.docx
```

Prefer the project's `--reference-doc /absolute/templates/reference.docx` when
available. Check its paper size, heading styles and code fonts. A missing default
font can turn a code listing proportional; set the actual `Source Code` and
`Verbatim Char` styles to an installed monospace face when applicable, save the
editable DOCX, then export and inspect it. Do not claim identical typesetting to
the failed direct engine. The [fixture](../assets/convert-sample.md) is synthetic
and includes Unicode, missing/zero/negative values, a listing and a real link.

## Office export

Use the native source/export flow when available. This Python pattern isolates
LibreOffice's profile and creates a fresh destination for a Writer document:

```python
from pathlib import Path
import shutil
import subprocess
import tempfile

source = Path('/absolute/input/report.docx').resolve()
destination = Path('/absolute/output/new-conversion')
destination.mkdir(parents=True, exist_ok=False)
engine = shutil.which('soffice') or shutil.which('libreoffice')
if not engine:
    raise RuntimeError('LibreOffice executable unavailable')
with tempfile.TemporaryDirectory(prefix='pdf-office-') as profile:
    subprocess.run([
        engine, '-env:UserInstallation=' + Path(profile).resolve().as_uri(),
        '--headless', '--convert-to', 'pdf:writer_pdf_Export',
        '--outdir', str(destination), str(source),
    ], check=True, timeout=60)
pdf = destination / (source.stem + '.pdf')
if not pdf.is_file() or pdf.stat().st_size == 0:
    raise RuntimeError('Expected PDF was not created')
# Reopen, reconcile content, render and inspect the saved file next.
```

Choose a suitable time limit for the document and keep diagnostics. The fresh
destination prevents mistaking an old PDF for a new result. Use `calc_pdf_Export`
for spreadsheets and `impress_pdf_Export` for slides where appropriate. Apply
explicit range/notes options from the installed version's documentation. Preserve
the intended print areas and hidden-content policy; do not enable
`SinglePageSheets` as a generic “fit” fix. Do not override the user's home directory.

## HTML and browser print

For compatible static HTML and an installed WeasyPrint runtime:

```python
from weasyprint import HTML
HTML(filename='/absolute/source/report.html').write_pdf('/absolute/output/report.pdf')
```

For `HTML(string=...)`, set the correct `base_url` for assets. WeasyPrint does not
run application JavaScript. A client-rendered chart needs a browser or a faithful
already-rendered static representation with the interactive companion retained.

For an existing approved browser-rendering flow, the following is a Playwright
fragment after loading the source and reaching the application's explicit ready
condition. It assumes an available Chromium runtime and a prepared `page`:

```javascript
await page.emulateMedia({ media: 'print' });
// First await the app's own signal that data, chart state and print layout are ready.
await page.evaluate(async () => {
  await document.fonts.ready;
  await Promise.all([...document.images].map(image => image.decode()));
});
await page.pdf({
  path: '/absolute/output/report.pdf',
  format: 'A4', printBackground: true, preferCSSPageSize: true,
  margin: { top: '18mm', right: '16mm', bottom: '18mm', left: '16mm' }
});
```

Use the application's readiness deadline; failures/timeouts remain failures.
Images decoding and font loading do not establish that asynchronous charts are
ready. If print media changes layout/state, wait for that final state too. Set CSS
`@page` and CLI/page options coherently; CSS page size can override `format` here.
Do not assume `networkidle` alone is enough. Configure tagging/outlines only when
supported and needed, then verify the resulting semantics separately. Browser
printing creates a static snapshot, not an interactive PDF chart.

## Images, SVG and existing projects

When installed and compatible with the sources, explicit image ordering and fit:

```bash
img2pdf /absolute/input/page-001.jpg /absolute/input/page-002.jpg \
  --pagesize A4 --fit into --output /absolute/output/scans.pdf
```

Confirm DPI/orientation and multiframe handling. This wraps images; it does not
perform OCR. For SVG, keep the page/viewBox and fonts deliberate:

```bash
inkscape /absolute/input/figure.svg --export-area-page \
  --export-type=pdf --export-filename=/absolute/output/figure.pdf
```

Inspect text, filters, clipping and linked resources; complex SVG behavior is not
universally supported. CairoSVG is another conditional route, not a browser.

For existing Typst/LaTeX sources, use the project's declared compiler/build, not
an invented universal command. Record versions and necessary bibliography passes.
For stored notebook output, one conditional route is:

```bash
jupyter nbconvert /absolute/input/report.ipynb --to pdf \
  --output report --output-dir /absolute/output
```

It requires the relevant LaTeX toolchain. `--to webpdf` requires a browser instead.
Neither example requests cell execution; do not add `--execute` incidentally.

## Inspect and render

With pypdf installed, the helper's checks can be made explicit:

```bash
python3 scripts/inspect_pdf.py /absolute/output/report.pdf \
  --expect-pages 2 --require-text 'Synthetic café ledger' \
  --require-text 'Total: unknown' --require-url 'https://www.reportlab.com/'
```

The helper emits bounded JSON and exits 0 for its stated checks passing, 1 for
input/read/check failures and 2 for an unavailable pypdf dependency. It scans every
page; the inventory lists at most 100 pages and 100 distinct URI targets with
omission counts. It normalizes Unicode/whitespace for phrase checks, does not print
document text, and does not retrieve any URL. A passing result is not full PDF QA.

```bash
pdfinfo /absolute/output/report.pdf
pdffonts /absolute/output/report.pdf
pdftoppm -r 144 -png /absolute/output/report.pdf /absolute/review/page
```

Create the review directory first. Inspect every rendered page at readable size,
including code, Unicode, page breaks and links' visible text. Recheck the final
file after changes. See [verification](verification.md) for all completion gates.
