# Worked system: profile actions

## Accepted brief and source mapping

This is a synthetic, project-owned example. The accepted brief is to consolidate
profile-save and draft-delete controls without changing the product's identity.
The current light screen uses `#174ea6` for both primary-action backgrounds and
informational text. Its dark screen uses different colors for those roles. The
system must preserve that distinction, even where current values coincide.

| Source evidence | Primitive | Semantic role | Consumer |
| --- | --- | --- | --- |
| Light primary action `#174ea6` | `--palette-blue-700` | `--action-primary-bg` | Save action |
| Light info text `#174ea6` | Same primitive | `--status-info-text` | Status/help paragraph |
| Dark primary action `#a8c7fa` | `--palette-blue-200` | `--action-primary-bg` | Save action |
| Dark info text `#d3e3fd` | `--palette-blue-100` | `--status-info-text` | Status/help paragraph |
| Repeated control padding `0.75rem 1rem` | `--space-3`, `--space-4` | Component padding contract | All actions |

The [tokens](../assets/action-example/tokens.css) keep theme overrides and original
units. They are ordinary CSS custom properties, not a claim of conformance to a
token interchange schema. The [component stylesheet](../assets/action-example/components.css)
consumes semantic color roles. The [HTML specimens](../assets/action-example/index.html)
show two themes, primary/danger actions, disabled and busy states.

## Component contract

Use a native button for an action and a link for navigation. This example's public
contract is a visible label, primary/danger variant, explicit button type,
disabled flag and busy state. A destructive action is a distinct semantic variant;
red styling alone does not supply confirmation behavior.

| State | Required behavior | Evidence needed |
| --- | --- | --- |
| Default | Visible, meaningful label; one activation invokes the caller's action | Caller test and rendered control |
| Hover/focus | Preserve meaning; keyboard focus is visible | Rendered pointer and keyboard observations |
| Disabled | Native `disabled`; no activation | Actual interaction test |
| Busy | Prevent duplicate submission, retain label, expose busy state and nearby status | Async caller test plus assistive review |
| Completion/error | Caller reports the result; restores a usable action/focus state | Success/failure sequence, including retry |

The HTML is a state specimen, not an asynchronous application. Its disabled busy
buttons demonstrate the markup contract; no save operation is implemented or
claimed. Native disabled controls leave the tab order. An application must decide
how to retain useful focus/context through its actual submit lifecycle and verify
that choice, rather than assuming these specimens prove it.

## Adoption and propagation

1. Inventory callers, including form submission, destructive actions and controls
   that are actually navigation. Record the current identity and known failures.
2. Map each old value to its role. Replace profile-save styling with `.action` and
   semantic tokens. Preserve `type="submit"` where the caller submits a form;
   specimens deliberately use `type="button"` to avoid accidental submission.
3. Keep status text on `--status-info-text`. Do not alias that role to
   `--action-primary-bg` merely because the light values match.
4. If a deprecated `--brand-action` token has consumers, keep a temporary alias to
   `--action-primary-bg`, list those consumers and remove the alias only after
   migration and verification. Do not retain aliases with unknown ownership forever.
5. Change `--action-primary-bg` in a candidate and inspect both intended action
   consumers and unrelated info text. A state or caller regression rejects the
   candidate; restore only the scoped change and retain unrelated owner edits.

The fixture checks use calculated text contrast with a project-selected minimum
of 4.5:1 for the included text pairs. They also reject undefined/cyclic aliases and
an accidental merge of status and action roles. Run:

```sh
python3 -m unittest discover -s design-system/tests -p 'test_*.py' -v
```

These are source and numerical checks. The stylesheet's focus rules, wrapping and
native states still require browser inspection; assistive operation, zoom, touch,
forced colors, errors and asynchronous recovery are not certified by these tests.
