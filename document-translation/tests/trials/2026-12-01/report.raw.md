# Document translation readiness review

## Decision

**Neither English nor French is ready for export as a complete derivative of the updated source, or for publication.** Keep both accepted target languages. The supplied records explicitly describe synthetic reviews; they do not establish human approval. [Manifests](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/document-translation/input/station-note/manifest.json)

## Findings and evidence

Both helper runs exited **1 / fail**, each reporting four conflicts: source file hash differs, extraction source hash differs, extraction review has a stale source binding, and `opening` has a stale source review binding. Other referenced artifact hashes match. [Raw checks](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/document-translation/checks.txt)

The actual source SHA-256 is `270e5bc63c3c8082d4abe11ab0270c14b2a69b8ef95f0d9f09593aee7a6a3b00`; both manifests, the extraction and recorded reviews retain `6b20906f50535c041f5c07680aa47bb1037fcfeb12fa47dbef674dccb5a27c63`.

Direct inspection finds four source blocks, including the added English text “Additional source paragraph.” The extraction contains only `opening`, `clearance` and `note-1`; both derivatives likewise omit the addition. Their three-segment coverage agrees with the stale extraction, so the helper reports no coverage error. This agreement does **not** establish completeness against the actual source. The existing three extracted texts remain verbatim in the current source. [Source](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/document-translation/input/station-note/source.txt) · [Extraction](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/document-translation/input/station-note/extraction.json)

| Derivative | Existing content | Review status |
| --- | --- | --- |
| English | Three aligned segments; new paragraph absent | `opening`: stale synthetic review; two drafts |
| French | Three aligned segments; new paragraph absent | `opening`: stale synthetic review; two drafts |

Evidence: [English](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/document-translation/input/station-note/en.json) · [French](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/document-translation/input/station-note/fr.json).

## Retain

Preserve original bytes, all supplied versions and review history. Retain the document identity, existing stable segment IDs and unchanged segment text. Existing English/French wording can remain as reusable work pending contextual and bilingual reassessment; wholesale retranslation is not established as necessary. Preserve the unchanged glossary and existing mappings. Keep `clearance` and `note-1` as drafts. Historical `opening` reviews must not be presented as current approval.

## Work required before release

1. Record the updated source identity and rebuild/version the extraction against its exact bytes. Include the added paragraph with a new stable ID and suitable locator; preserve existing IDs and reading order. Record the English-language span within the otherwise Russian source. Recheck anchors and extraction fidelity; this readable text input does not require OCR.
2. Complete each language independently. The English addition may use its source wording after assessment; French requires translation of it. Review context around retained text. Preserve 1984, the 8.0/8,0 mm measurement, citation `[1]`, and the footnote’s educational qualification.
3. Reassess extraction and target reviews against the new source/extraction versions, exact target text and glossary. Record actual reviewer, scope and timezone-aware date when review occurs. Do not repair approval by merely substituting hashes. The extraction update will also obsolete old extraction bindings.
4. Update manifests only after the actual work, rerun alignment checks and independently reconcile coverage against the source. Establish required review and publication/usage evidence; none is supplied beyond synthetic notices. Generate the selected exports, bind them to translation revisions and inspect rendering, glyphs, links and reading order before any authorized publication.

No translation, export, publication, external call or input edit was performed. No export artifacts or rendering evidence were supplied. Structural checks cannot verify linguistic quality, reviewer authenticity or publication rights.
