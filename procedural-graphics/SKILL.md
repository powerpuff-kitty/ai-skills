---
name: procedural-graphics
description: "Build, change or review reproducible graphics generated from code: recipes, seeds, renderer identity, color/alpha, preview and full-resolution export, tiling and runtime ownership. Use for procedural raster/vector rendering and native/Wasm/browser parity. Do not use for quantitative chart selection, AI image generation, ordinary UI styling or PDF layout alone."
---
# Procedural Graphics

## Objective and inputs

Deliver the accepted composition and export behavior with reproducible inputs and
evidence from the actual renderer. Establish the project, recipe/schema, seed,
renderer/build, supported backends, output dimensions and color interpretation,
physical size when relevant, resource budgets and authorized changes.

## Context

Read the project's chosen rendering contract, existing recipes, fixtures, host code
and export path. A Harness layout, particular renderer or sibling skill is not
required. Load [rendering and export](references/rendering-and-export.md) for pixel,
color and physical-size decisions; [host lifecycle](references/host-lifecycle.md)
for asynchronous/browser/Wasm work; and [worked cases](references/worked-cases.md)
for the two synthetic transfer examples and their source provenance.

## Procedure

1. **Bind the baseline.** Record source revision, recipe bytes/hash, schema, RNG,
   renderer/build identity and environment. Preserve existing local edits. Distinguish
   deterministic replay requirements from intentionally stochastic variation. Carry
   forward the user's existing authorization; resolve only consequential ambiguity.
2. **Specify observable output.** Define coordinate sampling, composition bounds,
   color space, transfer function, alpha representation, bit depth, dimensions and
   fitting policy. Separate physical print size/PPI from printer DPI. Declare supported
   profiles and approximations; metadata alone does not establish color fidelity.
3. **Choose the smallest compatible change.** Reuse the accepted renderer and recipe
   semantics. Version changes that alter replay; do not silently rebind historical
   recipes. Keep host protocol, recipe schema and renderer identity distinct.
4. **Implement preview and final output deliberately.** Render exports at the required
   pixel dimensions. Document when preview sampling differs. Use global coordinates
   and sufficient neighbor context for tiles; preserve alpha and boundary behavior.
   Reject unsupported sizes explicitly instead of silently resizing or changing density.
5. **Bound work and ownership.** Account for pixels, layers, iteration count, decoded
   buffers, copies, encoder memory and retained instances. Define backpressure and
   admission separately from measured peak memory. Ensure every asynchronous request
   settles; ignore stale results and release task-owned workers, buffers and object URLs.
6. **Verify meaningful failure modes.** Compare actual decoded output with an independent
   reference or accepted baseline; inspect the rendered image at intended size. Check
   tile seams, edges, alpha, color interpretation, extreme ratios and native/backend
   parity within declared tolerances. Exercise cancellation, replacement and recovery
   in the actual host. The optional [RGBA checker](scripts/check_rgba_tiles.py) verifies
   bounded recorded byte parity and identity only; it does not render or prove visual,
   colorimetric, throughput or browser behavior.
7. **Deliver and qualify.** Supply editable recipe/source, final artifacts and the
   [render record](assets/render-record.md), proportional to the task. Reconcile exported
   pixels/dimensions with the request. Record commands, environment and unavailable
   checks. Distinguish synthetic fixtures, actual renderer runs, visual inspection,
   runtime interaction and physical print qualification.

## Output and completion

Deliver the requested implementation or evidence-linked review with replay identities,
export semantics, artifacts, measured checks and remaining gaps. A hash, schema pass,
PNG header or successful preview cannot close full-resolution or runtime requirements.
Use the [acceptance cases](tests/cases.json) as specifications; unexecuted agent cases
remain unobserved, and resource metadata is not a measured memory guarantee.
