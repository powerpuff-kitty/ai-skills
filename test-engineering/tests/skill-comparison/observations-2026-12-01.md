# Explicit-procedure comparison — 2026-12-01

## Decision and method

This bounded comparison checked whether the new refactoring procedure could be
applied to a separate synthetic task, and whether a simple task distinguished it
from an existing procedure, a community reference, or no added skill.

All eight fresh delegated sessions received identical queue-export source and
the same accepted `Team queue` local edit. The task was to remove duplicated row
formatting while preserving both public entrypoints, callers, and protected files.
Each session had its own project and, where applicable, a pinned procedure copy.
The contract required stable ties, distinct missing-owner labels, empty strings,
materialized lists, unchanged inputs, and compatible views. The evaluator was
outside each participant's allowed directories.

Sessions used `fork_turns=none`, the parent's default model configuration, and no
per-arm override. Directory isolation was requested in the task prompt within a
shared filesystem; no OS sandbox or complete action-trace isolation is claimed.
The exact backend model ID, token usage, and comparable timing were not exposed.
No native host loader or implicit skill selection was tested.

## Inputs and result

| Arm | Supplied procedure | Observed task acceptance |
| --- | --- | --- |
| Baseline | Project contract and task only | 2 of 2 |
| Existing | `code-quality` from `804330f03ef9bc09c5e0908b53d91e467df10c03` | 2 of 2 |
| Reference | Community `karpathy-guidelines` from `multica-ai/andrej-karpathy-skills` at `2c606141936f1eeef17fa3043a72095b4765b9c2` | 2 of 2 |
| Candidate | New `refactoring` instructions from source `8ff519ba88f1310f3eace2be09d789166ca2ac0c` | 2 of 2 |

The reference was the community skill, not an instruction file authored by
Karpathy. Its copied payload had one extra trailing newline; the exact loaded
bytes are identified by each trial's hash. Other procedural resources and input
hashes are retained in the [result inventory](observed-runs/results.json).

Every output passed the same seven independent behavior/caller checks. The
contract, existing tests and user-edited view were byte-identical to their inputs.
Source review confirmed shared row formatting and retained public entrypoints.
All added and existing tests also passed when rerun by the coordinator. Candidate
reports record deliberate wrong-variant checks; the raw reports and tests are
retained for inspection rather than converted into a general superiority score.

**This fixture did not establish a task-success advantage for any arm.** One simple
task and two repetitions per arm provide transfer evidence for this case only.
Additional test count, a longer report, or a passing fixture is not a measured
quality/cost advantage. No failed planned queue trial was omitted.

## Retained evidence and replay

Each directory under `observed-runs/` contains the exact prompt, input hashes,
original final report, candidate formatter and added tests, independent assessment,
and the coordinator's test output. Participant-reported commands are not an
authenticated exhaustive action trace. The trial projects included a synthetic
Git baseline, followed by the same accepted heading edit; revision alone did not
identify that dirty input, so content hashes are recorded.

The [raw fixture](fixtures/queue-export/contract.md) is separate from the
[independent checker](check_queue_contract.py). The checker imports trusted
synthetic candidate code; it is not an arbitrary-code sandbox. Recreate a trial
by copying `fixtures/queue-export/`, changing the view heading from `Queue` to
`Team queue`, and overlaying that trial's formatter and added tests. Then run:

```sh
python3 check_queue_contract.py /path/to/recreated-trial
python3 -B -m unittest discover -v
```

Run the second command inside the recreated project. Fixture/checker adequacy was
tested separately:

```sh
python3 -m unittest discover -s test-engineering/tests/skill-comparison -p 'test_*.py' -v
```

All six checker tests passed. They accept the baseline and reject tie reordering,
iterator returns, merged owner policies, falsey-owner substitution and input
mutation. The tie regression passes the original score-only tests and fails the
identity-order contract. These six deterministic tests are not six model trials.

## Independent review and corrected evaluator

The [original independent review](review/implementation-review.md) identified a
local-import defect in the evaluator and a linked-root defect in the adapter
checker. Both were reproduced with failing regressions and corrected. The
[correction review](review/implementation-correction-review.md) confirmed both
fixes and found no new defect within that scope. [Source bindings](review/source-bindings.json)
map local review revisions to published commits with exactly identical Git trees.

The queue evaluator now supports ordinary local helper imports and restores
project-local module state between in-process assessments. Its expanded suite
passes **eight tests**, including a valid adjacent-module extraction and distinct
helper implementations in successive trials. All eight unchanged trial artifacts
were reassessed with the corrected evaluator and still passed all seven contract
checks; initial and post-review assessments are retained separately. The JSON
result inventory records both checker content hashes.
