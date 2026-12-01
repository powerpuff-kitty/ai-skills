"""Behavior checks for inspect_pdf.py; no browser, network, or image assertions."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

try:
    import reportlab
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import ArrayObject, DictionaryObject, NameObject, NullObject, TextStringObject
except ImportError:
    reportlab = None


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "inspect_pdf.py"
URL = "https://example.org/source"


@unittest.skipIf(reportlab is None, "tests require pypdf and ReportLab")
class InspectPdfTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        font = Path(reportlab.__file__).parent / "fonts" / "Vera.ttf"
        if not font.is_file():
            raise unittest.SkipTest("ReportLab test font Vera.ttf unavailable")
        pdfmetrics.registerFont(TTFont("InspectionFixture", str(font)))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="pdf inspection ")
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.pdf = self.directory / "report with spaces.pdf"
        document = canvas.Canvas(str(self.pdf), pagesize=A4)
        document.setTitle("Inspection fixture")
        document.setFont("InspectionFixture", 12)
        document.drawString(40, 800, "Café costs €12.50")
        document.drawString(40, 780, "Private detail from a separate paragraph.")
        document.linkURL(URL, (40, 750, 200, 765), relative=0)
        document.showPage()
        document.setFont("InspectionFixture", 12)
        document.drawString(40, 800, "Page two retained")
        document.save()

    def run_inspector(self, path=None, *options, no_site=False):
        command = [sys.executable]
        if no_site:
            command.append("-S")
        command.extend([str(SCRIPT), str(self.pdf if path is None else path), *options])
        environment = dict(os.environ)
        if no_site:
            environment.pop("PYTHONPATH", None)
        process = subprocess.run(command, capture_output=True, text=True, env=environment, timeout=30)
        self.assertNotIn("Traceback", process.stderr)
        return process.returncode, json.loads(process.stdout)

    def test_valid_unicode_multipage_links_and_bounded_output(self):
        code, result = self.run_inspector(
            None, "--expect-pages", "2", "--require-text", "Café costs €12.50",
            "--require-text", "Page two retained", "--require-url", URL,
        )
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["page_count"], 2)
        self.assertEqual(result["sha256"], hashlib.sha256(self.pdf.read_bytes()).hexdigest())
        self.assertEqual(result["link_uris"], [URL])
        self.assertAlmostEqual(result["pages"][0]["width_points"], A4[0], places=2)
        self.assertTrue(all(page["text_characters"] > 0 for page in result["pages"]))
        self.assertEqual(result["metadata"]["Title"], "Inspection fixture")
        self.assertFalse(result["tag_tree_present"])
        self.assertIn("accessibility", " ".join(result["not_checked"]))
        self.assertNotIn("Private detail from a separate paragraph.", json.dumps(result))

    def test_each_failed_expectation_is_reported(self):
        code, result = self.run_inspector(
            None, "--expect-pages", "3", "--require-text", "Absent content",
            "--require-url", "https://example.org/missing",
        )
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(
            {check["check"] for check in result["checks"] if not check["passed"]},
            {"page_count", "required_text", "required_uri"},
        )

    def test_empty_malformed_and_missing_files_fail_cleanly(self):
        for name, content in (("empty.pdf", b""), ("malformed.pdf", b"%PDF-1.7\nbroken\n%%EOF")):
            with self.subTest(name=name):
                path = self.directory / name
                path.write_bytes(content)
                code, result = self.run_inspector(path)
                self.assertEqual(code, 1)
                self.assertEqual(result["status"], "failed")
                self.assertIn("error", result)
        code, result = self.run_inspector(self.directory / "missing.pdf")
        self.assertEqual(code, 1)
        self.assertIn("FileNotFoundError", result["error"])

    def test_zero_page_pdf_fails(self):
        path = self.directory / "zero.pdf"
        PdfWriter().write(path)
        code, result = self.run_inspector(path)
        self.assertEqual(code, 1)
        self.assertIn("no pages", result["error"])

    def test_password_protected_pdf_fails_without_exposing_password(self):
        path = self.directory / "encrypted.pdf"
        writer = PdfWriter(clone_from=PdfReader(self.pdf))
        writer.encrypt("fixture-secret")
        writer.write(path)
        code, result = self.run_inspector(path)
        self.assertEqual(code, 1)
        self.assertTrue(result["encrypted"])
        self.assertIn("requires a password", result["error"])
        self.assertNotIn("fixture-secret", json.dumps(result))

    def test_empty_user_password_is_readable(self):
        path = self.directory / "empty password.pdf"
        writer = PdfWriter(clone_from=PdfReader(self.pdf))
        writer.encrypt("", owner_password="owner-secret")
        writer.write(path)
        code, result = self.run_inspector(path, "--require-text", "Page two retained")
        self.assertEqual(code, 0)
        self.assertTrue(result["encrypted"])

    def test_missing_dependency_is_unavailable_not_passed(self):
        code, result = self.run_inspector(no_site=True)
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "unavailable")
        self.assertIn("pypdf", result["error"])

    def test_explicit_and_indirect_null_entries_are_absent(self):
        for indirect in (False, True):
            with self.subTest(indirect=indirect):
                path = self.directory / f"null entries {indirect}.pdf"
                writer = PdfWriter(clone_from=PdfReader(self.pdf))

                def optional_null():
                    value = NullObject()
                    return writer._add_object(value) if indirect else value

                def link(action):
                    return DictionaryObject({NameObject("/Subtype"): NameObject("/Link"), NameObject("/A"): action})

                writer.pages[0][NameObject("/Annots")] = optional_null()
                annotations = ArrayObject([
                    optional_null(),
                    link(optional_null()),
                    link(DictionaryObject({
                        NameObject("/S"): NameObject("/URI"),
                        NameObject("/URI"): optional_null(),
                    })),
                    link(DictionaryObject({
                        NameObject("/S"): NameObject("/URI"),
                        NameObject("/URI"): TextStringObject(URL),
                    })),
                ])
                writer.pages[1][NameObject("/Annots")] = writer._add_object(annotations) if indirect else annotations
                writer.root_object[NameObject("/StructTreeRoot")] = optional_null()
                writer.write(path)
                code, result = self.run_inspector(path, "--expect-pages", "2", "--require-url", URL)
                self.assertEqual(code, 0)
                self.assertEqual(result["status"], "passed")
                self.assertFalse(result["tag_tree_present"])
                self.assertEqual(result["pages"][0]["link_annotations"], 0)
                self.assertEqual(result["link_uris"], [URL])
                self.assertEqual(result["distinct_link_uri_count"], 1)

    def test_report_limit_does_not_limit_content_checks(self):
        path = self.directory / "long.pdf"
        document = canvas.Canvas(str(path), pagesize=A4)
        for number in range(1, 102):
            document.drawString(40, 800, f"Page {number}")
            if number == 101:
                document.drawString(40, 780, "Required text beyond report limit")
                document.linkURL(URL, (40, 750, 200, 765), relative=0)
            document.showPage()
        document.save()
        code, result = self.run_inspector(
            path, "--expect-pages", "101", "--require-text",
            "Required text beyond report limit", "--require-url", URL,
        )
        self.assertEqual(code, 0)
        self.assertEqual(result["page_count"], 101)
        self.assertEqual(len(result["pages"]), 100)
        self.assertEqual(result["pages_omitted_from_report"], 1)

    def test_invalid_expectations_are_failures(self):
        for options in (("--expect-pages", "0"), ("--require-text", "  "), ("--require-url", "")):
            with self.subTest(options=options):
                code, result = self.run_inspector(None, *options)
                self.assertEqual(code, 1)
                self.assertEqual(result["status"], "failed")


if __name__ == "__main__":
    unittest.main()
