# Observed local checks — 2026-12-01

These are author-run deterministic helper checks, not fresh-agent trials or native
host activation evidence. Agent scenarios in `cases.json` remain `not_run`.
The parent integration review may retain additional evidence separately.

## Commands and outcomes

From the collection root:

    python3 -B -I -m unittest discover -s domain-operations/tests -p 'test_*.py' -v

**15 tests passed.** The same 15 tests passed again from a complete copy of
this skill folder in a fresh temporary directory, using Python isolated mode and no
sibling skill checkout. The bundled Skill Creator `quick_validate.py` accepted the
entrypoint. Every local Markdown link resolved within this skill folder.

Python runtime: `3.12.14`. CLI tests executed the actual helper in
child processes and verified exit 0/pass, 1/conflict and 2/unavailable. Test execution
performed no live provider call and no external mutation.

## Scope

Pinned before snapshot, exact additive/set/remove/no-op changes, retained mail/TXT values, case-sensitive values, owner canonicalization, TTL/provider-attribute preservation and types, duplicate RRsets/operations, zone-boundary checks, CNAME conflicts and CLI exits.

No network queries, registrar/provider writes, public delegation, DNSSEC, TLS, origin, propagation or live mail/application verification was performed. No live domain was changed.
A helper pass only establishes its explicitly declared comparison scope. It does
not establish that an agent selects or follows the procedure, that labels supplied
by an input are truthful, or that a real project has satisfied all completion criteria.

## Evaluated source identities

| File | SHA-256 |
| --- | --- |
| `SKILL.md` | `fd9911f4e3b75c7268e2bc70e8f2646d7926c7078c294cf6d48444af9b65f446` |
| `scripts/check_dns_plan.py` | `4364c06f4536db30718ceb4d9995fd88ef1d9e2fae1fa0af941be6d5ce6ee1e8` |
| `tests/test_dns_plan.py` | `27789ee0e3e5703ddf1125cbe3560fb7d1c28a153b59cc51fbd02b0db4972053` |
