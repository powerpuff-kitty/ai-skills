# Browser state example — 2026-12-01

The fixture and runner are authored executable source. Their browser assertions
have **not run** in this environment. Python/JavaScript syntax and local resource
checks do not establish rendered behavior.

`python3 tests/test_browser_state.py` returned exit 2 / `unavailable`: Python
Playwright is installed but its Chromium binary is missing. `/usr/bin/chromium`
is a launcher whose expected `/usr/lib/chromium/chromium` does not exist. A bounded
standard Playwright install failed with HTTP 403 while downloading its browser.
A separate cloud browser could not connect to the loopback fixture; its policy
then refused page observation. No browser workaround or production request was used.

Pending actual assertions: late restore preserves new input; latest locale wins
when responses arrive out of order; stale dictionaries and a failed request leave
the committed UI usable; retry recovers; keyboard save survives reload; narrow
layout stays usable. These are specifications, not observed passes.

No framework SSR, physical-device, actual screen-reader, server durability or
linguistic-quality result is claimed. Run the included test on a machine with a
working approved browser runtime and retain the actual version, report and images.
