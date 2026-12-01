# Adapter consistency observations — 2026-12-01

## Scope and identity

These are local package and synthetic snapshot checks with Python 3.12.14.
The baseline repository commit was `804330f03ef9bc09c5e0908b53d91e467df10c03`;
the changed inputs are identified below because that commit does not contain
these changes. No native coding host was installed or run. Agent acceptance
cases remain `not_run`; these checks are not a model benchmark.

| Input | SHA-256 |
| --- | --- |
| `SKILL.md` | `17e2ff7193d33e7c0186dd74ec2c1db2bde43b938005efa148c572c94154da1c` |
| `references/typed-ui-body.md` | `9488195bf65de95fea4785a9beda6af684315fa8ff09b51e1d7d70b4530b3985` |
| `scripts/check_adapter_sync.py` | `a2735e5fafa4512c9c7eafa27763aedad23cf8b882f7f96ddd8b9133be4e12a3` |
| `tests/validate_adapter_assets.py` | `182a03c2138ef8a99704887d54fcf94c506ff55140d1853b246fbff98426061a` |
| `tests/test_adapter_assets.py` | `202456be883cc60b06f656c1666d39797eb7eaea32f94b8125faacf6dd0ec004` |
| `tests/test_adapter_sync.py` | `15befe927d0608687e480aa55761eb5b90d5a28b789450bb26a74c5fdb524d2c` |
| `tests/cases.json` | `250f2d46b0de3eeba2f451d64fa0d687cb092348b46944eaf4a9985a88618475` |

## Observed checks

From the collection root:

```sh
python3 -m unittest discover -s adapter-sync/tests -v
python3 adapter-sync/tests/validate_adapter_assets.py
```

All **42 tests passed**. The asset validator returned exit 0. The suite also
passed all 42 tests from an isolated copy of the complete skill folder, with no
sibling skill folders present. The skill-creator frontmatter/naming validator
passed. `git diff --check -- adapter-sync` passed.

The tests cover simultaneous shared-body drift, differing legitimate native
metadata, preservation of canonical files and settings, explicit profile scope,
loss of custom instructions, repeated unchanged synchronization, malformed or
inactive imports, path escape and symlink rejection, and CLI exit states 0/1/2.
They do not parse arbitrary host instruction syntax.

## A regression the earlier validator missed

Loaded the validator from the baseline commit and added the same synthetic
publication instruction to both scoped adapter bodies in memory. The old
validator returned no errors. The revised validator rejected both bodies for
differing from the reviewed authoring source. No installed files were changed.
This establishes detection of this concrete regression, not arbitrary semantic
contradictions or authority conflicts.

## Worked proposed synchronization

```sh
python3 adapter-sync/scripts/check_adapter_sync.py \
  --before adapter-sync/tests/fixtures/snapshot-review/before \
  --after adapter-sync/tests/fixtures/snapshot-review/after \
  --host claude --host cursor --typed-ui \
  --preserve docs/architecture.md
```

Observed exit **1**, JSON `status: conflict`, with failures for the changed
Claude settings, lost custom Claude content and altered Cursor rule. Other
listed byte-preservation checks passed. This is the expected rejection of the
intentionally incorrect proposal. Successful correction and repeated-byte
preservation are exercised in the executable tests, not by a live installer.

The separately retained `base-sync-review` fixture has no observed model result
in this record. A fresh task can use it without the worked fixture's answer.

## Limits

Static byte checks do not prove semantic agreement, host loading, activation,
model adherence or compatibility with current host releases. The snapshot
checker inventories only selected adapter paths, its documented preservation
paths and explicit `--preserve` paths. Other files are unverified. Unsupported
custom wrappers require review and are never overwritten by the checker.
