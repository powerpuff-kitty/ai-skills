# Worked resolution: submit action

This example uses synthetic project and provider records. Names, APIs, revisions
and rights fields below are illustrative inputs, not claims about real libraries.

## Need and discovery

The accepted project uses Vue 3, semantic CSS tokens and an internal component
registry. The request is to add a busy submit action to a billing form, retaining
its existing accessible label and preventing duplicate submission. The task
authorizes local implementation using approved primitives; no new dependencies
are needed. The authority is `docs/ui-contract.md`, with no Harness requirement.

Search `src/components`, exports, registry entries, stories and current callers.
Read the source at the reviewed revision; a search hit or screenshot does not
establish that a required state exists.

| Candidate and evidence | Coverage | Compatibility and provenance | Decision |
| --- | --- | --- | --- |
| Project `ActionButton.vue`, export and busy-state story at fixture revision A | Native button; `type`, `disabled`, `busy`, label slot | Vue 3, existing semantic tokens, project-owned source | Reuse unchanged |
| Internal `LegacyButton.vue`, exact source at revision B | Disabled only; emits a different activation event | Same framework; old public contract | Unnecessary migration for this need |
| External `BusyButton.tsx`, supplied source at revision C | Busy label and disabled state | React runtime; synthetic record has no verified redistribution terms | Incompatible for direct use; do not copy source |

The selected component already satisfies the contract. Add the caller's `busy`
binding and preserve `type="submit"`; connect result/error reporting to the form.
Avoid creating a `BillingButton` merely to rename the same component. Styling
continues through project semantic tokens. A provider's color or spacing does not
become a new identity rule.

## When the answer changes

If the approved component lacks busy behavior, inspect all its callers before
extending it. A backward-compatible `busy=false` default can preserve existing
usage, but only if activation, labeling, form behavior and event semantics remain
compatible. Add the required state and a caller-level check; do not infer safety
from a typecheck alone.

If the requirement is navigation, compose/use the project's link primitive.
Avoid forcing link and action semantics into one component solely because their
appearance matches. Create a new primitive only when the discovered contracts
cannot reasonably express the required behavior, and document the specific gap.

For a compatible external candidate, record exact source/revision, required
dependencies, license and notices, and the adaptation diff. Preserve required
notices in the adopted copy. Unknown rights or compatibility limit that candidate;
they do not block independently authorized work on an approved internal component.
Do not install an external dependency without scope authorizing that installation.

## Verification and adoption

Establish the baseline caller behavior. Check one submission per activation,
suppression during busy state, disabled behavior, label continuity, error recovery,
and the unchanged callers' event/form contracts. Record the commands and actual
results. Where runtime checks cannot run, report that gap instead of presenting a
markup review as observed keyboard or assistive behavior.

Adopt the project-owned component as the implementation source, list migrated
callers and retain a scoped rollback. Future provider refreshes require a diff
against the adopted revision rather than blindly overwriting local adaptations.
Use the [resolution record](../assets/resolution-record-template.md) to retain the
decision and its evidence. The separate [fixture request](../tests/fixtures/request.md)
provides a related raw task with a different starting component contract; its
acceptance cases are not evidence of an executed agent run.

For an inspectable completed adaptation, see the retained
[button](../tests/observed/profile-busy/components/Button.vue),
[form caller](../tests/observed/profile-busy/ProfileForm.vue), and
[source-bound report](../tests/observed/profile-busy/report.md). This separate
synthetic task extended a default-false busy prop and preserved existing callers.
Its JavaScript control-flow checks are recorded in the
[observations](../tests/observations-2026-12-01.md); Vue/browser/assistive behavior
remains unverified. The task was executed before this completed answer was linked.
It is now a worked example, so use a different raw task for future uncoached trials.
