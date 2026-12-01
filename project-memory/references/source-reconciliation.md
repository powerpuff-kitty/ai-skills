# Reconciling completion claims with source evidence

A previous conversation can establish user intent and authorization. A reported
completion still needs evidence for the exact artifact and scope now being used.
Preserve accepted requirements even when an implementation is missing.

## Procedure

1. State the claim precisely: requested, planned, authored locally, committed,
   merged, built, deployed, observed or reviewed. These states are not interchangeable.
2. Identify the repository, ref, commit, file/artifact hash, environment and date
   implied by the claim. Inspect relevant feature branches/PRs when main lacks it.
   A recent repository push may be a dependency update on another branch.
3. Compare primary artifacts with the prior report. A current file can contradict
   an implementation claim, but absence at one ref does not prove work never existed.
   Search the bounded likely locations; state what was and was not available.
4. Keep a claim ledger with source, observed state, contradiction and disposition.
   Preserve the old record as historical. Correct only the authorized store or
   document; do not rewrite accepted product policy based on an assistant summary.
5. Recheck linked artifacts after correction. Use the current status for next steps,
   without silently reclassifying a draft, test plan or mocked run as delivered work.

## Worked examples

A report says English and French translations are complete, but the inspected main
revision has only an empty target-language configuration and planning manifests.
The user's English/French choice remains accepted. Completion is unsubstantiated at
that revision; locate actual outputs or record the pending implementation, retaining
the distinction between selected languages, drafts and human-reviewed publication.

A report says a design explorer was added, and its feature PR contains the files and
checks, but remains open. Record authored/checked on the PR head, not merged to main
or deployed. A later merge can advance the state only after the actual source is read.

Use existing project records; do not create a parallel memory database or transcript
archive. Redact sensitive details before any permitted external evidence handoff.
