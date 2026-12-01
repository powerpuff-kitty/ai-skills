# Diagnose the boundary, then change the smallest scope

## Evidence map

| Layer | Useful evidence | What it does not establish |
| --- | --- | --- |
| Registrar/parent | Current delegated NS, DS and glue where needed | Child zone content or application health |
| Authoritative DNS | Answers from the delegated authorities, response codes and TTL | What every recursive cache currently serves |
| Recursive DNS | Resolver identity, query/response time, answer and cache behavior | That the control-plane record was edited correctly |
| Provider control plane | Zone status, record export, provider version/record IDs | Actual public delegation or TLS |
| TLS/origin | Correct hostname/SNI, chain, negotiated endpoint and HTTP result | Mail delivery or all paths/clients |
| Mail | Sending/receiving configuration, authentication and authorized test evidence | Universal inbox placement |

Use trusted available DNS tools or provider APIs, with exact domain and record type.
Retain bounded, redacted output and query timestamps. Avoid printing tokens, private
origin details or messages into a public report. When evidence conflicts, identify
the answering authority/resolver and age rather than choosing the most convenient
screenshot. A proxy may intentionally return edge addresses instead of the configured
origin; verify proxy and origin behavior separately.

## Prepare a delta

Inventory websites, APIs, email, verification TXT, delegated subzones and service
records before moving nameservers. Retain owner/type/values/TTL plus provider-only
flags such as proxy state; plain zone-file exports may omit those flags. Preserve
unrelated records and independent domain scopes. Adding a TXT challenge does not
require replacing other TXT values at that owner. Keep SPF policy coherent; do not
append a second competing SPF policy blindly. Preserve MX, DKIM selectors and DMARC
unless their change is actually in scope. Use the mail provider's current instructions
rather than guessed values.

For nameserver migration, prepare equivalent destination data and an explicit
DNSSEC transition. A parent DS referencing keys absent at the new authority can
break validation. Some providers support a coordinated signed migration; others
require their documented remove/re-enable sequence. Inspect the actual configuration
and authorization before changing DS or signing. See [Cloudflare DNSSEC migration
and activation guidance](https://developers.cloudflare.com/dns/dnssec/) and the
registrar's current instructions; do not generalize one provider's sequence to all.

TTL changes affect subsequent answers; they do not erase already cached answers.
Record negative-cache behavior and any provider activation delay separately. Keep
old origins/authorities available for the agreed transition where needed. A rollback
must consider caches, certificates, cookies, OAuth callbacks and schema compatibility,
not only switching one A record back.

## Verify after applying

Re-query authoritative data and a relevant recursive vantage point; record exact
responses and times. Check hostname/certificate coverage, proxy modes, redirects,
HTTP methods and the actual application routes affected. Origin health alone does
not prove public routing. Preserve unrelated domains and mail during application
cutovers. Do not use real customer actions as a smoke test.

For mail, verify exact supplied sending/receiving records and account/provider state.
An authorized controlled test can establish that message's observed delivery and
authentication; it does not prove reputation or future inbox placement. Check the
actual workflow—verification link, password reset or reply routing—when that is the
request. Separate configuration evidence from live mail and application evidence.

Keep the final state explicit: proposed, applied, authoritative, propagating,
application-verified or blocked. Finish independent safe work while retaining any
concrete missing permission/access/service decision. Carry previous authorization
forward; do not ask again for an already approved scoped update.
