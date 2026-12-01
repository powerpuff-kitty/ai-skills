# Reusing packaged and generated UI resources

When a candidate includes generated dictionaries, styles, icons, renderer bundles
or native assets, inspect the authored source and the generation contract together.
Resolve the exact provider revision, generator/configuration, dependency lock,
license notices, required assets and target runtime. Generated files alone do not
establish a maintainable adoption path.

Prefer the project's existing package or registry boundary when it fits. Check
exports and packed files from a consumer context; development aliases may expose
files that a real package omits. Keep web/native runtime and framework differences
explicit. Do not present a browser bundle as a native control or a screenshot as
component source.

## Worked choices

- A native aircraft app embeds a web renderer and shares translations. Retain the
  producer revision and generated-bundle identity, regenerate through the approved
  pipeline and verify the consumer's packaging. Check bridge messages, cancellation,
  resource disposal and locale loading through the actual shell when available.
- A Vue form needs a busy button already available in its design system. Extend the
  existing component and its caller contract; importing a second renderer or shared
  resource pipeline adds no value to that bounded need.

For adopted copies, record who owns future edits. On refresh compare the old source,
local copy and new source; preserve local customizations and report real conflicts.
Do not update recorded hashes to conceal differences. Distinguish generated-byte
checks, framework compilation, browser/native behavior and assistive testing.

Pattern: [Aircraft native app](https://github.com/powerpuff-kitty/closest-aircraft-app-ios/blob/c73b7db237e5894cda970932f6ad1d8794532a3f/README.md).
