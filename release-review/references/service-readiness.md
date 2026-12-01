# Reviewing a service candidate

Bind each required check to the candidate artifact, environment and configuration
under review. Do not reuse a green result for another commit, build or binding set
without an explicit equivalence argument. Preserve the existing project's required
gates and distinguish absent evidence from a demonstrated failure.

For edge/database releases, inspect deployed route and binding inventories, migration
ordering, old/new schema compatibility, tenant/session isolation, queued work and
provider callbacks. Request the smallest useful primary evidence for the candidate.
A build, dry run, health response or mocked provider has a narrow scope.

Evaluate rollback as multiple layers: code/assets, configuration, schema/data and
external effects. A binary rollback is insufficient when the old code cannot read
the new schema or when an acknowledged external action may be replayed. Require
only the recovery evidence appropriate to the accepted release risk.

## Worked disposition

A synthetic candidate has passed unit tests and staging health. Its streaming route
was tested against a mocked provider, account isolation was tested through the real
staging database, and a destructive migration prevents the previous build from
starting. Record the first three observations exactly. If compatible recovery is a
required release gate, return no-go for that gate until it has a viable plan and
required evidence; do not label the candidate production-ready from health alone.

For a static content release with no schema or live provider changes, do not impose
this entire service matrix. Check the actual artifact, routes, assets, publication
scope and accepted recovery procedure. Conditional approval must name its conditions
and cannot override a required failed gate or authorize publication itself.

Pattern: [Lahaku retirement and cutover contract](https://github.com/powerpuff-kitty/lahaku/blob/fe5de74b9069168c50ca590b8901b35e755a78b5/docs/runbooks/nuxt-v2-retirement.md).
