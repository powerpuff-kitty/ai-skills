# Refactoring method and reuse decisions

- [Establish a contract](#establish-a-contract-before-changing-structure)
- [Select an abstraction](#select-the-useful-abstraction)
- [Worked extraction](#worked-extraction-preserve-two-public-summaries)
- [Worked non-extraction](#worked-non-extraction-different-zero-semantics)
- [Migrate and recover](#migrate-and-recover-safely)

## Establish a contract before changing structure

Start at a real caller boundary. An implementation's tests can accidentally hide
properties its callers rely on: materialized versus lazy results, stable tie
ordering, object identity, mutation, exceptions, cleanup, transaction boundaries
or asynchronous completion. Record only properties supported by accepted
requirements, callers or defensible characterization. Flag contradictory evidence;
do not promote every accidental behavior into permanent policy.

Keep the original reproduction and baseline diagnostics. A preexisting failure
may be unrelated, but an identical failure name does not prove that its cause or
scope is unchanged. Record the relevant assertion/output and inspect changed
dependencies. If a required baseline cannot run, use available source evidence
and bounded checks, then report that limit.

## Select the useful abstraction

| Decision | Evidence that supports it | Verification focus |
| --- | --- | --- |
| Extend an existing abstraction | It already owns the same contract and the new use fits its invariants | Existing consumers and the new boundary case |
| Extract a private shared operation | Callers repeat the same operation and can retain their distinct public contracts | Both wrappers, output shape, errors and side effects |
| Compose existing operations | Responsibilities can be separated without a broad configuration surface | Ordering, lifecycle and integration boundaries |
| Keep implementations separate | Similar syntax represents different accepted rules or ownership | Divergent cases that must remain distinct |

A single-use helper can still clarify a difficult invariant or isolate an effect.
Several similar functions can still require different abstractions. Explain the
specific maintenance benefit instead of applying a line-count, repetition-count
or dependency-count threshold. When reusing external source, retain its source,
version and applicable license notices and follow the project's dependency rules.

## Worked extraction: preserve two public summaries

Suppose two reporting functions each count jobs by their `state`. Accepted callers
expect these different shapes:

```python
queue_summary(jobs) == {"counts": {"ready": 2, "failed": 1}, "total": 3}
audit_summary(jobs) == {"states": {"ready": 2, "failed": 1}, "has_failed": True}
```

The structural goal is to maintain state counting in one place. Both callers use
finite sequences of mappings with required `state`; missing `state` raises
`KeyError`. Each call returns new summary/count mappings and leaves input intact.
Capture those contracts before changing the duplicated counting loops.

An appropriate implementation keeps the wrappers and extracts their shared part:

```python
def _counts_by_state(jobs):
    counts = {}
    for job in jobs:
        state = job["state"]
        counts[state] = counts.get(state, 0) + 1
    return counts


def queue_summary(jobs):
    return {"counts": _counts_by_state(jobs), "total": len(jobs)}


def audit_summary(jobs):
    counts = _counts_by_state(jobs)
    return {"states": counts, "has_failed": counts.get("failed", 0) > 0}
```

Validate both public shapes, empty input, repeated states, missing required data,
input preservation, and separate mutable results across calls. A generic
`summarize(jobs, output_key, include_total, failure_flag, ...)` would enlarge the
API without helping these callers. Returning only the count mapping would break
them even if a unit test of counting remained green.

The evidence record should state that the duplication was removed while the two
public contracts were retained, give actual check results, and identify any
unverified consumers. Removing the wrappers requires a separately authorized
caller migration.

## Worked non-extraction: different zero semantics

A request timeout and a polling interval may both parse an integer and reject
negative values. Their accepted contracts differ: a zero timeout is invalid;
a zero polling interval disables polling. Do not consolidate them into one
validator that treats zero uniformly merely because most lines match.

Reuse a parsing primitive only if its accepted type/error contract is shared.
Keep policy checks at their owning boundaries and verify zero, negative and
malformed input for each. Avoid inventing a configurable validation framework to
justify eliminating a few repeated lines.

## Migrate and recover safely

For an authorized public API change, inventory exports, tests, in-repository
callers and known downstream consumers. Introduce the compatible entrypoint or
adapter, migrate consumers in the agreed order, verify both paths, then remove
the old path only under the accepted deprecation policy. Unknown consumers are
an uncertainty to report, not proof that removal is safe.

Use a task-local patch or checkpoint to undo a failed transformation. Restore
only owned changes; do not discard preexisting edits, remove unrelated files or
overwrite another writer's work. A check failure is a signal to examine evidence,
not an instruction to keep retrying indefinitely. Reassess when the required
behavior is unclear or the next change would exceed the accepted boundary.
