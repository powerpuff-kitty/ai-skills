# Worked 3D asset cases

These examples generalize source patterns using synthetic assets. They are task
specifications, not completed product trials.

## Case A: city context and a proposed building

A context mesh has photographed materials and contains many mesh pieces, but no
reliable building segmentation. A proposal uses a separate local metre frame. Record
both origins and vertical conventions; transform the proposal using verified control
points rather than a visually guessed offset. Keep source/context versus proposal
identity and appearance separate. A site cut can remove ground triangles as well as
walls; record that edit in the resulting scene and credits.

Require explicit geometry-export scope independently of screenshot scope. A visible
layer with unknown geometry rights blocks a geometry export until resolved, while
other authorized preparation work can continue. Observe the actual target renderer,
partial streams and cancellation. The inspection-record helper can expose a changed
frame or lost semantic ID; it cannot establish survey alignment or legal permission.

## Case B: a reusable product configurator asset

A product model moves between an authoring tool and a web viewer. Preserve selected
UV sets, transparent materials, object IDs used by the configurator, and a known one-metre
control length. Record extensions the viewer actually supports. If a texture is
compressed, inspect decoded dimensions/mips and its color meaning; small transfer size
is not a GPU-memory measurement. Unloading one variant must not destroy a material
shared by another. Test a round trip and changing variants while the old load is pending.

The synthetic triangle records in `tests/fixtures` model the preservation checks: an
axis/scale error, lost semantic ID, changed material digest, reused inspection for new
bytes or image-only permission must not pass a geometry-preservation gate. Browser
loading and visual fidelity still require the real viewer.

## Source provenance

[Urbelga's source/registration/material/export contract](https://github.com/powerpuff-kitty/urbelga/blob/34134c175795a637f2db05850e515f1e9fe86d62/docs/REALITY_CONTEXT.md)
provides the pattern: separate coordinate meaning, source appearance, semantic objects,
decoded resources, source status and distinct image/geometry permissions. Its supported
formats and prototype budgets are project choices, not defaults imposed by this skill.

The product-configurator case is an independent synthetic transfer of that method;
no private customer assets or provider data are included.
