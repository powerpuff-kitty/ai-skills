# Adapter consistency observations — 2026-12-01

## Initial package checks and identity

These are local package and synthetic snapshot checks with Python 3.12.14.
The baseline repository commit was `804330f03ef9bc09c5e0908b53d91e467df10c03`;
the changed inputs are identified below because that commit does not contain
these changes. No native coding host was installed or run. The initial agent acceptance
cases remained `not_run`; these checks are not a model benchmark. The table
identifies this initial snapshot, before the follow-up below.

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

## Follow-up: incomplete payload failure

A later fresh delegated trial copied the executable checker but omitted its
required local `tests/validate_adapter_assets.py` module. That trial failed at
startup with `ModuleNotFoundError` and exit 1. This was an incomplete evaluation
payload, not a result from the byte checker. The original report is retained
separately rather than counting the checker as having passed.

The checker now reports JSON `status: unavailable` and exit 2 when its local
validator cannot import, with a specific complete-folder instruction. A new
subprocess regression copies only the script and verifies this outcome without
a traceback. The same suite command now passes **43 tests**.

| Follow-up input | SHA-256 |
| --- | --- |
| `scripts/check_adapter_sync.py` | `9ac97ef699de7231b897af0e74e81270432692a67f6978be1f87bdeab4f653b3` |
| `tests/test_adapter_sync.py` | `639b25f5bdf0e1439f934d8f9651938b57172facc1ca690bcac2b0655ac643d3` |

The complete skill remains the supported distribution unit. This error handling
does not make partial installations valid or prove host loading.

## Fresh transfer tasks and independent correction

The first [original report](observed/adapter-transfer/report.md) found the changed
canonical route and unrequested optional profile, but its checker could not start
because the trial copy omitted the required validator. Preserve that blocked
checker outcome. The [corrected fresh trial](observed/adapter-transfer-2/report.md)
received the same raw task plus the local validator; it returned the expected
structured conflict with seven passing checks and two failures. The coordinator
repeated that exact checker command and verified both snapshots stayed unchanged.
Both prompts, input hashes and assessments are retained beside their reports.

Both sessions used `fork_turns=none`, explicit skill paths and the inherited parent
model configuration. No exact backend model ID, full action trace or native host
loading is claimed. The second trial proves this scoped review outcome, not
automatic host discovery or installer idempotence.

A separate independent source review then found that a linked snapshot root
bypassed descendant symlink rejection. The root and ancestor policy is now
explicitly enforced. Both new regressions failed before the fix and pass after
it; the adapter suite now passes **45 tests**. The reviewer rechecked linked
before/after roots, relative paths and linked ancestors, while ordinary paths
remained accepted. No writes or file contents are emitted by the checker.

Final corrected checker SHA-256: `661bccb0f722adfc959c370ab116696cc6d9bf979b8bc484c0a134d9aaa085ca`.
Final snapshot-test SHA-256: `a78304dce6d9aa01f303966e3ec785fa6cd998f1bb61b16835dbc62b41d6a684`.
The corresponding reviewed source is published at
`021ecd95671b97818f2103a549ade72b4d47366e`.
