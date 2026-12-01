# Worked document translation examples

## Russian source note to English and French

A fictional station-history note has two paragraphs, a numerical measurement and
a footnote. The accepted target languages are English and French. The original
source remains unchanged; each language gets a separate derivative and review
record. The bundled [French alignment fixture](../tests/fixtures/station-note/manifest.json)
is a synthetic example of artifact identity, not a linguistically certified
translation or completed Metro Universe work.

Extract and inspect the source first. Assign stable segment IDs and page anchors.
Translate the English and French derivatives against the same extraction while
retaining language-specific terminology and review. If the source inserts a
paragraph between two existing paragraphs, keep the old IDs with their original
content, assign a new ID, and mark the new target segment missing. Do not shift
the second paragraph's previous translation onto the inserted paragraph.

A glossary update may require only one term to change, but any affected reviewed
derivative needs current glossary and target bindings. Retain the previous
reviewed version. Assemble HTML/EPUB/PDF only from an explicitly selected target
revision and inspect actual exports where requested.

## Maintenance manual revision

A French maintenance manual is translated into English. A new source revision
changes a clearance from 7.5 mm to 8.0 mm and moves a warning into a caption. Keep
the old manual and translation, update the exact changed segment and its context,
and invalidate its previous review. Formatting `8,0 mm` as `8.0 mm` preserves the
measurement; copying the old value does not. Reconcile the table, caption and
cross-reference after assembly, then inspect the final page carrying the warning.

If OCR cannot distinguish a digit, retain the uncertain span and page anchor,
complete unrelated sections, and report the unresolved measurement. Do not use a
fluent translation to hide uncertain extraction. Native text/segment checks cannot
prove that the warning is correctly placed in the generated PDF.

## Provenance and limits

The document/source/segment and review lifecycle generalizes
[Metro Universe's translation contract at 87bf80f](https://github.com/powerpuff-kitty/metro-universe/blob/87bf80f9e68a1e42cb4ec535033c6425ef8f68e2/docs/TRANSLATIONS.md).
That snapshot documents scaffolding and pending extraction/translation; it is not
evidence that English/French outputs were produced. User-selected languages remain
accepted task requirements even when an older configuration does not record them.
The examples here are newly authored synthetic content with no source-corpus or
provider dependency. Inspect source-specific adaptation terms for real documents.
