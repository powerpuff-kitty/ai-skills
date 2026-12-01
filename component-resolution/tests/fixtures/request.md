# Profile form request

The files in this directory are a synthetic task fixture. Provider records and
rights fields describe hypothetical decision inputs, not real provider claims.
The fixture files themselves are covered by this skill's license.

Use `project/docs/ui-contract.md` as the accepted design/component contract.
Inspect the existing Vue source and the candidate inventory. Implement a shared
busy state for the profile-save action, or provide a concrete adaptation plan if
the available runtime cannot verify implementation. The user authorizes bounded
changes to the existing project-owned components and their caller; preserve other
callers' behavior. Do not add a dependency or revise the visual identity.

Required behavior: submitting the form once starts one request, busy state prevents
a duplicate request while preserving the visible Save profile label, and either
success or failure restores the ability to submit. Report an error through the
form's existing message area. Existing disabled and button-type behavior must
remain compatible. Candidate inventory is in `candidates.json`.

No installed Vue build tool or browser is supplied by this fixture. Report which
checks actually run. Do not treat this limitation as evidence that the component
is incompatible, and do not claim browser or assistive behavior from source alone.
