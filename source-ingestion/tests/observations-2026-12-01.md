# Observed local checks — 2026-12-01

These are author-run deterministic helper checks, not fresh-agent trials or native
host activation evidence. Agent scenarios in `cases.json` remain `not_run`.
The parent integration review may retain additional evidence separately.

## Commands and outcomes

From the collection root:

    python3 -B -I -m unittest discover -s source-ingestion/tests -p 'test_*.py' -v

**12 tests passed.** The same 12 tests passed again from a complete copy of
this skill folder in a fresh temporary directory, using Python isolated mode and no
sibling skill checkout. The bundled Skill Creator `quick_validate.py` accepted the
entrypoint. Every local Markdown link resolved within this skill folder.

Python runtime: `3.12.14`. CLI tests executed the actual helper in
child processes and verified exit 0/pass, 1/conflict and 2/unavailable. Test execution
performed no live provider call and no external mutation.

## Scope

Capture hashes, source-qualified IDs/revisions, exact unknown/known clocks, receipt clocks, normalized duplicates, conflicting source revisions, partial/unavailable/empty distinctions, malformed/duplicate-key/non-finite JSON and CLI exits.

No live acquisition, first-seen storage, leases, transaction/acknowledgment recovery, source rights, value/unit mapping or actual consumer behavior was tested.
A helper pass only establishes its explicitly declared comparison scope. It does
not establish that an agent selects or follows the procedure, that labels supplied
by an input are truthful, or that a real project has satisfied all completion criteria.

## Evaluated source identities

| File | SHA-256 |
| --- | --- |
| `SKILL.md` | `d453d7eb9d2c0a9730dc1dec16ec8cab0f4b4abf834c95234b95e3918f5942cc` |
| `scripts/check_lineage.py` | `70cb742004f50fc514d028cd5f181c8f9666fbba61950c33d16aa64c711e67f4` |
| `tests/test_lineage.py` | `e1d8a9bf0c70e1262c9dcd2a369899ea30e44b55fc11c2a5f325dcf3af9a6574` |
