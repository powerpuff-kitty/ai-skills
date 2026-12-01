# Multilingual and long-document conversion — 2026-12-01

## Source and route

The synthetic `assets/multilingual-example.py` generator authored a DOCX with
python-docx 1.2.0. The installed document renderer exported it through
LibreOfficeDev 26.8.0.0.alpha0 and rendered the resulting PDF with Poppler. This
is an office-export observation, not evidence for browser, Typst or TeX routes.

Final identities:

- Generator SHA-256: `0f6d9f507a6646cb0285b82c9c1651b4c89df2b34fce1e89241dfe0a72ae0257`.
- DOCX SHA-256: `ea438246e72f379504e511864bab8d88b7647cb1f3b450f219ad6e9aa4f63bc7`.
- PDF SHA-256: `7cf915a3e0df677248666f0d654fca0fb54f006c8367a00aa7a496747673b504`.

Generated artifacts were transient QA outputs. The retained generator and record
allow the check to be repeated; metadata timestamps can change binary hashes.

## Observed checks

All **four final pages** were visually inspected after the final source edit.
English, French, Japanese and Arabic samples appeared without clipping or missing
glyph boxes. Arabic joining, right alignment and the regular/bold distinction were
visible. Table columns and repeated headers were clean on pages 2–4, containing
rows 001–023, 024–048 and 049–070 respectively. No blank page was produced.

The initial render exposed theme-font substitution, a template title border and
incorrect Arabic weight/alignment. The generator now removes those inherited
style overrides, binds actual script fonts and sets complex-script bold. The
final font inventory contains embedded DejaVu Sans, Noto Sans CJK JP and Noto
Naskh Arabic regular/bold faces; the initial Carlito/HK fallback is absent.

The bundled PDF helper reopened the exact final artifact and passed four-page,
`Total: unknown` and `https://www.libreoffice.org/` URI checks. A separate extraction
check found all 70 row IDs once and in order, and repeated header labels on all
three ledger pages. Row 017 remains missing, row 018 zero and row 019 negative.
English/French/Japanese sample text survived extraction.

## Material remaining limit

**Arabic text round-trip did not pass.** pypdf 6.21.4 extraction returned control
characters and fragmented text; Poppler's independent extraction returned the
visible letters with inserted spaces/bidirectional markers. Visual correctness
therefore does not establish exact logical Arabic text, search or reading order.
This route is only partially qualified for the complex-script case. A delivery
requiring faithful Arabic text extraction needs a corrected/export-tested route
and revalidation; do not promote this record to a full multilingual pass.

No human translation review, actual screen reader, PDF/A or PDF/UA validation,
interactive chart printing, other office renderer or physical print was performed.
The PDF contains a tag tree, which is not an accessibility conformance result.
