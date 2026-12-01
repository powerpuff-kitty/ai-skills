# Interactive chart runtime checks

Use the [portable example](../assets/interactive-example/index.html) and the
[browser runner](../tests/test_interactive_example_browser.py) as a concrete small
pattern. Reuse an adequate project component rather than importing a second chart
framework. The fixture has six monthly observations; February is missing, June is
observed zero, April is negative. Its initial known subtotal is 400 EUR and complete
total is unknown. Q2 is 190 EUR. Those meanings must survive every interaction.

| Journey | Observable result | Boundary to preserve |
| --- | --- | --- |
| Focus January, hover May, resize | January keeps focus and detail | Pointer preview cannot silently replace active keyboard inspection |
| Arrow to February, End to June, Tab out | Missing, then observed zero; keyboard exits | Missing never becomes zero; no focus trap |
| Select Q2, inspect May, enable losses | April alone in mark/table/detail/CSV; -10 EUR summary | Selection removal reconciles every view |
| Select Q3 | Explicit empty view, no stale marks/details | Empty scope does not become an observed zero total |
| Reset | All six rows, default controls, coherent selection | Reset changes data state as well as button appearance |
| Resize with May active | Same selected value and focus; no page overflow | Responsive redraw cannot discard state |
| Tap on phone-sized context | Persistent missing-value detail, usable filter/reset | Hover is not the only inspection path |

From the complete installed folder:

```bash
node --test tests/test_interactive_example.cjs
python3 tests/test_interactive_example_browser.py --artifacts /absolute/review/charts
```

The first checks state/CSV logic. The second requires Python Playwright and a
working Chromium runtime, or `--browser-executable /absolute/compatible/chromium`.
It launches an isolated context and never uses an existing signed-in profile. It
exits 0 for its assertions passing, 1 for a test failure and 2 for unavailable
tooling. Do not mask exit 2 with a success fallback or translate it into a pass.

The [observations](../tests/observations-interactivity-2026-12-01.md) retain the
original unavailable-browser result. On the expanded-skills pass of 2026-12-01,
another standard installation attempt returned HTTP 403, and a cloud browser
could not access the local fixture. No rendered interaction, emulated-touch or
resize assertion is therefore marked passed. A usable executable example plus
honest pending checks is preferable to a fabricated runtime claim.

For real dashboards add the product's actual data-loading, permissions, streaming,
locale and recovery boundaries. Record browser/version, viewport, input method,
data revision and selected state. Screenshot review, automation, screen-reader use
and physical touch are distinct evidence; one does not certify the others.
