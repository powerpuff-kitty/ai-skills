# Optional DNS plan comparison

Use [check_dns_plan.py](../scripts/check_dns_plan.py) to compare supplied before and
after RRsets with an exact declared change plan. This is a read-only offline check.
It does not query DNS, modify records, authenticate the plan or verify provider state.
The plan's author must establish real authorization and observe current state separately.

From this skill folder:

    python3 scripts/check_dns_plan.py tests/fixtures/app-before.json tests/fixtures/app-after.json tests/fixtures/app-scope.json
    python3 -I -m unittest discover -s tests -p 'test_*.py' -v

## Snapshot format

Both objects contain integer `format_version: 1`, `zone` and `records`. Names are
absolute ASCII/punycode names with a trailing dot, normalized case-insensitively.
IDN conversion and provider-relative names must be resolved explicitly before use.
Each RRset contains `name`, `type`, integer `ttl`, distinct non-empty string `values`,
and optional `attributes` for provider flags. One owner/type pair appears once.
Owners must be inside the declared zone. TTL supports 0 through 2147483647.

Values are opaque, case-sensitive strings. Normalize record-type-specific wire
representation deliberately in the export adapter; this helper does not parse MX,
TXT chunking, DNSSEC keys, addresses or provider aliases. In particular it must not
lowercase TXT verification tokens. Attribute JSON types are preserved: a boolean
flag is different from a numeric value. Retain provider flags missing from ordinary
zone-file exports, or mark their verification unavailable.

## Exact plan format

A plan contains integer `format_version: 1`, the same `zone`, `before_sha256` binding
the **exact before-file bytes**, and `changes`. The checker supports one operation
per owner/type pair:

- `set`: `{ "action": "set", "record": <complete RRset> }`. This explicitly replaces
  or creates that entire RRset, including TTL and flags.
- `add_values`: `{ "action": "add_values", "name": "accounts.example.test.", "type": "TXT", "values": ["new-token"] }`.
  This requires an existing RRset and preserves all previous values, TTL and flags.
- `remove`: `{ "action": "remove", "name": "old.example.test.", "type": "A" }`.
  This requires an existing RRset and explicitly removes it.

Use `add_values` for an additive verification task; a broad `set` would declare the
very replacement the reviewer may want to prevent. The helper compares the entire
resulting RRset inventory, so undeclared changes/deletions and extra records fail.
A no-op plan is valid when before and after agree. Rechecking the same old snapshot
cannot detect a live edit; obtain a fresh snapshot and rebind/review the actual delta.

## Results and limits

- Exit **0**, `pass`: the supplied after RRsets equal the declared plan applied to the bound before snapshot.
- Exit **1**, `conflict`: drift, unexpected changes or supported CNAME conflicts.
- Exit **2**, `unavailable`: missing/malformed/unsupported inputs.

CLI argument errors also exit 2 with usage. Inputs are UTF-8 JSON, at most 1 MiB
per file and 10,000 records/operations/values per array. Duplicate keys/RRsets,
non-finite numbers, boolean TTL and ambiguous operations are rejected. Output retains
all three input hashes. No file is written and no source instructions are executed.

A single-target CNAME must not coexist with another ordinary data type at its owner.
Apex CNAME/flattening requires a provider-specific review outside this wire-style
format and is not certified by the helper. General RDATA validity, delegation, DS,
DNSSEC signing, proxy activation, TTL propagation, TLS, origins, mail delivery and
actual plan authorization remain unverified. A pass cannot approve a cutover by itself.
