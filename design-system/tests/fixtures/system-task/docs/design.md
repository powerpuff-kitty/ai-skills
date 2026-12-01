# Accepted design contract

The interface has navigation links and informational warning notices. Keep these
semantics, public selectors, original units, padding, and geometry. Both surfaces
use the same background in the light theme, but the dark theme has intentionally
different values. A future navigation color update must not change warnings.
The unselected and selected navigation states, keyboard focus, both themes, and
warning content must remain represented. Native links remain links.

The supplied light and dark colors are accepted identity. Use a project text
contrast target of 4.5:1 for the shown pairs; a numerical result alone does not
verify focus visibility, browser layout or assistive behavior. The project does
not use Harness files or an external token schema. Source is a project-owned,
synthetic fixture under this skill's license.
