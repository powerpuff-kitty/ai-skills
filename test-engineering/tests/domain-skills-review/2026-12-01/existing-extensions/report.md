# Existing skill extensions — independent review

## Disposition

**No material actionable defect found in the reviewed changes.** The added guidance is technically coherent, reasonably portable, and explicit about authorization and evidence limits. Keep browser execution marked unavailable until these runners execute in a working Chromium environment. This review does not turn authored browser assertions into observed passes.

One nonblocking coverage improvement is noted below. It concerns a browser runner that already existed before this diff, not a newly introduced regression.

## Scope and identity

- Candidate snapshot: `b25015d82af98ccb1d11dc4da6821f9cac004f7f`, tree `1e236d6caadc5f16db8d6a6ece939c3514fd9d53`, as supplied by the parent reviewer.
- Source root: `/workspace/scratch/272a711f8ecb/domain-skills-review/source`.
- Change boundary: `/workspace/scratch/272a711f8ecb/domain-skills-review/existing-extensions.patch`, supplied by the parent reviewer; the source itself is an extracted snapshot without `.git`.
- Reviewed: new browser-state fixture/runner and browser-recovery additions; chart runtime matrix; multilingual DOCX generator/reference; macOS/location/device guidance; service cutover/readiness additions; workload-cost model/worksheet; cross-repository/generated-resource guidance; source/delivery evidence reconciliation.
- No snapshot or canonical source edits. No external task-trial reports were read. Repository observation text appeared in the supplied diff; conclusions here use source inspection and the checks executed by this reviewer.

## Material findings

None. In particular:

| Area | Assessment and relevant candidate locations |
| --- | --- |
| Browser recovery | `test-engineering/assets/browser-state-example/app.js:22–37` guards delayed restoration against subsequent input. `app.js:40–66` validates dictionary revision/content and rejects obsolete request results before committing UI. The test queues intercepted synthetic requests and explicitly completes them out of order. `references/browser-recovery.md:60–70` correctly limits the evidence to an isolated local fixture, same-context storage, and direction/state. No SSR, server durability, linguistic, or physical-device result is promised. |
| Chart runtime reference | `chart-design/references/runtime-matrix.md:6–18` preserves the known subtotal, unknown total, observed zero, negative amount, empty state, focus, and interaction distinctions. The stated totals agree with the executable model tests. Lines 27–38 explicitly withhold browser interaction claims when tooling is unavailable. |
| Multilingual export | `pdf-generation/assets/multilingual-example.py` creates editable source with script-specific font choices, regular/bold samples, repeated table headers, unsplit ledger rows, and refusal to overwrite an existing source. Its output labels PDF rendering and visual review `not_run`. `references/multilingual-and-long-documents.md:12–35` supplies the necessary export, font, full-page, record, and logical-text checks instead of treating successful generation as successful PDF verification. |
| Native delivery | `native-app-delivery/references/macos.md:8–32` separates task ownership, permissions, native dependency loading, real hardware, signing, and distribution. The location example preserves measurement time versus label refresh and predicted positions. The device matrix starts all scenarios at `not_run`; it does not fabricate device observations. |
| Release and release review | `release/references/cloud-cutover.md:9–14` expressly carries prior release authority forward. Lines 20–33 distinguish code rollback, schema compatibility, partial promotion, and acknowledged business actions. `release-review/references/service-readiness.md:13–30` scopes recovery gates to accepted release risk and does not let review authorize publication. These additions do not impose new universal approval prompts. |
| Operating cost | `performance-audit/references/workload-cost.md:9–22` distinguishes measured inputs, forecasts, billing units, unpriced components, and reliability constraints. The polling and storage arithmetic at lines 26–35 is correct. The CSV has consistent columns and leaves inputs unknown; no current rate or saving is invented. |
| Shared/generated resources | `refactoring/references/cross-repository-contracts.md:6–27` binds provider/consumer revisions, locks, generation configuration, packed artifacts, and local divergence. `component-resolution/references/generated-resources.md:3–28` preserves existing component authority, generated-resource ownership, runtime differences, and three-way refresh comparison. Neither infers consumer correctness from a provider build. |
| Evidence reconciliation | `project-memory/references/source-reconciliation.md:3–21` retains user intent/authorization while checking completion against the exact artifact and likely branches. `documentation/references/delivery-evidence.md:5–18` distinguishes source, merge, build, deployment, and actual review. Both retain accepted requirements and historical qualifiers instead of rewriting policy from an assistant summary. |

## Checks actually executed

All retained outputs are in this report's directory. Exact command arguments and exit codes are in the named JSON files.

| Check | Observed outcome | Evidence |
| --- | --- | --- |
| New browser-state runner | Exit **2**, `unavailable`; Playwright Chromium headless-shell executable is absent. No browser assertion executed. | `browser-state.json` |
| Existing chart browser runner used by new matrix | Exit **2**, `unavailable`; same missing executable. No rendered interaction, resize, or emulated-touch assertion executed. | `chart-browser.json` |
| System Chromium launcher | Exit **127**; `/usr/bin/chromium` expects absent `/usr/lib/chromium/chromium`. No installation or policy workaround attempted. | `environment.json` |
| Chart model/CSV tests | **12 passed, 0 failed** using Node v24.22.3. Checks include subtotal/unknown total, filtered negative values, empty state, focus model, reset, and CSV semantics. | `chart-model.json` |
| Multilingual source generator | Exit **0**, source written; output explicitly says PDF rendering/visual review were not run by the generator. | `multilingual-source.json`, `multilingual.docx` |
| Office export | Exit **0** using bundled LibreOfficeDev 26.8.0.0.alpha0 with a fresh profile and fresh destination; produced a four-page PDF. | `office-export.json`, `environment.json`, `pdf-export/multilingual.pdf` |
| PDF content inventory | Exactly `ROW-001` through `ROW-070`, once each and in order; expected LibreOffice URI annotation present; `Total: unknown` retained; fonts embedded. Source XML has 71 table rows including the header, one repeat-header flag, and 70 no-split row flags. | `pdf-content-check.json` |
| PDF rendering and visual inspection | Poppler rendering exited **0**. All four PNG pages inspected at readable resolution. No clipping, missing ledger rows, gross script glyph defects, or inconsistent table columns observed. Headers repeat on pages 3 and 4; rows 017/018/019 visibly retain missing/zero/negative values. | `pdf-export/page-1.png` through `page-4.png` |
| Workload arithmetic/CSV shape | 960,000 client requests; 1,920 provider attempts; 60 MiB full retention window. Device and cost worksheets have consistent row widths. | `worksheet-checks.json` |

PDF identity: SHA-256 `61914af33f38d6354d939a89eac3b01f96358fbe656bb1644b6bc09ace900ea0`.

The named DejaVu Sans, Noto Sans CJK JP, and Noto Naskh Arabic fonts were available. The rendered Japanese and Arabic samples were inspected in regular and bold. This is a bounded visual review, not human translation certification, PDF accessibility certification, or proof of behavior in Microsoft Word or every PDF viewer. Poppler's extracted Arabic text contains extra spacing and bidi controls relative to the source; the new reference explicitly calls for treating visual shaping and logical extraction separately, so no exact Arabic extraction pass is claimed.

## Nonblocking improvement: chart summary assertion

The new matrix's losses-only journey expects a `-10 EUR` summary (`chart-design/references/runtime-matrix.md:14`). The existing browser runner at `chart-design/tests/test_interactive_example_browser.py:71–84` checks the Q2 summary before enabling losses, then checks the filtered marks, rows, selected month, and CSV. It does **not** directly check the rendered summary after losses are enabled, despite naming summary reconciliation in its completed-check label. The model tests cover the aggregate value, but they would not catch a DOM-only stale-summary regression.

When the chart runner is next maintained, add a direct post-filter assertion for the `-10` summary, or narrow that completed-check label. This was identified by source inspection; no mutation/browser result is claimed. Because the runner predates this diff, the new document presents the result as an acceptance expectation rather than an observed pass, and the current implementation computes the summary from the same view, this is not treated as a material blocker for these extensions.

## Source-reference checks

The cited source patterns were retrieved at their named revisions where pinned: Hioru, Traffic API, Closest Aircraft iOS, Lahaku, Les Artemisia, and Mobility iOS. The Patchmancer Engine README was retrieved at the reference's `main` and its returned blob identity was recorded. They support the relevant qualification, shared collection, renderer pin, migration/routing, account-isolation, and native-package patterns. They are method sources, not evidence that these skills performed those applications' checks.

Current primary documentation was also checked for the Playwright route APIs, Cloudflare version/deployment versus storage-state distinction, Neon branch isolation, and Apple signing/notarization distinction. URLs and returned GitHub blob identities are retained in `source-reference-checks.json`.

No live service deployment, production mutation, native build/device run, provider billing measurement, browser dependency installation, screen-reader test, or cross-viewer qualification was performed. These limits match the scope of the reviewed guidance.
