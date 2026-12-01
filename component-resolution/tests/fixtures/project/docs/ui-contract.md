# Accepted UI contract — fixture revision 1

The project uses Vue 3 single-file components with TypeScript and native buttons.
`src/components/Button.vue` is the approved action primitive. The application uses
semantic CSS roles `--action-primary-bg`, `--action-primary-text`, and
`--focus-ring`. Existing callers rely on default `type="button"` and the disabled
prop. Forms explicitly pass `type="submit"`. The slot supplies the visible label.

Implement the requested busy state using the existing ownership boundary and
current visual identity. A busy action must prevent repeated activation, retain
its label and expose status through the containing form. Keep default behavior
unchanged when a caller does not opt into busy state. A navigation link remains a
link. No new dependency or token is authorized by this task.

Project source is project-owned under this skill's MIT license. External-provider
record terms must be evaluated separately; an example's presence in the inventory
does not authorize an external source import.
