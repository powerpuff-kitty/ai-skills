# Worked localization examples

These are synthetic transfer examples. They generalize patterns from the dated
sources below; they do not copy private product data or claim new product tests.

## Web catalogue with request-local language

A museum catalogue supports English, French and Arabic. Public URLs select the
language; saved preferences only choose the initial default for an unqualified
entry. Artwork identifiers and source-attributed titles remain separate from
localized interface labels.

1. Inventory message IDs, usages and protected catalogue names. Keep a count
   message as a grammatical unit rather than concatenating a number with a noun.
2. Instantiate a locale context for each SSR request. Generate French and Arabic
   responses concurrently and verify each response's HTML, language/direction,
   serialized messages and cache key.
3. Switching from `/fr/art?item=work-7#details` changes only the locale path.
   Preserve the selected artwork and an unsaved collection name. Delay a French
   dictionary response until after an Arabic selection; it must not replace the
   latest successful state. A failed Arabic load retains the previously usable
   view and exposes the project's retry behavior.
4. Inspect mixed-script catalogue IDs, font loading, focused controls, long French
   labels and Arabic layout in a real browser. Test both initial SSR and hydrated
   navigation. Source records alone cannot pass this step.
5. Report structural coverage separately from linguistic review. The bundled
   [catalogue](../tests/fixtures/catalogue.json) includes a synthetic recorded
   review and a draft; these are fixture assertions, not a real person's review.

## Shared web/native journey labels

A transport app shares journey terminology with a native client. The source
catalogue supplies stable IDs and context, while native resources use the actual
platform's plural and accessibility conventions.

An updated English label moves from a route description to a cancellation action.
Keep the old translation history, invalidate current review because its context
changed, and request a new contextual translation within the existing task scope.
Do not copy the previously reviewed string onto the new action solely because
its English text happens to match. Rebuild the generated resources and verify
that unrelated native labels and user edits survive.

Exercise a long translated destination, a zero-result message, a dynamic font
size, denied location permission, and locale switching while a journey query is
pending. Distinguish shared-message integrity, compiler success, simulator
behavior, physical-device behavior and native-language review.

## Provenance and limits

- [Colors i18n at 358c9e2](https://github.com/powerpuff-kitty/colors/blob/358c9e2b60307f1841cfec3fa5b8cbb92692ddf0/docs/i18n.md)
  supplies the request-local composer, route, dictionary and review distinctions.
- [Urbelga i18n at 34134c1](https://github.com/powerpuff-kitty/urbelga/blob/34134c175795a637f2db05850e515f1e9fe86d62/docs/I18N.md)
  supplies usage-context checks, protected identifiers, generated resources and
  the explicit remaining native-language review boundary.
- [W3C internationalization/localization](https://www.w3.org/International/questions/qa-i18n)
  describes the broader adaptation scope beyond translation.

These links are contextual provenance, not runtime dependencies. The skill and
synthetic fixtures remain usable without those repositories or a provider account.
