# Localization method

## Source and context

Use the existing project catalogue as authority. An ID may be a maintained semantic
key or a source-derived identifier; document migration behavior before changing
schemes. Bind its current revision to exact source content and usage context.
Moving a label from a destructive action to a neutral action can require a new
translation decision even when the words match. Preserve source-language data,
proper names, identifiers and attribution unless the accepted product contract
explicitly provides localized equivalents with provenance.

Keep technical values typed. Format a date, amount or measurement at the display
boundary; do not feed a localized display string back into storage or arithmetic.
Do not translate license text as if it were the authoritative source license.

## Runtime contract

| Boundary | Required decision and evidence |
| --- | --- |
| Server rendering | Create locale state per request; interleave two locales in a test and inspect both HTML and serialized payloads. |
| Routing | Specify URL, account preference and cookie precedence; keep canonical route identity deterministic. |
| Loading | Bind dictionaries to application/message revision, reject old responses after a newer selection, retain usable state on failure. |
| Cache | Include effective locale and relevant content version in cache identity; do not leak a personalized response through a shared cache. |
| Plurals | Use the runtime's actual locale rules and message compiler; check categories and interpolation types, including accepted omissions. |
| Native resources | Use platform catalogues/compiler and inspect generated output; preserve platform-only labels instead of forcing byte-identical resources. |
| State | Keep drafts, selected record IDs and unrelated URL state through locale changes and Back/Forward. |
| Direction/fonts | Set language and base direction, handle inline bidirectional values, load fonts for supported scripts and check real rendering. |

Use the current primary runtime documentation for APIs and command syntax. Unicode
plural categories are grammatical categories, not a universal singular/plural
switch. W3C guidance distinguishes language from direction; setting one does not
establish the other. See [Unicode number/plural rules](https://unicode.org/reports/tr35/tr35-numbers.html#Language_Plural_Rules)
and [W3C direction guidance](https://www.w3.org/International/questions/qa-html-dir).

## Review lifecycle

Record translation method separately from review: authored, machine-assisted or
imported text can each be unreviewed. A review names its scope, reviewer identity,
date and exact source/context/target versions. A new source or target revision
invalidates that review for the new version without erasing the old record.
Structural coverage and native-language review are independent dimensions.

## Optional flat-catalogue check

Run `python3 scripts/check_catalogue.py PATH.json` from this skill directory, or
use the script's absolute path. It reads one bounded UTF-8 JSON file, writes no
files, and returns JSON: exit 0 for its scoped checks passing, 1 for a detected
catalogue conflict, 2 for unavailable/unsupported input.

The supported portable interchange is demonstrated in
[the synthetic fixture](../tests/fixtures/catalogue.json). It is not a mandated
project format. Export suitable flat records from the existing catalogue when
useful; do not replace native message tooling just to use this helper.

- `format_version` is integer 1; `source_locale` and unique `target_locales` are explicit.
- Each message has a unique `id`, `context`, exact `source` text, `source_sha256`,
  a list of `protected_tokens`, and one target record for every target locale.
- Source identity is SHA-256 of compact UTF-8 JSON `[id, context, source]` with
  `ensure_ascii=False`; target identity is SHA-256 of `[locale, text]` the same way.
- The helper supports only flat `{{name}}` or `{{0}}` interpolation. Unsupported
  single-brace message syntax is rejected, not reported valid. Native plural/ICU
  syntax must use its real compiler. Export variants as independently identified
  flat records only when that does not lose their compiler validation.
- Target records carry source identity, text, method and review. Reviewed records
  must bind the current source and target hashes and name reviewer/date evidence.
- Protected tokens are exact literal occurrences; this does not establish that
  an omitted sentence, changed meaning or incorrect translation is acceptable.

A successful check establishes those supplied-record relationships only. It does
not inspect application source, authenticate a reviewer's claim, execute SSR or a
browser, or certify linguistic quality. Keep malformed/duplicate JSON keys,
missing targets and stale records visible rather than silently normalizing them.
