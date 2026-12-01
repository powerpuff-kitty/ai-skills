# Design-system fixture checks — 2026-12-01

## Scope

Executed the source/numerical checks for the synthetic action example using
Python 3.12.14. These observations concern the fixture and its regression checks,
not an agent benchmark, host-loading test or accessibility certification.

Command from the collection root:

```sh
python3 -m unittest discover -s design-system/tests -p 'test_*.py' -v
```

Observed result: **7 tests passed**. The checks cover the project's text-contrast
minimum in two themes, a focus/canvas contrast constraint, defined aliases,
semantic token use, and independent action/status roles. Intentional candidates
with low contrast, a merged semantic role, an undefined alias and cyclic aliases
were rejected. Known black/white and equal-color ratios check numerical endpoints.

The seven checks also passed after copying the complete skill folder into an
isolated temporary directory. Every copied file matched its source bytes. Skill
frontmatter/naming validation and local Markdown resource-link checks passed.

## Source identities

The change was tested on a worktree based on collection revision
`804330f03ef9bc09c5e0908b53d91e467df10c03`, with these new/modified inputs:

| File | SHA-256 |
| --- | --- |
| `SKILL.md` | `44577a908e80c3276eb303fec1f84f512054f6c9870a0cd026fbdb7461ec83b4` |
| `tests/test_action_example.py` | `b4dfe5c67bb8274ae1286f006c933ce36d8749b6c85779c91b08704ae0936fb9` |
| `assets/action-example/tokens.css` | `ab81022aff8e589d7758d8ae8ea92b7ac329b81a7fee2f300973d6f0ada1594d` |
| `assets/action-example/components.css` | `eac94de91b3691a1dd7363fd1ba01bf75ee9515540aa1ac99e738a4141d25c4c` |
| `assets/action-example/index.html` | `8bada13d2fa9e68c1677249aa898f058dd68792fca37423808f20d9a355b763e` |

## Limits

The small parser handles only the simple declarations and opaque colors in this
fixture; it is not a CSS cascade, browser layout or general contrast analyzer.
No browser, keyboard, touch, assistive technology or real asynchronous form
interaction was exercised. The HTML presents static states and contains no save
implementation. Agent acceptance cases remain `not_run` until separately executed.
