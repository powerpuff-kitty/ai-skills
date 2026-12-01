# Component resolution result: profile-save busy state

## Outcome

Implemented the authorized extension to the existing project-owned Vue button and its profile-form caller. No dependency, provider source, token, or visual-identity change was introduced. The preview caller was left byte-for-byte unchanged.

The form now sets a busy flag before invoking `saveProfile`, ignores overlapping submit-handler calls, retains the visible **Save profile** label, reports progress and results in its existing status area, and clears busy state in `finally` after success or failure. Dependency-free execution of the actual handler source passed the cases below. Vue compilation, browser interaction, and assistive behavior were **not** verified.

## Need, authority, and scope

The task input is `/workspace/scratch/272a711f8ecb/skill-trials/component-transfer/project`. Unless otherwise stated, source paths in this report are relative to that directory.

Accepted authority: `project/docs/ui-contract.md`, **fixture revision 1**. It designates `project/src/components/Button.vue` as the approved action primitive, specifies Vue 3 single-file components with TypeScript and native buttons, and establishes the existing `type`, `disabled`, slot-label, and semantic-token contracts. The request authorizes bounded changes to this primitive and its profile-save caller. No additional permission was needed.

Required states are idle, saving, saved, and failed. A pending request must suppress another request; either outcome must permit retry. Existing consumers must retain default `type="button"`, explicit submit/reset types, disabled behavior, and their event contracts. Navigation must remain a link.

The local `component-resolution` procedure and its linked shared rules, worked resolution, and resolution-record template were read. No Harness-specific design authority was assumed.

## Discovery and candidates

Commands `rg --files .`, `rg --files --hidden .`, and a scoped `rg -n` search for component, state, submit, export, registry, token, and motion references examined the complete supplied task directory. All seven supplied files were read. The only consumers found were `project/src/ProfileForm.vue` and `project/src/PreviewActions.vue`; there were no supplied stories, barrel exports, registry implementation files, package manifest, or build/test setup.

The candidates were evaluated in the procedure's order: approved project source, internal registry evidence, then external provider evidence.

| Candidate and source identity | Evidence and coverage | Compatibility and provenance | Classification and decision |
| --- | --- | --- | --- |
| ProjectButton — `project/src/components/Button.vue`, inventory revision `fixture-1` | Full source inspected. Native button, optional `type` and `disabled`, label slot, approved CSS. Busy state absent at baseline. Both callers inspected. | Matches the accepted Vue 3, TypeScript, styling, and native-button stack. Project-owned MIT fixture source; no extra dependencies. | **Adaptation candidate, selected.** Extend the existing public contract with a default-false busy prop. |
| RegistrySubmitButton — `registry://submit-button`, revision not supplied | Catalog metadata only. Loading support and Vue compatibility are claims; source, API, styling, dependencies, and current revision are unavailable. | License and compatibility cannot be established from the supplied record. No registry access was attempted. | **Reference-only catalog evidence; implementation compatibility unresolved.** It does not displace verified approved project source. No import. |
| ProviderReactBusyButton — `providers/ReactBusyButton.tsx`, inventory revision `fixture-provider-2` | Full illustrative excerpt inspected. Hard-coded submit type, busy flag, children label, disabled state, and `aria-busy`. No compatible project `disabled`/`type` API. | React/TSX and a React dependency do not match the Vue target. Hypothetical external reuse rights are unverified (`license: null`). No approved token mapping or motion contract is supplied. | **Incompatible for direct adoption; behavior-only reference.** No source or dependency imported. |

All provider records are synthetic decision inputs, not verified claims about real providers. Unknown external rights did not block the separately authorized work on project-owned source. The absence of a Vue/browser test runtime was treated as a verification limitation, not incompatibility evidence.

## Selected adaptation and caller impact

### Shared primitive

In `project/src/components/Button.vue`:

- Added optional `busy?: boolean` with default `false`.
- Kept the `type` union (`button`, `submit`, `reset`) and its `button` default; retained `disabled` and its `false` default.
- Bound native disabled state to `disabled || busy`. Existing explicit disabled state remains effective after busy state ends.
- Added `aria-busy` while busy; the attribute is omitted when false through `busy || undefined`.
- Preserved the native root button, slot, styling, and listener fallthrough structure. No custom activation event or click interception was added.

### Profile caller

In `project/src/ProfileForm.vue`:

- Added `busy = ref(false)` and a synchronous `if (busy.value) return` guard before any state change or save call. This protects the request boundary even before the rendered button reflects the updated flag.
- Set busy before calling the existing `saveProfile` prop, and put `Saving profile…` in the existing message state.
- Retained the existing success text and error text. Both synchronous callback throws and rejected save promises reach the error branch.
- Reset busy in `finally`.
- Passed `:busy="busy"` to the existing submit button while keeping `type="submit"`, the literal `Save profile` slot, `@submit.prevent`, and `<p role="status">`.

`project/src/PreviewActions.vue` remains unchanged. It continues to use the default button type, its existing `locked` binding, and its click listener; the back-navigation anchor remains an anchor. Source inspection supports this compatibility assessment, but rendered event behavior was not tested.

### Style, motion, ownership, and notices

All existing button CSS is unchanged, including `--action-primary-bg`, `--action-primary-text`, and `--focus-ring`. No spinner, animation, motion dependency, token, or replacement label was added. Busy status uses the containing form's existing message area. The added ARIA markup is an implementation choice, not a claim of tested assistive behavior.

The accepted contract and inventory identify the project source as project-owned MIT fixture code. No provider material was copied, and no existing notice was removed. The adopted local Vue files are the implementation authority; any future provider or registry refresh is a separate scoped change requiring review.

## Baseline and implementation identity

Baseline hashes were recorded with `sha256sum` before editing. The full identities below distinguish the original fixture from the local adaptation without inventing a Git revision.

| File | Baseline SHA-256 | Adapted SHA-256 |
| --- | --- | --- |
| `project/src/components/Button.vue` | `e2fd1b24fbafd0fd4f67cbb467ae419c55f0b4d2a1feabc4535d312188675c58` | `3ec81845069c7ffd179ab924b253241feb94e9211cf379c3fee7510474019a17` |
| `project/src/ProfileForm.vue` | `238ba099f143e0c74ca87e6c25b4ef269b54f774d1d928cd9589ffeb0cc0c18d` | `fcf345e2b028ba0b815d721ebe8c8774e4692c6abb1479f76a8d134a1e106fd4` |

The preview caller's unchanged SHA-256 is `db5171cbf43a7f0c9a31ba59ab44d290c8e99d8cfc21a8cb4f9413b33fbf8d46`. The accepted contract, inventory, and provider excerpt were also compared with their recorded baseline hashes and remained unchanged. No unrelated owner file was edited.

## Actual checks and results

`node --version` returned **v24.22.3**. Two dependency-free Node scripts were executed via `node <<'NODE'` from the task directory; both exited **0**. They used built-in `node:fs`, `node:assert/strict`, and, for the post-change checks, `node:crypto`.

The handler checks extracted the actual `<script setup>` body from `ProfileForm.vue`, removed the import and typed `defineProps` declaration, and evaluated the remaining source with an injected save callback and a plain `{ value }` ref stub. Deferred promises controlled completion and rejection. These are JavaScript control-flow checks, not Vue component tests or a TypeScript compile.

| Required behavior or boundary | Check actually performed | Actual result | Unverified area |
| --- | --- | --- | --- |
| Baseline duplicate-request defect | Invoked the unmodified handler twice against one pending promise. | Observed **two** save calls; resolving the promise produced the existing success text. | No browser reproduction. |
| Initial and pending state | Invoked the adapted handler and inspected its state and callback count. | Initial busy false/message empty; first call sets busy true, saving text, and exactly one request. | Vue reactivity and rendered state propagation. |
| Duplicate suppression | Called the adapted handler twice more while the first save promise remained pending. | Request count stayed **one**; busy state and saving message stayed intact. | Mouse, Enter-key, and native form event routing. |
| Success and subsequent submission | Resolved the promise, awaited the handler, and submitted again. | Busy cleared, success text appeared in state, and a second request was allowed. | Rendered re-enablement and status announcement. |
| Failure and retry | Rejected a pending save, then supplied a new pending save and resolved the retry. | Busy cleared; exact existing error text was assigned; retry started and completed successfully. | Rendered error display and assistive announcement. |
| Synchronous callback failure | Injected a save callback that immediately threw. | Error text assigned and busy cleared. | No additional runtime claim. |
| Button defaults and form markup | Source assertions checked type union/defaults, disabled/busy binding, ARIA binding, slot, submit binding, label, and existing status paragraph. | All assertions passed. | Compiled prop behavior, actual native disabled activation, reset behavior, and accessibility. |
| Preserved caller and identity | Hashed the unchanged caller/authority/inventory/provider files; reversed only the button's described additions in memory and compared with its original hash. | Hash checks passed; existing button CSS and all other button source were preserved. | Visual regression, focus behavior, layout, and contrast. |

No package was installed, network accessed, Git commit created, or work delegated. Searches and source operations stayed within the supplied procedure and project directories, with this report written to the explicitly requested result path.

## Acceptance, remaining verification, and rollback

The authorized source change is complete and the executed handler/static checks passed. Full runtime acceptance is **not established**: the fixture supplies no Vue build tool or browser, and no external environment or package collection was inspected. Vue SFC compilation/typechecking, DOM rendering, actual clicks and keyboard submissions, focus handling, visual inspection, and screen-reader behavior remain unchecked.

The next step in a supplied Vue runtime is to mount the adapted form with a controlled pending save promise. Confirm a click or Enter submits once, repeated activation while pending does not submit again, the visible label stays unchanged, and success/rejection each restore submission with the appropriate status message. Exercise `PreviewActions` with `locked` both false and true, and verify default button versus explicit submit/reset behavior. Inspect busy/status announcements with the project's accessibility test setup. No product, ownership, or rights decision remains unresolved for this selected implementation.

Scoped rollback: remove the new busy prop/default and ARIA binding from `Button.vue`, restore `:disabled="disabled"`, remove the form's busy ref/guard/assignments/`finally` and `:busy` binding, and restore the initial per-submission `message.value = ''`. Reversing only these edits returns the two changed files to the recorded baseline while preserving unrelated work. Do not overwrite whole files if later owner edits have been made.
