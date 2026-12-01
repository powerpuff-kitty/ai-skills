# Component reuse observations — 2026-12-01

A fresh delegated session (`fork_turns=none`) used the explicit component-resolution
procedure against the separate [profile task](fixtures/request.md). The input
procedure came from the implementation snapshot published at
`8ff519ba88f1310f3eace2be09d789166ca2ac0c`; exact loaded resource and project hashes
are retained in the [input manifest](observed/profile-busy/input-manifest.json).
The completed answer was not linked from the procedure until after the trial.

The agent selected the existing Vue button, extended its contract with an optional
default-false busy prop, and changed the profile caller. It preserved the preview
caller, authority, candidate inventory, provider source, CSS and visible label.
No external component or dependency was imported. The coordinator compared every
input hash and confirmed that only the two authorized project source files changed.

Retained evidence includes the [exact prompt](observed/profile-busy/prompt.txt),
[original report](observed/profile-busy/report.md), [button](observed/profile-busy/components/Button.vue),
[form](observed/profile-busy/ProfileForm.vue), and [assessment](observed/profile-busy/assessment.json).
The report records actual handler checks and their limitations; it is not an
authenticated exhaustive action trace. The session used the parent default model
configuration; an exact backend model ID and comparable usage were not exposed.

The coordinator then ran:

```sh
node --test component-resolution/tests/test_busy_trial.cjs
```

All **five tests passed** with Node v24.22.3. The known fixture's actual script body
was evaluated with a simple ref stub and controlled promises. The baseline makes
two overlapping requests. The candidate suppresses the duplicate, permits another
submission after success, permits retry after rejection, and clears busy after a
synchronous callback error. Removing its guard causes the relevant assertion to
fail. That negative variant remained in memory, separate from the retained source.

This establishes a source-level transfer outcome and bounded JavaScript behavior.
It does not establish Vue compilation/reactivity, DOM event behavior, browser layout,
keyboard operation, assistive behavior, automatic skill loading, or a general model
success rate. The synthetic extraction is not a general Vue parser or code sandbox.
