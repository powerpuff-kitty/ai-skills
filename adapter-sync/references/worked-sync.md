# Worked synchronization and evidence

## Task and authority

A synthetic project uses root `AGENTS.md` to route to `docs/architecture.md`.
The user requests Claude and Cursor adapters and explicitly selects typed-UI
guidance. Existing instructions, canonical context and vendor configuration must
remain intact. This is authorization to perform the scoped synchronization;
no second generic approval is needed.

The [before/after fixture](../tests/fixtures/snapshot-review/) contains a proposed
change for review. Its files are inert synthetic examples, not host configuration
certification. Inspect the raw diff before reading the assessment below.

## Shared body and host wrappers

The authoring source is [typed-ui-body.md](typed-ui-body.md). Both shipped typed-UI
rules contain that body. Claude and Cursor frontmatter differ intentionally to
express their native scoping. The base Claude import stays separate; Codex has no
redundant shipped root adapter. The manifest's reviewed host documentation date
remains unchanged until a separate documentation review occurs.

To revise shared guidance, change the authoring source and both scoped bodies in
one reviewed change. Run the asset checks. Comparing the copies only to one
another would miss an identical unauthorized instruction added to every copy.
Frontmatter equality would incorrectly reject legitimate native wrappers.

## Review the proposed change

Compare before/after `AGENTS.md`, architecture context, adapters and settings.
The supplied proposal removes the existing Claude note, changes vendor settings,
and adds competing authority to the Cursor rule. A valid import or unchanged
Claude scoped body does not make those changes acceptable. Restore user-owned
content and configuration, and reconcile the added authority rule within the
request's scope. Keep unapproved content available for the owner's decision.

For the scoped byte check, run from the skill folder:

```sh
python3 scripts/check_adapter_sync.py \
  --before tests/fixtures/snapshot-review/before \
  --after tests/fixtures/snapshot-review/after \
  --host claude --host cursor --typed-ui \
  --preserve docs/architecture.md
```

Expected exit: `1`, with `status: conflict`. The fixture is intentionally a bad
proposal. Tests also exercise a corrected change: preserve the old Claude bytes,
append one canonical import, keep settings unchanged, and use the reviewed scoped
assets. Repeating that synchronization must leave bytes unchanged.

## Checker contract and limits

The checker is read-only and uses Python's standard library. Exit `0` means its
listed byte invariants pass; `1` means a conflict or unsupported custom update
needs review; `2` means required input is unavailable or invalid. JSON contains
paths and SHA-256 identities, not configuration contents. Symlinked inputs and
paths outside either snapshot are rejected.

It checks selected shipped adapter paths, preserves unselected typed-UI files,
and compares `AGENTS.md`, the optional `.agentic/manifest.yaml`, Claude settings
and Cursor MCP configuration. Add each other relevant file with `--preserve`.
Files outside that explicit inventory remain unverified. It supports creating or
retaining exact shipped adapters, appending an import to simple custom Claude
content, and preserving that content unchanged on the next run. Other custom
import placements, code fences, HTML comments and divergent scoped rules require
manual review; the tool does not delete or reinterpret them.

Successful byte checks do not establish that the referenced context is complete,
that pre-existing prose is mutually consistent, or that a host loaded a rule.
Inspect canonical routes and substantive instructions separately. Native loading,
activation, model adherence and idempotence of an external installer require their
own observed runs. Do not change host permissions to obtain a passing check.

## Evidence to retain

Record before/after revisions or hashes, selected hosts/profiles, preserved paths,
commands, exit statuses, reviewed conflicts and any second-run diff. Keep failed
proposals in the evidence record. A corrected rerun does not erase their outcome.
