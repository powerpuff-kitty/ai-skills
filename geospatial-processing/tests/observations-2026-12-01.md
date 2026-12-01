# Observed local checks — 2026-12-01

These are author-run deterministic helper checks, not fresh-agent trials or native
host activation evidence. Agent scenarios in `cases.json` remain `not_run`.
The parent integration review may retain additional evidence separately.

## Commands and outcomes

From the collection root:

    python3 -B -I -m unittest discover -s geospatial-processing/tests -p 'test_*.py' -v

**13 tests passed.** The same 13 tests passed again from a complete copy of
this skill folder in a fresh temporary directory, using Python isolated mode and no
sibling skill checkout. The bundled Skill Creator `quick_validate.py` accepted the
entrypoint. Every local Markdown link resolved within this skill folder.

Python runtime: `3.12.14`. CLI tests executed the actual helper in
child processes and verified exit 0/pass, 1/conflict and 2/unavailable. Test execution
performed no live provider call and no external mutation.

## Scope

Two- and three-axis controls, swapped axes, wrong heights, nodata preservation, frame/unit/vertical-reference mismatches, declared fit overlap, missing/duplicate IDs, invalid numbers/tolerances, arithmetic overflow and CLI exits.

No real CRS transformation, authoritative control independence, geoid grid, raster/terrain processing, topology, whole-area coverage, rendered registration or field accuracy was tested.
A helper pass only establishes its explicitly declared comparison scope. It does
not establish that an agent selects or follows the procedure, that labels supplied
by an input are truthful, or that a real project has satisfied all completion criteria.

## Evaluated source identities

| File | SHA-256 |
| --- | --- |
| `SKILL.md` | `fe34a46fb21257d69076a39b01d627c2a6afaf670f2d0729f5304c753782506a` |
| `scripts/check_controls.py` | `61fe56dca8b9e3255169af10c2195772752790c0ab7bddfeb0fba78b1fdc463c` |
| `tests/test_controls.py` | `dc0692d52786792a1d8540d753f9a0b3c746c8a02d7237939da5ffb81715d763` |
