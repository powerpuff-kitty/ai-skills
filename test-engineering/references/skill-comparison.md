# Comparing skill and procedure behavior

Use a bounded comparison when a change claims to improve task outcomes. Evaluate
the task's observable result, not how convincingly an agent praises the procedure.
For ordinary regression checks, use the existing project test runner instead.

## Define the comparison before execution

Record the decision the comparison informs, available time/cost budget, accepted
task contract and scoring rules. Select realistic fixtures with public callers,
boundary cases and an intentionally wrong outcome that the checks reject. Keep
expected answers and scoring notes outside each participant's allowed workspace.
Fixtures are synthetic unless their provenance establishes otherwise.

Choose only arms that answer the question, for example:

| Arm | Supplied procedure |
| --- | --- |
| Baseline | Existing project instructions, with no added candidate skill |
| Existing | The currently accepted skill at its recorded source revision |
| Candidate | The revised skill and its complete required local resources |
| Reference | An explicitly identified external procedure, when useful |

Keep the task, starting files, model/configuration, tools, permissions and budget
matched. Never disable established project or safety rules to manufacture a
baseline. Declare unavoidable differences. Preserve tool/model identity only to
the extent exposed; do not infer a provider model ID from a role label.

Use at least two fresh repetitions per arm before comparing an unstable outcome
when the budget permits. Vary arm order or interleave runs to reduce order effects.
One task with two repetitions is a small observation, not a population benchmark.
If the budget supports only a case study, describe it that way.

## Isolate, execute and retain

Start each trial from the same immutable input copied to a separate disposable
workspace. Hash the inputs and supplied instructions. A Git HEAD alone does not
identify uncommitted changes. Use a new session without inherited author history
when the host supports it. Supply the actual task and required source; omit the
author's diagnosis, desired verdict, prior trial reports and hidden answers.
Do not let participants inspect other arms or write the source collection.

Preserve the exact prompt, final response, produced diff/artifacts, commands and
available raw output. Use the [trial record](../assets/skill-trial-record-template.json)
to record what is and is not exposed. Full action traces and token usage may be
unavailable; leave them unknown. A trial that times out, is misbound, fails to load
the intended instructions or returns no artifact remains in the result inventory.

For a native-host test, verify the host's actual project and attached instruction
identity before task execution. A fresh delegated session with an explicit skill
path can test task behavior, but cannot establish automatic discovery, implicit
selection or another host's compatibility. Keep these claims separate.

## Assess against the task contract

Run the same independent checks against each candidate. Check behavior, caller
compatibility and relevant side effects; include negative inputs and state
transitions where the contract requires them. Check for scope violations, weakened
tests, hidden baseline failures and unsupported verification claims. Independently
review what executable checks cannot establish; retain the raw report before
reconciling disagreements. A participant's self-reported pass is evidence to verify.

Separate these outcomes:

- Fixture/check validation: the checker accepts a known correct result and rejects
  a relevant wrong one.
- Task acceptance: the produced artifact meets the specified observable contract.
- Procedure adherence: the observed actions follow the supplied procedure.
- Host integration: intended instructions were actually discovered and loaded.

Record accepted, failed, blocked, interrupted and not-run trials, with reasons.
Do not silently remove failed runs or count an unavailable check as a pass. If an
arm is revised after seeing a failure, give it a new identity and a fresh workspace;
retain the earlier result. Stop at the agreed budget or when the intended decision
has sufficient evidence. Report uncertainty and modest sample sizes without an
unsupported overall score, success-rate claim or cost estimate.
