"""Optional Chrome walkthrough. Simulate the live response without a provider request."""

import argparse
import threading
from http.server import ThreadingHTTPServer
from time import monotonic
from unittest.mock import patch

import server
from playwright.sync_api import sync_playwright
from savant import ReviewError


def walk(page):
    page.set_default_timeout(5000)
    click = page.click
    start = monotonic()
    page.locator("#yes").press("Enter")
    assert "50% reported" in page.inner_text("#reason")
    click("nav [data-section=sources]")
    assert page.locator(".source[open] a").count() == 3
    assert "P075997" in page.inner_text(".notice")
    click("nav [data-section=clause]")
    click(".challenge summary")
    assert "community" in page.inner_text(".challenge")
    assert "sustainable financing" in page.inner_text(".clause")
    click("#compare")
    assert page.locator(".comparison").count() == 3
    assert "2,437,380" in page.inner_text(".drawer")
    print(
        "Vote → source → clause → self-critique → comparison in",
        round(monotonic() - start, 1),
        "seconds (automated)",
    )
    page.keyboard.press("Escape")
    click("nav [data-section=followup]")
    assert "Bolivia" in page.inner_text(".reading")
    assert page.locator(".reading .sourceLink").count() == 4
    for key in ["parks", "connections"]:
        page.select_option("#case", key)
        for mode in ["full", "hybrid", "expanded"]:
            click("#compare")
            click(f"[data-method={mode}]")
            click("nav [data-section=sources]")
            assert page.locator(".source").count() == 4
            click("nav [data-section=clause]")
            assert page.locator(".clause p").count() == 2
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.select_option("#case", "parks")
    click("#edit")
    page.fill("#draft", "Set a new payment threshold.")
    click("[data-action=apply]")
    assert "Local draft" in page.inner_text("#mode")
    assert not page.locator(".reviewCard").count()
    click("#no")
    assert "Hold payment" in page.inner_text("#reason")
    click("[data-action=restore]")
    assert "Offline replay" in page.inner_text("#mode")


def main(channel):
    errors = []
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), server.Handler) as httpd,
        sync_playwright() as p,
    ):
        httpd.live = False
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        browser = p.chromium.launch(channel=channel)
        for width, height in [(1366, 825), (390, 844)]:
            page = browser.new_page(
                viewport={"width": width, "height": height}, reduced_motion="reduce"
            )
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on(
                "console",
                lambda event: (
                    errors.append(event.text)
                    if "Content Security Policy" in event.text
                    else None
                ),
            )
            page.goto(
                (server.WEB / "index.html").as_uri()
                if width == 390
                else f"http://127.0.0.1:{httpd.server_port}/"
            )
            walk(page)
            page.click("#live")
            page.fill("#draft", "Review an amended clause")
            page.click("#editor [type=submit]")
            if width == 390:
                page.wait_for_selector("#localOnly")
                continue
            page.wait_for_selector("#again")
            answer = {
                "proposal": "Review an amended clause",
                "elapsed_seconds": 1.1,
                "evidence": [],
                "decision": "defer",
                **dict.fromkeys(
                    [
                        "test",
                        "risk",
                        "alternative",
                        "replacement_clause",
                        "challenge",
                        "uncertainty",
                    ],
                    "Demo answer",
                ),
            }
            with (
                patch.object(server, "api_key", return_value="stub"),
                patch.object(
                    server, "review", side_effect=[ReviewError("Interrupted"), answer]
                ) as review,
            ):
                httpd.live = True
                page.click("#again")
                page.get_by_text("Review failed.", exact=False).wait_for()
                page.click("#again")
                page.get_by_text("Live result", exact=True).wait_for()
                review.assert_called_with("parks", answer["proposal"])
                assert "Demo answer" in page.inner_text("#review")
                httpd.live = False
        browser.close()
        httpd.shutdown()
    assert not errors, errors
    print("Chrome walkthrough passed. No Savant requests.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", default="chrome")
    main(parser.parse_args().channel)
