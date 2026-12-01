#!/usr/bin/env python3
"""Exercise the local example in Chromium with optional Playwright tooling.

Run: python3 chart-design/tests/test_interactive_example_browser.py
Optional: --browser-executable /path/to/chromium --artifacts /path/to/previews
Exit 0 = exercised checks passed, 1 = failure, 2 = browser/tooling unavailable.
This never installs a browser, changes host configuration or uses an existing session.
"""

import argparse
import csv
import io
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def run(args):
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        print(json.dumps({"status": "unavailable", "reason": "Python Playwright is not installed"}))
        return 2

    source = Path(__file__).resolve().parents[1] / "assets/interactive-example/index.html"
    checks = []
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(
                headless=True, executable_path=args.browser_executable, timeout=15000
            )
        except Error as error:
            print(json.dumps({"status": "unavailable", "reason": str(error)[:800]}))
            return 2
        try:
            desktop = browser.new_context(viewport={"width": 1100, "height": 850}, accept_downloads=True)
            page = desktop.new_page()
            page.set_default_timeout(5000)
            page.goto(source.as_uri(), wait_until="load")
            require(page.locator("#table-rows tr").count() == 6, "Initial six rows missing")
            require("400" in page.locator("#summary").inner_text(), "Known subtotal mismatch")
            require("unknown" in page.locator("#summary").inner_text(), "Missing total became observed")
            checks.append("initial rows and missing total")

            page.locator(".mark[data-month='2026-01']").focus()
            page.locator(".mark[data-month='2026-05']").hover()
            require("January" in page.locator("#details").inner_text(), "Hover displaced active keyboard selection")
            page.set_viewport_size({"width": 1000, "height": 850})
            page.wait_for_function("Math.abs(document.querySelector('#chart').viewBox.baseVal.width - Math.max(260, Math.round(document.querySelector('#chart-shell').clientWidth))) < 2")
            require(page.evaluate("document.activeElement?.dataset.month") == "2026-01", "Mixed-input resize lost focus")
            require("January" in page.locator("#details").inner_text(), "Mixed-input resize changed selection")
            checks.append("keyboard focus, pointer hover and resize consistency")
            page.keyboard.press("ArrowRight")
            require("February" in page.locator("#details").inner_text(), "Keyboard details not updated")
            require("Missing" in page.locator("#details").inner_text(), "Missing value lost")
            page.keyboard.press("End")
            require("observed zero" in page.locator("#details").inner_text(), "Observed zero lost")
            page.keyboard.press("Tab")
            require(not page.evaluate("document.activeElement?.classList.contains('mark')"), "Chart trapped keyboard focus")
            checks.append("keyboard value inspection and exit")

            page.locator("#period").focus()
            page.locator(".mark[data-month='2026-05']").hover()
            require("May" in page.locator("#details").inner_text(), "Pointer inspection outside chart keyboard focus failed")
            checks.append("pointer value inspection")

            page.locator("#period").select_option("q2")
            require(page.locator("#table-rows tr").count() == 3, "Q2 table mismatch")
            require("190" in page.locator("#summary").inner_text(), "Q2 total mismatch")
            page.locator(".mark[data-month='2026-05']").click()
            page.locator("#losses").check()
            require(page.locator(".mark").count() == 1, "Filtered chart mismatch")
            require(page.locator("#table-rows tr").count() == 1, "Filtered table mismatch")
            require("-10" in page.locator("#summary").inner_text(), "Filtered summary mismatch")
            require("April" in page.locator("#details").inner_text(), "Removed selection stayed stale")
            with page.expect_download() as downloaded:
                page.locator("#download").click()
            exported = list(csv.DictReader(io.StringIO(Path(downloaded.value.path()).read_text())))
            require(len(exported) == 1 and exported[0]["month"] == "2026-04", "Export scope mismatch")
            require(exported[0]["net_revenue_eur"] == "-10", "Export lost negative value")
            checks.append("filter, selection, summary, table and CSV reconciliation")

            page.locator("#period").select_option("q3")
            require(page.locator("#empty").is_visible(), "Empty view not exposed")
            require(page.locator(".mark").count() == 0, "Empty view retained marks")
            require("No month" in page.locator("#details").inner_text(), "Empty view retained details")
            page.locator("#reset").click()
            require(page.locator("#period").input_value() == "all", "Reset did not restore period")
            require(not page.locator("#losses").is_checked(), "Reset did not restore filter")
            require(page.locator("#table-rows tr").count() == 6, "Reset did not restore rows")
            checks.append("empty state and reset")

            page.locator("#period").select_option("q2")
            page.locator(".mark[data-month='2026-05']").click()
            page.set_viewport_size({"width": 320, "height": 800})
            page.wait_for_function("Math.abs(document.querySelector('#chart').viewBox.baseVal.width - Math.max(260, Math.round(document.querySelector('#chart-shell').clientWidth))) < 2")
            require("May" in page.locator("#details").inner_text(), "Resize lost selection")
            require(page.evaluate("document.activeElement?.dataset.month") == "2026-05", "Resize lost chart focus")
            require(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "Narrow page overflows")
            checks.append("narrow resize with active selection and focus")
            if args.artifacts:
                args.artifacts.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(args.artifacts / "interactive-narrow.png"), full_page=True)

            touch = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            mobile = touch.new_page()
            mobile.set_default_timeout(5000)
            mobile.goto(source.as_uri(), wait_until="load")
            mobile.locator(".mark[data-month='2026-02']").tap()
            require("Missing" in mobile.locator("#details").inner_text(), "Touch inspection failed")
            mobile.locator("#losses").tap()
            require(mobile.locator(".mark").count() == 1, "Touch filtering failed")
            mobile.locator("#reset").tap()
            require(mobile.locator(".mark").count() == 6, "Touch reset failed")
            checks.append("emulated touch inspection, filter and reset")
            if args.artifacts:
                mobile.screenshot(path=str(args.artifacts / "interactive-touch.png"), full_page=True)
            print(json.dumps({"status": "passed", "browser": browser.version, "checks": checks,
                              "not_checked": ["actual screen reader", "physical touch device", "native skill loading"]}, indent=2))
            return 0
        except (AssertionError, Error, OSError) as error:
            print(json.dumps({"status": "failed", "completed_checks": checks, "reason": str(error)[:800]}, indent=2))
            return 1
        finally:
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser-executable")
    parser.add_argument("--artifacts", type=Path)
    raise SystemExit(run(parser.parse_args()))
