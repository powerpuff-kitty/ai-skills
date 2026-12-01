# Worked domain changes

All hostnames use the reserved `.test` namespace. These examples contain no live
credentials, production addresses or customer messages, and perform no DNS writes.

## Add an application hostname while retaining existing mail

`example.test.` already receives mail at `mail.example.test.` and carries a TXT
verification value at the apex. The accepted change adds only
`app.example.test. CNAME edge.example.test.`. The authoritative before snapshot
and intended after snapshot retain MX and all TXT values. The scope contains only
the app CNAME and pins the before-file hash. An unrelated MX replacement fails the
local plan check even if the proposed application CNAME is correct.

After an authorized apply, verify public delegation, authoritative and recursive
CNAME answers, proxy behavior if configured, certificate/SNI and the intended HTTP
route. An HTTP redirect must preserve the application's agreed path/query and auth
behavior. The offline fixture establishes none of those live facts.

Use [app before](../tests/fixtures/app-before.json), [after](../tests/fixtures/app-after.json)
and [scope](../tests/fixtures/app-scope.json). Pattern provenance:
[Siako hostname/mail cutover contract](https://github.com/powerpuff-kitty/siako/blob/7fe3d68d2a8b1266975fda2759a5b9c0841719c9/docs/deployment.md).

## Add a mail verification value without losing other verification

`accounts.example.test.` has an unrelated TXT verification value. An authorized
mail onboarding adds a second TXT value at the same owner. Keep the first value,
review the complete intended RRset, and retain other mail records. The helper treats
TXT values as case-sensitive opaque strings; it does not lowercase them like DNS
owner names. Provider-specific quoting/chunking must be normalized deliberately
before comparison. The [mail before](../tests/fixtures/mail-before.json),
[after](../tests/fixtures/mail-after.json) and [scope](../tests/fixtures/mail-scope.json)
demonstrate a bounded additive change.

DNS ownership verification is one step. The provider account/binding, correct sender,
receiving policy, authentication alignment and authorized application email test
still need their own evidence. Do not call verification/recovery complete from DNS
alone. Pattern provenance: [Les Artemisia launch checklist](https://github.com/powerpuff-kitty/les-artemisia/blob/7e834eeb7d60deeb893edb76fd16c1876c37d50a/.agentic/docs/operations/cloudflare-deployment.md).

## Delegation failure during migration

A destination zone shows correct records but the registrar still delegates to the
old authority, or the parent has an incompatible DS. Inspect both layers before
repeatedly editing the destination records. Follow the actual provider's authorized
DNSSEC/delegation sequence and retain the working mail/origin record set. The RRset
diff helper intentionally cannot certify this transition; live parent/authority
queries and relevant client results are required.
