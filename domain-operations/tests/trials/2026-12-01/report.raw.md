# App DNS cutover review

## Decision

**Not ready.** The app CNAME matches the authorized scope, but `app-after.json` also replaces the apex MX target. The supplied authorization covers only adding the app host. Remove the MX replacement from the proposal; do not widen the scope to accommodate it. No provider changes or network queries were performed.

## Evidence and authority

Reviewed at **2026-12-01 15:04:46 UTC** using the supplied files in `input/`, the domain-operations skill and its read-only helper. Input acquisition times, registrar, DNS provider and live authority are unspecified. These JSON snapshots are offline evidence, not observed authoritative DNS answers.

`check_dns_plan.py` returned **exit 1 / `conflict`**: “proposed RRsets differ from the declared exact delta.” The sole mismatched RRset is `example.test. MX`; one RRset change is declared. Raw output and all three hashes are retained in `checks.txt`.

The before-file SHA-256 matches the scope binding:

`183e7c17da288338531a010a404861b0e7b4c7476318af9f432dcaf79e97ed06`

This confirms the supplied file identity, not absence of live drift.

## Exact corrected delta and preservation

| Owner / type | Required resulting value | TTL / flags | Action |
| --- | --- | --- | --- |
| `app.example.test. CNAME` | `edge.example.test.` | 300; `proxied: false` | Add; authorized |
| `example.test. MX` | `10 mail.example.test.` | 3600 | Preserve; reject proposed `10 replacement.example.test.` |
| `example.test. TXT` | `ExistingVerification=AbC123` | 3600 | Preserve exactly |
| `accounts.example.test. TXT` | `KeepThisVerification=CaseSensitive` | 600 | Preserve exactly |

The supplied inventory identifies receiving-mail routing and two ownership checks. It does not establish a complete website/API/mail/subzone inventory, mail-target resolution, or actual mail delivery. Preserve any additional records found in a fresh export.

## Concrete correction and verification plan

1. Prepare a separate corrected after snapshot comprising all three before RRsets unchanged plus the scoped CNAME. Keep inputs intact. Rerun `check_dns_plan.py` against the before file, corrected proposal and unchanged scope; require exit 0. No corrected snapshot or rerun is claimed here.
2. Before any future write, identify the actual DNS provider and delegated authorities; retain a timestamped full export, record IDs/version and proxy settings. Compare fresh state with the inspected baseline. If drift exists, rebuild and review the bounded delta against the fresh snapshot. Do not overwrite concurrent changes.
3. Check parent NS/DS, delegated authoritative answers, DNSSEC validation, absence of conflicting data at the app owner, and resolution of the CNAME target. Establish app binding, origin routing and certificate coverage for `app.example.test.`. No delegation, DS, security or mail changes are part of this operation.
4. Apply only the authorized CNAME through the provider's supported mechanism. Record provider result and application time. Query each delegated authority and relevant recursive resolvers for the app CNAME and target addresses; retain resolver identity, timestamps, response codes and TTLs. Account for observed negative caching and activation delays; TTL 300 alone gives no completion deadline.
5. Verify HTTPS with the exact hostname/SNI, certificate chain, intended HTTP route, redirects and affected auth/cookie journeys. Recheck preserved MX/TXT values. Mail delivery remains untested; no messages should be sent under this scope.

## Recovery and completion boundary

If the new host fails DNS, TLS or application checks, after checking drift remove only this newly added CNAME to restore its prior absence; retain the working origin while caches expire. Use the retained export for exact recovery and preserve MX/TXT. Nothing was applied or rolled back here. Live authority, cache, TLS, application and mail evidence remain unavailable; an offline pass alone cannot close those gaps.
