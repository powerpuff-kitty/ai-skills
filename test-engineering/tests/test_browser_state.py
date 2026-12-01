#!/usr/bin/env python3
"""Run actual browser state checks; exit 0 pass, 1 failure, 2 unavailable.

Requires Python Playwright and its Chromium runtime. Does not install dependencies.
Optional --browser-executable selects an existing compatible executable.
Uses only synthetic local files and a new isolated browser context.
"""
import argparse
import asyncio
import functools
import http.server
import json
from pathlib import Path
import threading

ROOT = Path(__file__).resolve().parents[1] / "assets/browser-state-example"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


async def run(args):
    try:
        from playwright.async_api import Error, expect, async_playwright
    except ImportError:
        print(json.dumps({"status": "unavailable", "reason": "Python Playwright missing"}))
        return 2
    completed = []
    async with async_playwright() as runtime:
        try:
            browser = await runtime.chromium.launch(headless=True, executable_path=args.browser_executable, timeout=15000)
        except Error as error:
            print(json.dumps({"status": "unavailable", "reason": str(error)[:800]}))
            return 2
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(ROOT)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            context = await browser.new_context(viewport={"width": 1100, "height": 850})
            page = await context.new_page()
            page.set_default_timeout(5000)
            drafts, languages = asyncio.Queue(), asyncio.Queue()
            async def capture_draft(route):
                drafts.put_nowait(route)
            async def capture_language(route):
                languages.put_nowait(route)
            async def take(queue, suffix):
                route = await asyncio.wait_for(queue.get(), timeout=5)
                if not route.request.url.endswith(suffix):
                    raise AssertionError(f"Unexpected intercepted request: {route.request.url}")
                return route
            await page.route("**/saved-draft.json", capture_draft)
            await page.route("**/dictionaries/*.json", capture_language)
            await page.goto(f"http://127.0.0.1:{server.server_port}/", wait_until="domcontentloaded")
            await expect(page.locator("#draft-status")).to_have_text("Restoring saved draft…")
            await page.locator("#draft").fill("User entered before restore")
            await page.wait_for_function("document.querySelector('#draft').value.length > 0")
            saved = await take(drafts, "/saved-draft.json")
            await saved.fulfill(path=str(ROOT / "saved-draft.json"), content_type="application/json")
            await expect(page.locator("#draft-status")).to_have_attribute("data-restored", "true")
            await expect(page.locator("#draft-status")).to_have_text("Unsaved changes")
            await expect(page.locator("#draft")).to_have_value("User entered before restore")
            completed.append("late restoration preserves user edits")

            await page.locator("#locale").select_option("fr")
            await expect(page.locator("#language-status")).to_have_text("Loading fr")
            await page.locator("#locale").select_option("ar")
            await expect(page.locator("#language-status")).to_have_text("Loading ar")
            await page.wait_for_function("document.querySelector('#locale').value === 'ar'")
            fr = await take(languages, "/fr.json")
            ar = await take(languages, "/ar.json")
            await ar.fulfill(path=str(ROOT / "dictionaries/ar.json"), content_type="application/json")
            await expect(page.locator("html")).to_have_attribute("lang", "ar")
            await fr.fulfill(path=str(ROOT / "dictionaries/fr.json"), content_type="application/json")
            await expect(page.locator("#language-status")).to_have_attribute("data-settled-request", "1")
            await expect(page.locator("html")).to_have_attribute("lang", "ar")
            await expect(page.locator("html")).to_have_attribute("dir", "rtl")
            await expect(page.locator("#draft")).to_have_value("User entered before restore")
            completed.append("out-of-order locale results keep latest selection and draft")

            await page.locator("#locale").select_option("en")
            await expect(page.locator("#language-status")).to_have_text("Loading en")
            stale = json.loads((ROOT / "dictionaries/en.json").read_text())
            stale["revision"] = "v1"
            request = await take(languages, "/en.json")
            await request.fulfill(json=stale)
            await expect(page.locator("#retry")).to_be_visible()
            await expect(page.locator("html")).to_have_attribute("lang", "ar")
            await page.locator("#retry").click()
            await expect(page.locator("#language-status")).to_have_text("Loading en")
            request = await take(languages, "/en.json")
            await request.abort("failed")
            await expect(page.locator("#retry")).to_be_visible()
            await expect(page.locator("html")).to_have_attribute("lang", "ar")
            await page.locator("#retry").click()
            await expect(page.locator("#language-status")).to_have_text("Loading en")
            request = await take(languages, "/en.json")
            await request.fulfill(path=str(ROOT / "dictionaries/en.json"), content_type="application/json")
            await expect(page.locator("html")).to_have_attribute("lang", "en")
            await expect(page.locator("#retry")).to_be_hidden()
            completed.append("stale revision and network failure preserve committed UI; retry recovers")

            await page.locator("#save").focus()
            await page.keyboard.press("Enter")
            await expect(page.locator("#draft-status")).to_have_text("Saved locally")
            await page.reload(wait_until="domcontentloaded")
            await expect(page.locator("#draft-status")).to_have_text("Saved draft restored")
            await expect(page.locator("#draft")).to_have_value("User entered before restore")
            completed.append("keyboard save survives page reload in same isolated context")
            await page.set_viewport_size({"width": 320, "height": 800})
            if not await page.evaluate("document.documentElement.scrollWidth <= innerWidth"):
                raise AssertionError("Narrow layout overflows")
            if args.artifacts:
                args.artifacts.mkdir(parents=True, exist_ok=True)
                await page.screenshot(path=str(args.artifacts / "recovered-draft.png"), full_page=True)
            completed.append("narrow layout after recovery")
            print(json.dumps({"status": "passed", "browser": browser.version, "checks": completed,
                              "not_checked": ["framework SSR hydration", "physical device", "screen reader", "cross-process durable server save", "linguistic quality"]}, indent=2))
            return 0
        except (Error, AssertionError, asyncio.TimeoutError, OSError) as error:
            print(json.dumps({"status": "failed", "completed_checks": completed, "reason": str(error)[:800]}))
            return 1
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)
            await browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser-executable")
    parser.add_argument("--artifacts", type=Path)
    raise SystemExit(asyncio.run(run(parser.parse_args())))
