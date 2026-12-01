#!/usr/bin/env python3
"""Build a synthetic, paginated PDF report with ReportLab.

Requires: reportlab. No network access or source-code execution is performed.
Run with --output report.pdf; use --font and --bold-font to pin Unicode TTFs.
This example does not produce or certify tagged, PDF/UA, or PDF/A output.
"""

from __future__ import annotations

import argparse
import json
from decimal import Decimal
from pathlib import Path
import subprocess
import sys


def find_fonts(regular: Path | None, bold: Path | None) -> tuple[Path, Path]:
    """Use explicit paths first, then a small set of common local font pairs."""
    if bool(regular) != bool(bold):
        raise ValueError("Supply both --font and --bold-font to pin a font family.")
    if regular and bold:
        pairs = [(regular, bold)]
    else:
        pairs = []
        try:
            found = []
            for name in ("DejaVu Sans", "DejaVu Sans:style=Bold"):
                result = subprocess.run(
                    ["fc-match", "-f", "%{file}", name],
                    check=True, capture_output=True, text=True, timeout=5,
                )
                found.append(Path(result.stdout.strip()))
            pairs.append(tuple(found))
        except (OSError, subprocess.SubprocessError):
            pass
        for directory, normal_name, bold_name in (
            ("/usr/share/fonts/truetype/dejavu", "DejaVuSans.ttf", "DejaVuSans-Bold.ttf"),
            ("/usr/share/fonts/truetype/liberation2", "LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf"),
            ("/Library/Fonts", "Arial.ttf", "Arial Bold.ttf"),
            ("C:/Windows/Fonts", "arial.ttf", "arialbd.ttf"),
        ):
            pairs.append((Path(directory) / normal_name, Path(directory) / bold_name))
    for pair in pairs:
        if all(path.is_file() and path.suffix.lower() == ".ttf" for path in pair):
            return tuple(path.resolve() for path in pair)
    raise ValueError(
        "No usable Unicode TTF pair found. Supply --font /path/regular.ttf "
        "and --bold-font /path/bold.ttf, with glyphs for café and € characters."
    )


def build(output: Path, regular: Path, bold: Path) -> dict:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (
        Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle,
    )

    pdfmetrics.registerFont(TTFont("ExampleSans", str(regular)))
    pdfmetrics.registerFont(TTFont("ExampleSans-Bold", str(bold)))
    pdfmetrics.registerFontFamily(
        "ExampleSans", normal="ExampleSans", bold="ExampleSans-Bold",
    )
    for name in ("ExampleSans", "ExampleSans-Bold"):
        glyphs = pdfmetrics.getFont(name).face.charToGlyph
        missing = [character for character in "café€" if ord(character) not in glyphs]
        if missing:
            raise ValueError(f"Font {name} lacks required glyphs: {missing!r}")

    navy, blue, gray = "#17324D", "#24648F", "#516170"
    body = ParagraphStyle(
        "Body", fontName="ExampleSans", fontSize=9, leading=13,
        textColor=colors.HexColor(navy), spaceAfter=8,
    )
    title = ParagraphStyle(
        "Title", parent=body, fontName="ExampleSans-Bold", fontSize=22,
        leading=27, spaceAfter=10,
    )
    heading = ParagraphStyle(
        "Heading", parent=body, fontName="ExampleSans-Bold", fontSize=11,
        leading=15, spaceBefore=12, spaceAfter=6, keepWithNext=True,
    )
    table_heading = ParagraphStyle("TableHeading", parent=heading, keepWithNext=False)
    cell = ParagraphStyle("Cell", parent=body, fontSize=8.2, leading=11, spaceAfter=0)
    numeric = ParagraphStyle("Numeric", parent=cell, alignment=TA_RIGHT)
    code_style = ParagraphStyle(
        "Code", fontName="Courier", fontSize=8, leading=11,
        textColor=colors.HexColor(navy), backColor=colors.HexColor("#F3F6F8"),
        borderPadding=8, spaceAfter=10,
    )

    records = [
        {"id": f"B{index:03d}", "amount": Decimal((index * 37) % 180 - 40)}
        for index in range(1, 49)
    ]
    records[2]["amount"] = None
    records[4]["amount"] = Decimal(0)
    subtotal = sum((row["amount"] for row in records if row["amount"] is not None), Decimal(0))
    missing_count = sum(row["amount"] is None for row in records)

    story = [
        Paragraph("Synthetic café ledger", title),
        Paragraph(
            "PDF generation example · All records below are invented for layout and "
            "validation practice. Values are in EUR; this is not a business report.", body,
        ),
        Paragraph(
            f"<b>Known-value subtotal: € {subtotal:,.2f}</b><br/>"
            f"Total: unknown because {missing_count} of {len(records)} amounts is missing. "
            "Zero is an observed value; negative values are adjustments.", body,
        ),
        Paragraph("Source records", table_heading),
    ]

    data = [["Batch", "Description", "Amount (EUR)", "Status"]]
    for row in records:
        amount = row["amount"]
        description = "Café stock adjustment" if amount is not None and amount < 0 else "Café supplies"
        value = "Unknown" if amount is None else f"€ {amount:,.2f}"
        data.append([
            row["id"], Paragraph(description, cell), Paragraph(value, numeric),
            "Missing" if amount is None else "Observed",
        ])
    table = Table(data, colWidths=[50, 215, 118, 100], repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "ExampleSans"),
        ("FONTNAME", (0, 0), (-1, 0), "ExampleSans-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("LEADING", (0, 0), (-1, -1), 11),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(navy)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor(navy)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F8")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.HexColor(blue)),
    ]))
    story.extend([
        table, Spacer(1, 8),
        Paragraph("Calculation shown as code", heading),
        Paragraph("This listing is printed as text. Exporting a source listing does not require executing it.", body),
        Preformatted(
            'known = [row["amount"] for row in records if row["amount"] is not None]\n'
            'subtotal = sum(known)\n'
            'missing = len(records) - len(known)\n'
            'total = None if missing else subtotal\n'
            '# A missing amount remains unknown; replacing it with zero would falsely imply that all source values are complete.',
            code_style, maxLineLength=88, splitChars=" ", newLineChars="  ",
        ),
        Paragraph("Reproducibility and review", heading),
        Paragraph(
            'Generated with ReportLab Platypus. See the '
            '<link href="https://www.reportlab.com/" color="#24648F">ReportLab project website</link>. '
            "The table repeats its header after a page break. Inspect every rendered page, "
            "then compare extracted values, page count and hyperlink targets with the source. "
            "This example makes no PDF/A or PDF/UA compliance claim.", body,
        ),
    ])

    def page_footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#DCE4EB"))
        canvas.line(doc.leftMargin, 38, A4[0] - doc.rightMargin, 38)
        canvas.setFont("ExampleSans", 8)
        canvas.setFillColor(colors.HexColor(gray))
        canvas.drawString(doc.leftMargin, 25, "SYNTHETIC EXAMPLE · EUR · Unknown values preserved")
        canvas.drawRightString(A4[0] - doc.rightMargin, 25, f"Page {doc.page}")
        canvas.restoreState()

    output.parent.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(
        str(output), pagesize=A4, rightMargin=50, leftMargin=50,
        topMargin=46, bottomMargin=52, title="Synthetic café ledger",
        author="PDF generation example", subject="Synthetic records; unknown total; EUR",
    )
    document.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
    return {
        "output": str(output), "font": str(regular), "bold_font": str(bold),
        "records": len(records), "known_subtotal_eur": str(subtotal),
        "missing_amounts": missing_count, "total_eur": None,
        "validation": "Generated only; inspect the saved PDF and rendered pages separately.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--font", type=Path, help="Unicode regular TTF; pair with --bold-font")
    parser.add_argument("--bold-font", type=Path, help="Unicode bold TTF; pair with --font")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.suffix.lower() != ".pdf":
        parser.error("--output must end in .pdf")
    try:
        regular, bold = find_fonts(args.font, args.bold_font)
        result = build(output, regular, bold)
    except (OSError, ValueError, ImportError) as error:
        print(f"Cannot build PDF: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
