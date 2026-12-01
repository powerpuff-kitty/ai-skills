# Navigation and warning system consolidation

## Outcome and authority

Implemented the authorized stylesheet consolidation in [styles.css](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/design-transfer/project/styles.css). The existing HTML, design authority, and request are unchanged. The candidate preserves all nine original selectors in their original order, and all twenty original non-token declarations resolve to the original values in their applicable theme.

The task uses **reproduce mode**: make the existing system reusable while preserving its accepted appearance and behavior. [docs/design.md](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/design-transfer/project/docs/design.md) is the accepted authority, as expressly selected by [request.md](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/design-transfer/project/request.md). The design-system procedure, its shared rules, worked example, and linked example assets informed the method. The example's action buttons, colors, and interaction states were not imported.

The accepted document requires native navigation links, informational warnings, unchanged public selectors, units, padding, geometry, two themes, selected and unselected navigation, keyboard focus, and a 4.5:1 text contrast target. There are no conflicting accepted sources or unresolved consequential decisions. This project expressly does not use Harness files or an external token schema. No Design Genome or identity changes are proposed.

**Decision:** retain the source refactor. Its source equivalence, token isolation, and numerical contrast checks pass. Rendered appearance and operation remain unverified because the installed Chromium launcher cannot start its missing browser binary.

## Baseline and candidate identity

SHA-256 was captured before editing and recalculated after implementation:

| File | Baseline SHA-256 | Candidate status |
| --- | --- | --- |
| `styles.css` | `d625f7cc2a4c4a76008f7d5332dd47f2e964404d1b0b36d339ff58b90fda3428` | Changed; candidate `08ea871ae5cd3496eac10d1711de8ecb5f760caf01dc3c3d030b93d2df3ddc90` |
| `index.html` | `b0047eb34407d40840a32f768033bb6f87a2183337b05c9f2d37b9c43ac1f8d2` | Byte-for-byte unchanged |
| `docs/design.md` | `765ec0e9ec0b06cb1cdd3fbb30007eb693129d51d0c4516d7b7f4922bd4b4518` | Byte-for-byte unchanged |
| `request.md` | `bab07d0241889ef11f8bbcba054ddc3a61aca97971fac1d8f96996bf82e3be68` | Byte-for-byte unchanged |

Baseline inventory: four native anchors across two navigation groups, two selected links with `aria-current="page"`, two unselected links, and two informational warning paragraphs. Each theme contains both navigation states and the warning content. Existing links point to the existing `#profile` and `#notifications` headings.

The production implementation changes only `project/styles.css`. This report is the accompanying system and adoption record. No dependencies, packages, framework, provider, HTML, external assets, or application behavior were added. No network request, package installation, Git commit, or delegation was used.

## Token inventory and mapping

The stylesheet now defines nineteen root tokens: six color primitives, two spacing primitives, two geometry tokens, one typography token, two focus tokens, and six semantic color roles. The dark context overrides all six semantic color roles.

### Color primitives and semantic consumers

| Primitive | Preserved value | Light consumers | Dark consumers |
| --- | --- | --- | --- |
| `--palette-ink` | `#202124` | Surface text, navigation text, warning text | — |
| `--palette-white` | `#ffffff` | Surface background | Surface text, navigation text, warning text |
| `--palette-yellow-light` | `#fff3cd` | Selected navigation background, warning background | — |
| `--palette-gray-dark` | `#161616` | — | Surface background |
| `--palette-blue-dark` | `#164d7a` | — | Selected navigation background |
| `--palette-amber-dark` | `#4d2e00` | — | Warning background |

| Semantic role | Light value | Dark value | Consumers |
| --- | --- | --- | --- |
| `--surface-text` | `#202124` | `#ffffff` | Root surface and dark theme container |
| `--surface-bg` | `#ffffff` | `#161616` | Root surface and dark theme container |
| `--nav-text` | `#202124` | `#ffffff` | All navigation links; their focus outline follows `currentColor` |
| `--nav-selected-bg` | `#fff3cd` | `#164d7a` | Links with `aria-current="page"` |
| `--warning-text` | `#202124` | `#ffffff` | Warning paragraphs |
| `--warning-bg` | `#fff3cd` | `#4d2e00` | Warning paragraphs |

Each semantic color role refers directly to a palette primitive. Warning roles never reference navigation roles. The equal light backgrounds therefore share an accepted primitive without collapsing their separate meanings. Text roles also remain separate even where all three currently use the same value.

### Spacing, typography, geometry, and focus

| Token | Original value and unit | Contract |
| --- | --- | --- |
| `--space-2` | `0.5rem` | Navigation block padding |
| `--space-4` | `1rem` | Navigation inline padding and warning padding |
| `--radius-pill` | `999px` | Navigation border radius |
| `--radius-notice` | `0.5rem` | Warning border radius |
| `--font-body` | `system-ui, sans-serif` | Root font family |
| `--focus-outline-width` | `3px` | Solid navigation focus outline |
| `--focus-outline-offset` | `3px` | Navigation focus outline offset |

The equal values for notice radius and small spacing remain distinct because geometry and spacing can evolve independently. Focus width and offset also remain separately addressable. No conversion to pixels or rems occurred. `currentColor` remains the focus color; the refactor introduces no new focus-color assumption.

Elevation, icons, motion, and additional density or theme modes have no authored definitions in this fixture. They remain outside scope. The token names are an implementation contract introduced by this authorized consolidation; they are not a claim that the accepted design document already specified those names.

## Component and state contracts

| Component and public API | State or variant | Preserved behavior and evidence |
| --- | --- | --- |
| `a.nav-item` with an `href` and visible text | Unselected | Native navigation link, inline-block display, `0.5rem 1rem` padding, pill radius, semantic navigation text. No selected background declaration applies. |
| `.nav-item[aria-current="page"]` | Selected destination | Uses the selected-navigation background and preserves the existing current-page attribute. It remains a link. |
| `.nav-item:focus-visible` | Keyboard-focus styling, including a selected link | `3px solid currentColor` with `3px` offset. The rule is preserved and numerically identical after token resolution; actual keyboard visibility is unverified. |
| `p.notice--warning` | Static warning | Preserves the existing warning sentence, warning text/background roles, `1rem` padding, and `0.5rem` radius. It has no action API or added focus behavior. |
| `[data-theme="dark"]` and its existing descendant rules | Dark theme | Overrides the six semantic colors while preserving separate navigation and warning backgrounds. |

The HTML supplies visible link labels, navigation labels, current-page metadata, and the warning content. Those source facts are preserved; their spoken presentation has not been tested with assistive technology.

No custom hover, active, visited, disabled, busy, loading, dismissal, or asynchronous completion behavior was added. The existing native-link behavior and existing cascade remain in place. Action-button state patterns from the procedure's worked example are not appropriate for these warnings or navigation links.

### Layout and composition

The system retains the current inline navigation and ordinary document flow. It introduces no wrapper, page-specific component, grid, breakpoint, width constraint, margin reset, animation, or new responsive rule. Native document wrapping and all unmodified browser defaults remain responsible for layout. Mobile wrapping, zoom, touch targets, and focus clipping require rendered review.

Source ownership stays local:

- `docs/design.md` owns accepted identity and preservation requirements.
- `styles.css` owns palette values, semantic mappings, theme overrides, component styles, and focus geometry.
- `index.html` owns semantic elements, destinations, labels, selected-page state, theme placement, and warning copy.
- This report records the implementation API, evidence, adoption, and remaining coverage.

No individual maintainer or approval owner was named in the supplied project; none was invented.

## Adoption, propagation, and rollback

Existing consumers adopt the tokens immediately through their unchanged selectors. All four links and both warning paragraphs require no markup migration. All existing public selectors remain present, including the dark descendant selectors. There was no prior custom-property API, so no deprecated token aliases or removal schedule are necessary.

Future components should consume semantic color roles. Shared palette primitives should be changed only when a deliberate identity change is intended to affect every mapped role. A future navigation-only update should change `--nav-selected-bg` in the relevant theme, not the shared `--palette-yellow-light` primitive.

For example, changing `:root`'s `--nav-selected-bg` changes the light selected link while leaving the light warning role unchanged. The dark theme has its own explicit `--nav-selected-bg` assignment, so a change intended for both themes must update and verify both assignments. A dark-theme change must leave `--warning-bg` mapped to `--palette-amber-dark`. Unselected navigation does not consume the selected-background token.

The ad hoc source check substituted a candidate navigation background independently into each theme's token map. In both contexts, only `--nav-selected-bg` changed its resolved value; warning, surface, and text roles remained unchanged. This demonstrates source-level propagation isolation. No experimental color was written to the delivered stylesheet.

Changing `--nav-text` would also change that link's focus outline through `currentColor`; that is an existing relationship and should be included in review. Changing `--space-4` intentionally affects both navigation inline padding and warning padding. Role-specific color changes and shared spacing changes therefore have different intended consumer sets.

There are no current exceptions. A later exception or identity revision should explicitly identify affected roles, themes, and consumers, then compare the affected states against the accepted contract. New values should not silently become accepted identity.

Rollback is limited to this stylesheet refactor: restore the captured baseline declarations and remove the newly introduced custom-property definitions and explanatory comments. The baseline stylesheet hash above identifies that version. Leave `index.html`, `docs/design.md`, `request.md`, and unrelated or later owner edits intact. If later changes exist, reverse only the consolidation hunks instead of replacing the entire stylesheet.

## Actual verification

Checks ran locally with Python **3.12.14** using the standard library. The source check was an ad hoc heredoc invocation of `python3`; no test dependency or permanent test suite was added. Its parser deliberately handled this fixture's flat CSS rules and simple `var(--token)` aliases, not arbitrary CSS grammar.

| Evidence class | Actual action | Result | Limit |
| --- | --- | --- | --- |
| File integrity | Capture original text and SHA-256; compare untouched files after editing | HTML, accepted design, and request unchanged byte for byte | Does not establish browser behavior |
| Source structure | Parse original and candidate rules after removing comments | All 9 selectors and their order preserved | Flat stylesheet inspection |
| Source values | Resolve each candidate non-token declaration with the applicable light/dark token map; compare with baseline | All 20 original declarations preserved exactly, including units | Does not substitute for the browser cascade or rendering |
| Alias integrity | Resolve every token in both contexts, rejecting undefined references and cycles | All 19 root tokens and 6 dark overrides resolve | No external consumers or nested-theme scenarios are supplied |
| Semantic independence | Override the navigation selected-background role separately in each token map | Only that role changes; warning roles remain unchanged | Source simulation, not a rendered interaction |
| Numerical contrast | Compute sRGB relative luminance and `(Llighter + 0.05) / (Ldarker + 0.05)` | All six shown theme/component pairs exceed 4.5:1 | Text-pair calculation only |
| Browser capability | Detect `/usr/bin/chromium`, attempt a local debugging-pipe launch, then a direct local-file headless screenshot launch | Pipe closed; direct launch exited 127 because the browser binary was missing | No rendered evidence was produced |

### Calculated text contrast

| Theme and context | Text | Effective background in the supplied fixture | Contrast |
| --- | --- | --- | --- |
| Light surface / unselected navigation | `#202124` | `#ffffff` | **16.10:1** |
| Light selected navigation | `#202124` | `#fff3cd` | **14.53:1** |
| Light warning | `#202124` | `#fff3cd` | **14.53:1** |
| Dark surface / unselected navigation | `#ffffff` | `#161616` | **18.10:1** |
| Dark selected navigation | `#ffffff` | `#164d7a` | **8.84:1** |
| Dark warning | `#ffffff` | `#4d2e00` | **12.31:1** |

The unselected link's background remains transparent; the calculation uses its supplied theme surface. The source values are accepted identity, and every calculated pair passes the project's 4.5:1 target. This does not establish accessibility conformance.

### Browser failure and remaining coverage

The executable lookup found a Chromium launcher, but the direct attempt returned:

```text
exit_code: 127
/usr/bin/chromium: 9: [: 5225701376: unexpected operator
/usr/bin/chromium: 153: exec: /usr/lib/chromium/chromium: not found
screenshot_created: False
```

The attempted page was the local project `index.html`. Browser launches used local temporary profiles, disabled background networking, and blocked remote resolution through a nonresolving host rule and closed local proxy. No web source or external content was requested. No package installation or browser download was attempted. Temporary browser profiles were removed.

The intended browser comparison never reached page execution. **No screenshots, computed browser styles, measured browser geometry, actual keyboard activation, Tab order, rendered focus, or rendered role-mutation checks passed or ran.** Source checks support preservation of the specified styles; rendered appearance remains an explicit verification limit.

Assistive technology, touch, zoom, forced colors, cross-browser behavior, responsive wrapping, and subjective visual review were also not checked. When a working local browser is available, the next bounded review is to open the existing specimen at wide and narrow widths, inspect both themes and selected/unselected links, Tab through all four links, confirm visible focus, activate the fragment links, and confirm the warning remains ordinary informational text. Then temporarily change each theme's navigation role and observe that warnings remain visually unchanged before restoring the candidate values.
