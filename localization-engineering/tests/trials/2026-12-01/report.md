# Transit catalogue shipment assessment

## Decision: hold shipment

The supplied catalogue is **not ready to ship**. Its French results summary changes a protected route identifier, and its review binding is stale. Application behavior and real linguistic approval remain unverified. This assessment uses only the supplied [catalogue](input/catalogue.json), assigned skill and its checker; inputs were not modified.

## Scope and evidence

Catalogue format: **1**; source locale: **en**; target locales: **fr, ar**. Stable IDs are `routes.other` (“Transit results summary”) and `collection.save` (“Save a named collection, not a financial saving”). There are two source messages and four targets, all marked `authored`. Protect the literal `R-17` and preserve the `count` interpolation. No application revision, runtime/compiler, generated resources, product fallback policy or actual usage sites were supplied.

Catalogue SHA-256: `9319a1e74d2097aa36925a5349900a89282b15e4a785eca5127b699bd94999d0`.

Executed:

```sh
python3 /workspace/scratch/272a711f8ecb/ai-skills/localization-engineering/scripts/check_catalogue.py /workspace/scratch/272a711f8ecb/domain-skills-trials/localization-engineering/input/catalogue.json
```

**Exit 1; fail.** Exact output is in [checks.txt](checks.txt).

| Check | Result and boundary |
| --- | --- |
| Supplied source/context identities, target source bindings, locale coverage and placeholder names | Pass within the helper’s bounded checks; not application coverage or interpolation type validation |
| Protected identifier | Fail: `routes.other/fr` contains `R-18`, not required `R-17` |
| Review binding | Fail: `routes.other/fr` has a stale target/locale review hash |
| Linguistic approval | Unverified: one recorded synthetic review and three drafts; `fixture_notice` explicitly denies evidence of human linguistic review |
| Native compiler, plurals, SSR, browser/native behavior | Not run: corresponding runtime and application artifacts were not supplied |

## Concrete corrections

1. Change French `routes.other` from `{{count}} trajets pour R-18` to **`{{count}} trajets pour R-17`**. Preserve its ID, context, source text and source hash. This repairs the identifier only; have a transit terminology reviewer confirm whether “trajets” expresses the intended “routes.”
2. Preserve the previous review as history and treat the corrected target as draft until an actual reviewer approves its exact locale, source/context and target revisions. The stored review hash happens to match the proposed corrected text; restoring those bytes does **not** make a synthetic review authentic. Record reviewer, scope and timestamp after review.
3. Review both Arabic targets and the French collection label in their real contexts. Keep the collection action’s save meaning distinct from financial savings. Do not equate `authored` or populated text with approval.
4. Establish the count message’s plural contract in the existing application compiler. A sole `routes.other` record neither proves category completeness nor establishes a runtime defect by itself. Add required variants with stable identities, complete messages and typed numeric interpolation under the actual locale rules; explicitly justify any omissions.

## Remaining application acceptance checks

- Inventory every message usage, including errors and accessible names; establish source ownership, supported regional locales and release review requirements.
- Compile and regenerate versioned web/native resources where applicable. Exercise zero, one, two, larger and fractional counts against actual locale rules and localized number formatting.
- Test concurrent French/Arabic SSR, hydration and serialized payloads; verify request-local locale state and locale/version-aware caches.
- Specify URL/account/cookie precedence and fallback. Test Back/Forward, query/fragment retention, drafts and selections, delayed obsolete dictionary responses and failed loads.
- Verify explicit language/direction, Arabic fonts and mixed-script isolation of `R-17`; inspect long French labels, narrow screens, dynamic text, focus and accessible names.
- Re-run structural checks after correction, then record compiler, application and native-language review evidence separately. Native device checks apply only if a native client is in scope.
