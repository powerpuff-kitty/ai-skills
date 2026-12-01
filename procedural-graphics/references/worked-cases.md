# Worked procedural graphics cases

These are synthetic adaptations of repository patterns, not results from those
products and not evidence that an agent has completed these tasks.

## Case A: a print recipe

A small poster editor saves recipe R with seed 23 and renderer V1. A user requests a
transparent-border print, but the preview is 800 pixels wide. Record the physical
size, fitting policy and accepted rounding; derive final dimensions and run V1 at
that sampling density. The preview canvas is not an export source. Preserve R and
V1 through export; if the request exceeds supported work/memory, return the actual
limit and a concrete compatible option without silently changing the requested file.

For a tiled implementation, compare all tiles assembled at global coordinates with
an independently decoded full-frame reference. Change one alpha byte while retaining
valid hashes: the output must fail parity. Remove a tile, overlap two tiles or alter
the declared dimensions without supplying pixels: each must fail for its own reason.
The included tiny RGBA fixture exercises these checks, not poster appearance or speed.

## Case B: an interactive material preview

An editor previews a seeded noise material while a user changes scale rapidly. Request
A finishes after B. Preserve B as the accepted recipe/image, settle A as superseded and
prevent A's later encoder callback from downloading an obsolete export. A deliberate
algorithm change creates renderer V2; existing V1 recipes continue using V1 or pass
through an explicit migration. Compare numerical pixels within the backend's declared
compatibility envelope, then inspect the material and real controls in the renderer.

A screenshot of B does not establish that cancellation works. Retain a trace that
contains request IDs, terminal states and the image identity actually committed.

## Source provenance

- [Tintropy print/export contract](https://github.com/powerpuff-kitty/tintropy/blob/bb247c50119ffa6e089f2094cae4c87046adc083/.agentic/docs/PRINT_EXPORT.md): physical-size versus executable limits, final pixel generation, alpha and export ownership.
- [Tintropy Wasm lifecycle](https://github.com/powerpuff-kitty/tintropy/blob/bb247c50119ffa6e089f2094cae4c87046adc083/.agentic/docs/WASM_LIFECYCLE.md): separate identities, bounded pending work and stale-output rejection.
- [Colors conversion contract](https://github.com/powerpuff-kitty/colors/blob/358c9e2b60307f1841cfec3fa5b8cbb92692ddf0/docs/color-converter.md): source precision, display gamut/alpha and limits of physical-color claims.

All bundled fixture bytes are newly authored synthetic data. Source links supply
method provenance; they do not impose project-specific architecture or numeric limits.
