#!/usr/bin/env python3
"""Author a synthetic multilingual DOCX fixture for native office PDF export.

Requires python-docx. This writes editable source, not a verified PDF. Pin installed
fonts and inspect final output with your actual office renderer. No network use.
"""
import argparse
import json
from pathlib import Path
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


def font(run, family, *, rtl=False, bold=False):
    run.font.name = family
    run.bold = bold
    properties = run._element.get_or_add_rPr()
    fonts = properties.rFonts
    for key in list(fonts.attrib):
        if key.endswith("Theme"):
            del fonts.attrib[key]
    for script in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn("w:" + script), family)
    if rtl:
        element = OxmlElement("w:rtl")
        properties.append(element)
        if bold:
            properties.append(OxmlElement("w:bCs"))
        element = OxmlElement("w:szCs")
        element.set(qn("w:val"), "26")
        properties.append(element)


def main(output):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = Inches(.7)
    section.left_margin = section.right_margin = Inches(.8)
    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = "DejaVu Sans", Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    for style in doc.styles:
        for border in style.element.findall(".//" + qn("w:pBdr")):
            border.getparent().remove(border)
        fonts = style.element.find(".//" + qn("w:rFonts"))
        if fonts is not None:
            for key in list(fonts.attrib):
                if key.endswith("Theme"):
                    del fonts.attrib[key]
            for script in ("ascii", "hAnsi", "eastAsia", "cs"):
                fonts.set(qn("w:" + script), "DejaVu Sans")
    for name in ("Title", "Heading 1", "Heading 2"):
        doc.styles[name].font.name = "DejaVu Sans"
        doc.styles[name].font.color.rgb = RGBColor(0, 0, 0)
    doc.add_heading("Multilingual export verification", 0)
    doc.add_paragraph("Synthetic fixture for font shaping, repeated table headers and pagination. The amounts are test data; the incomplete total must remain unknown.")
    doc.add_heading("Script samples", 1)
    samples = [
        ("English", "Your draft is saved. Amount: 1,250.00 EUR.", "DejaVu Sans", False),
        ("Français", "Votre brouillon est enregistré. Montant : 1 250,00 €.", "DejaVu Sans", False),
        ("日本語", "下書きを保存しました。合計は不明です。", "Noto Sans CJK JP", False),
        ("العربية", "تم حفظ المسودة. المجموع غير معروف.", "Noto Naskh Arabic", True),
    ]
    for label, text, family, rtl in samples:
        heading = doc.add_paragraph(style="Heading 2")
        font(heading.add_run(label), family, rtl=rtl, bold=True)
        for bold in (False, True):
            paragraph = doc.add_paragraph()
            if rtl:
                # LibreOffice interprets paragraph alignment in the bidi frame.
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                paragraph._p.get_or_add_pPr().append(OxmlElement("w:bidi"))
            font(paragraph.add_run(text), family, rtl=rtl, bold=bold)
    doc.add_paragraph("The sample checks character rendering and direction. It does not certify translation quality or PDF accessibility.")
    paragraph = doc.add_paragraph("Reference: ")
    hyperlink = OxmlElement("w:hyperlink")
    relationship = doc.part.relate_to("https://www.libreoffice.org/", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink.set(qn("r:id"), relationship)
    run = OxmlElement("w:r")
    text = OxmlElement("w:t")
    text.text = "LibreOffice"
    run.append(text)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)
    doc.add_page_break()
    doc.add_heading("Synthetic ledger", 1)
    doc.add_paragraph("Rows 001 through 070 must occur once each. Row 017 is missing, row 018 is zero, and row 019 is negative. Total: unknown.")
    table = doc.add_table(rows=1, cols=3)
    table.autofit = False
    widths = (Inches(.85), Inches(4.35), Inches(1.7))
    for column, width in zip(table.columns, widths):
        column.width = width
    for cell, label in zip(table.rows[0].cells, ("Record", "Description", "Amount EUR")):
        cell.text = label
        for run in cell.paragraphs[0].runs:
            run.bold = True
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), "DFE7F2")
        cell._tc.get_or_add_tcPr().append(shading)
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for index in range(1, 71):
        amount = "missing" if index == 17 else "0.00" if index == 18 else "-10.00" if index == 19 else "12.50"
        row = table.add_row()
        for cell, text in zip(row.cells, (f"ROW-{index:03}", "Café ledger entry with preserved source identity", amount)):
            cell.text = text
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    for row in table.rows:
        for index, cell in enumerate(row.cells):
            cell.width = widths[index]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            properties = cell._tc.get_or_add_tcPr()
            borders = OxmlElement("w:tcBorders")
            for side in ("top", "left", "bottom", "right"):
                edge = OxmlElement("w:" + side)
                for key, value in (("val", "single"), ("sz", "4"), ("color", "D9D9D9")):
                    edge.set(qn("w:" + key), value)
                borders.append(edge)
            properties.append(borders)
            margins = OxmlElement("w:tcMar")
            for side in ("top", "left", "bottom", "right"):
                edge = OxmlElement("w:" + side)
                edge.set(qn("w:w"), "80")
                edge.set(qn("w:type"), "dxa")
                margins.append(edge)
            properties.append(margins)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(2)
                paragraph.paragraph_format.space_before = Pt(2)
                if index != 1:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in paragraph.runs:
                    run.font.size = Pt(10)
    doc.add_paragraph("End of ledger. Total: unknown.")
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError("Choose a fresh output path; the existing source is preserved")
    doc.save(output)
    print(json.dumps({"status": "source_written", "output": str(output), "ledger_rows": 70,
                      "fonts": ["DejaVu Sans", "Noto Sans CJK JP", "Noto Naskh Arabic"],
                      "pdf_rendering": "not_run", "visual_review": "not_run"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    main(parser.parse_args().output)
