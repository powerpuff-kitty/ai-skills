# Service cutover with a database and edge runtime

Use this method when the authorized release includes service routing, runtime
configuration or database evolution. It is portable; Cloudflare/Neon are worked
contexts, not required accounts or an instruction to create infrastructure.

## Bind the candidate

Record the exact source revision, built artifacts and hashes, intended environment,
runtime compatibility settings, migration IDs, configuration identity and existing
rollback versions. Record secret names and locations only; never values. Distinguish
an operator's local configuration from deployed bindings. Carry forward already
granted release authority and its scope; do not ask for it again without a new
consequential decision or drift.

## Rehearse the transition

1. Inventory affected hosts, assets, APIs, callbacks, cookies, CORS, scheduled jobs,
   queues and database clients. Preserve existing source-of-truth ownership.
2. Verify schema compatibility for both old and new code. Prefer an accepted staged
   expansion/backfill/cutover/retirement sequence where needed. A Worker rollback
   cannot undo a schema or external side effect.
3. Use isolated staging identities and bindings. Apply required migrations in the
   documented order, deploy the exact candidate and verify routing and persistence.
4. Exercise a complete user journey and its important failure/retry path: account
   isolation, streaming cancellation, queued completion, export or webhook replay
   as relevant. A health endpoint is only a liveness observation.
5. Execute the authorized promotion through native gates. Observe deployed version
   and configuration, not just a successful upload. Recheck public routes, origin
   security, callback destinations, jobs and indexing policy after propagation.
6. If a criterion fails, stop further promotion, identify actual partial state and
   use the compatible recovery path. Preserve diagnostic evidence and acknowledged
   business operations. Do not restore an unrelated database over current data.

## Two examples

For a same-origin account app, verify both accounts through the deployed edge and
database policy. Session invalidation and deletion must survive pooling/caching.
Check email link hostnames and expiry; mocked mail cannot prove inbox delivery.

For a marketplace frontend retirement, release the new API and consumers in their
accepted compatibility order. Test old read URLs and mutation/callback behavior
separately. Do not redirect and replay old mutations. Retire a host only after its
known consumers and provider callbacks have migrated.

Use the [cutover record](../assets/cutover-record.md). State separate results for
source, local artifact, staging and production. Do not turn a dry run into a live
deployment observation. Keep published provider prices/limits dated if used.

Source patterns: [Lahaku retirement](https://github.com/powerpuff-kitty/lahaku/blob/fe5de74b9069168c50ca590b8901b35e755a78b5/docs/runbooks/nuxt-v2-retirement.md),
[Les Artemisia launch contract](https://github.com/powerpuff-kitty/les-artemisia/blob/7e834eeb7d60deeb893edb76fd16c1876c37d50a/.agentic/docs/operations/cloudflare-deployment.md).
Consult current [Cloudflare deployment documentation](https://developers.cloudflare.com/workers/configuration/versions-and-deployments/)
and [Neon branching documentation](https://neon.com/docs/introduction/branching)
before provider-specific operations.
