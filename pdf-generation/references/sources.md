# Primary sources

Reviewed for this skill on 2026-12-01. These references document routing and
capability boundaries; they are not dependencies and do not imply every route was
executed here. Consult the actual installed version when behavior differs.

| Area | Primary documentation | What it supports |
| --- | --- | --- |
| ReportLab layout | [Platypus](https://docs.reportlab.com/reportlab/userguide/ch5_platypus/) and [tables](https://docs.reportlab.com/reportlab/userguide/ch7_tables/) | Flowing documents, pagination and table behavior |
| ReportLab fonts | [Fonts](https://docs.reportlab.com/reportlab/userguide/ch3_fonts/) | Font registration and character coverage |
| ReportLab accessibility boundary | [PDF accessibility](https://docs.reportlab.com/pdf-accessibility/) | Distinguish commercial tagging capabilities from ordinary available output |
| Browser print | [Playwright page.pdf](https://playwright.dev/docs/api/class-page#page-pdf) | Print media, margins, backgrounds, paper size, tagging/outline options |
| Static HTML | [WeasyPrint architecture](https://doc.courtbouillon.org/weasyprint/stable/going_further.html) and [API/features](https://doc.courtbouillon.org/weasyprint/stable/api_reference.html) | Static rendering without JavaScript; supported formats/CSS |
| Specialized PDF output | [WeasyPrint common uses](https://doc.courtbouillon.org/weasyprint/stable/common_use_cases.html#generate-specialized-pdfs) | PDF variants still require verification |
| Markdown and engines | [Pandoc manual](https://pandoc.org/MANUAL.html#option--pdf-engine) | Explicit PDF backend selection, templates and resource handling |
| Pandoc standards | [Accessible PDFs and archiving](https://pandoc.org/MANUAL.html#accessible-pdfs-and-pdf-archiving-standards) | Profile support and validation limits |
| Office command line | [LibreOffice startup parameters](https://help.libreoffice.org/latest/en-GB/text/shared/guide/start_parameters.html) | Headless conversion and a separate user installation |
| Office PDF settings | [LibreOffice PDF export parameters](https://help.libreoffice.org/latest/en-US/text/shared/guide/pdf_params.html) | Format filters, ranges, notes, tagged output and SinglePageSheets behavior |
| Raster images | [img2pdf upstream](https://gitlab.mister-muffin.de/josch/img2pdf) | Lossless/direct embedding where supported, page size and image handling |
| SVG | [CairoSVG documentation](https://cairosvg.org/documentation/) | Static vector conversion and limitations for fonts, scripting and effects |
| SVG CLI | [Inkscape manual](https://inkscape.org/doc/inkscape-man.html) | PDF export area and command options |
| Typesetting | [Typst PDF reference](https://typst.app/docs/reference/pdf/) and [accessibility guide](https://typst.app/docs/guides/accessibility/) | Source semantics and selected output standards |
| TeX execution | [TeX Users Group shell-escape guidance](https://www.tug.org/mactex/Adding-Fonts-and-Restricted-Shell-Escape.pdf) | Shell escape is an execution capability, not a routine conversion requirement |
| Notebooks | [nbconvert usage](https://nbconvert.readthedocs.io/en/latest/usage.html) and [installation](https://nbconvert.readthedocs.io/en/latest/install.html) | PDF versus WebPDF dependencies; execution is a separate operation |
| PDF extraction | [pypdf extraction](https://pypdf.readthedocs.io/en/stable/user/extract-text.html) | Text extraction limitations and absence of OCR |
| Structural checks | [qpdf command manual](https://github.com/qpdf/qpdf/blob/main/manual/cli.rst) | Syntax checks do not prove semantic/page-content correctness |
| Standards validation | [veraPDF validation](https://docs.verapdf.org/validation/) | Supported profiles and machine-verifiable PDF/UA scope |

The skill's instructions, examples and checklists are independently authored.
The chart companion rule is this skill collection's delivery requirement, not a
claim that a PDF standard mandates web interactivity. No third-party templates,
fonts or document assets are redistributed in this folder.
