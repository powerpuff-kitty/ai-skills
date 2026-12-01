# Documentation tied to delivery evidence

Keep intent, implementation and observations distinguishable in durable docs.

| Claim | Minimum relevant evidence |
| --- | --- |
| Accepted requirement | User decision or designated project authority. |
| Implemented in source | Exact ref/revision and affected source paths. |
| Merged | Destination branch contains the change. |
| Build/test passed | Actual command/run, artifact identity, environment and scoped outcome. |
| Deployed | Target environment and observed deployed artifact/configuration. |
| Reviewed language/visual output | Named scope, actual artifact and recorded review evidence. |

When updating a status page, inspect the current owner document, relevant source and
feature PRs. Preserve historical observations and qualifiers; do not turn a future
roadmap item into present behavior or promote a passing mock into a live check.
Replace stale present-tense wording with the evidence-supported state and a precise
remaining step. Keep accepted requirements even when their implementation is absent.

## Worked corrections

- A translation scaffold has chosen languages but no extracted text or drafts.
  Describe configuration complete and translation pending. Export capability is
  not established by naming an output folder.
- A feature exists on a tested PR head. Link that revision and identify it as a
  candidate until merged. Recheck the target branch before changing the status.
- A provider migration returns schema-valid synthetic results. Document functional
  coverage and known failures; do not claim domain accuracy without its evaluation.

Use a compact claim/evidence/status table only where it serves the existing document.
Do not duplicate canonical decisions, invent missing evidence or erase contradictory
history. After editing, check the exact referenced paths and status-bearing statements.
