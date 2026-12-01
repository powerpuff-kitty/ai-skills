#!/usr/bin/env python3
"""Inspect a saved PDF; this is not a visual or standards-compliance validator.

Requires pypdf. No network requests, renderer, OCR, or password handling.
Exit codes: 0 = declared checks passed; 1 = failure; 2 = dependency unavailable.
"""

import argparse
import hashlib
import json
import logging
from pathlib import Path
import sys
import unicodedata


REPORT_LIMIT = 100
NOT_CHECKED = [
    "visual fidelity and pagination quality",
    "font embedding, glyph appearance, or OCR",
    "link reachability, internal destinations, or form behavior",
    "accessibility, reading order, PDF/UA, or PDF/A compliance",
]


def emit(report):
    print(json.dumps(report, ensure_ascii=False, indent=2))


class Parser(argparse.ArgumentParser):
    def error(self, message):
        emit({"status": "failed", "error": message, "not_checked": NOT_CHECKED})
        raise SystemExit(1)


def positive_int(value):
    result = int(value)
    if result < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return result


def normalized(value):
    return " ".join(unicodedata.normalize("NFC", value).split())


def clipped(value, limit=1024):
    text = str(value)
    return text if len(text) <= limit else text[:limit] + " [truncated]"


class WarningLog(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.messages = []
        self.total = 0

    def emit(self, record):
        self.total += 1
        if len(self.messages) < 10:
            self.messages.append(clipped(record.getMessage()))


def inspect(path, expected_pages=None, required_text=(), required_urls=()):
    """Return a bounded report and exit code; scan every page, even if not listed."""
    report = {
        "status": "failed",
        "file": str(path),
        "scope": "PDF parsing and explicitly requested content checks only",
        "not_checked": NOT_CHECKED,
        "checks": [],
    }
    try:
        from pypdf import PdfReader
        from pypdf.generic import NullObject
    except ImportError:
        report.update(status="unavailable", error="pypdf is not installed")
        return report, 2

    def resolved(value):
        if hasattr(value, "get_object"):
            value = value.get_object()
        return None if isinstance(value, NullObject) else value

    warnings = WarningLog()
    logger = logging.getLogger("pypdf")
    logger.addHandler(warnings)
    try:
        with path.open("rb") as stream:
            digest = hashlib.sha256()
            size = 0
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
                size += len(chunk)
            report.update(sha256=digest.hexdigest(), bytes=size)
            stream.seek(0)
            reader = PdfReader(stream, strict=True)
            report["encrypted"] = reader.is_encrypted
            if reader.is_encrypted and not reader.decrypt(""):
                raise ValueError("PDF requires a password; inspection was not performed")

            count = len(reader.pages)
            report["page_count"] = count
            if count == 0:
                raise ValueError("PDF contains no pages")
            report["checks"].append({"check": "readable_nonempty_pdf", "passed": True})

            pages, texts, urls = [], [], set()
            for index, page in enumerate(reader.pages, 1):
                text = page.extract_text() or ""
                texts.append(text)
                links = 0
                annotations = resolved(page.get("/Annots"))
                if annotations is None:
                    annotations = []
                for reference in annotations:
                    annotation = resolved(reference)
                    if annotation is None:
                        continue
                    if annotation.get("/Subtype") != "/Link":
                        continue
                    links += 1
                    action = resolved(annotation.get("/A"))
                    if action is not None:
                        uri = resolved(action.get("/URI"))
                        if action.get("/S") == "/URI" and uri is not None:
                            urls.add(str(uri))
                if len(pages) < REPORT_LIMIT:
                    pages.append({
                        "page": index,
                        "width_points": round(float(page.mediabox.width), 3),
                        "height_points": round(float(page.mediabox.height), 3),
                        "rotation_degrees": page.rotation,
                        "text_characters": len(text),
                        "link_annotations": links,
                    })

            report.update(
                pages=pages,
                pages_omitted_from_report=max(0, count - REPORT_LIMIT),
                link_uris=[clipped(uri, 2048) for uri in sorted(urls)[:REPORT_LIMIT]],
                distinct_link_uri_count=len(urls),
                link_uris_omitted_from_report=max(0, len(urls) - REPORT_LIMIT),
                tag_tree_present=resolved(reader.trailer["/Root"].get("/StructTreeRoot")) is not None,
            )
            metadata = reader.metadata or {}
            keys = ("/Title", "/Author", "/Subject", "/Creator", "/Producer", "/CreationDate", "/ModDate")
            report["metadata"] = {key[1:]: clipped(metadata[key]) for key in keys if key in metadata}
            if expected_pages is not None:
                report["checks"].append({
                    "check": "page_count", "expected": expected_pages,
                    "actual": count, "passed": count == expected_pages,
                })
            document_text = normalized("\n".join(texts))
            for phrase in required_text:
                report["checks"].append({
                    "check": "required_text", "expected": clipped(phrase),
                    "passed": normalized(phrase) in document_text,
                })
            for uri in required_urls:
                report["checks"].append({
                    "check": "required_uri", "expected": clipped(uri, 2048),
                    "passed": uri in urls,
                })
            report["status"] = "passed" if all(check["passed"] for check in report["checks"]) else "failed"
    except Exception as error:
        report["error"] = clipped(f"{type(error).__name__}: {error}")
        report["status"] = "failed"
    finally:
        logger.removeHandler(warnings)
        report["parser_warnings"] = warnings.messages
        report["parser_warning_count"] = warnings.total
    return report, 0 if report["status"] == "passed" else 1


def main(argv=None):
    parser = Parser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="saved PDF to reopen and inspect")
    parser.add_argument("--expect-pages", type=positive_int)
    parser.add_argument("--require-text", action="append", default=[], help="required text; whitespace is normalized; repeatable")
    parser.add_argument("--require-url", action="append", default=[], help="exact URI annotation target; repeatable; never fetched")
    args = parser.parse_args(argv)
    if any(not phrase.strip() for phrase in args.require_text):
        parser.error("--require-text must contain non-whitespace text")
    if any(not uri for uri in args.require_url):
        parser.error("--require-url must not be empty")
    report, code = inspect(args.pdf, args.expect_pages, args.require_text, args.require_url)
    emit(report)
    return code


if __name__ == "__main__":
    sys.exit(main())
