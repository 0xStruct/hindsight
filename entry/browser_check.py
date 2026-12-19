"""Optional Chrome walkthrough. Simulate the live response without a provider request."""

import argparse
import threading
from http.server import ThreadingHTTPServer
from time import monotonic
from unittest.mock import patch

import server
from playwright.sync_api import sync_playwright
from savant import ReviewError


def tab_to(page, selector):
    for _ in range(60):
        if page.evaluate(
            "(selector) => document.activeElement.matches(selector)", selector
        ):
            return
        page.keyboard.press("Tab")
    raise AssertionError(f"Unable to reach {selector} by keyboard")


def keyboard_walk(page):
    for selector in (
        "#yes",
        "nav [data-section=sources]",
        ".source summary",
        "nav [data-section=clause]",
        ".challenge summary",
        "#review [data-action=compare]",
    ):
        tab_to(page, selector)
        page.keyboard.press("Enter")
    assert page.locator("dialog[open]").count() == 1
    tab_to(page, "[data-method=expanded]")
    page.keyboard.press("Enter")
    assert "Expanded RAG" in page.inner_text("#review")
    assert page.locator("#review:focus").count() == 1


def walk(page):
    page.set_default_timeout(5000)
    click = page.click
    for case in ("parks", "connections"):
        assert page.locator(f"[data-case={case}]").is_visible()
    assert page.locator("[data-case=parks]").get_attribute("aria-pressed") == "true"
    live_case = page.locator("[data-case=connections]")
    live_case.focus()
    live_case.press("Enter")
    assert live_case.get_attribute("aria-pressed") == "true"
    assert "utilities" in page.inner_text("#question")
    click("[data-case=parks]")
    click("#methodHelp")
    assert "7,748" in page.inner_text("#dialog")
    assert "Snap checks readiness" in page.inner_text("#dialog")
    page.keyboard.press("Escape")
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
    click("nav [data-section=snap]")
    assert "Request independent records" in page.inner_text("#snapOutput")
    page.select_option("#snapCase", "records_available")
    assert "Send to the committee for review" in page.inner_text("#snapOutput")
    page.fill("#snapText", "New observations for the committee.")
    assert "Edited observations" in page.inner_text("#snapOutput")
    page.select_option("#snapCase", "counts_only")
    assert "offline replay" in page.inner_text("#snapOutput").lower()
    for key in ["parks", "connections"]:
        click(f"[data-case={key}]")
        click("nav [data-section=snap]")
        assert "Request independent records" in page.inner_text("#snapOutput")
        if key == "connections":
            assert "household receipts" in page.inner_text(".snap-grid").lower()
            click("nav [data-section=followup]")
            assert "Full archive · Unscored" in page.inner_text(".reading")
            assert "network pressure" in page.inner_text(".reading").lower()
            assert "household fee cap underspecified" in page.inner_text(".notice")
            assert page.locator(".reading .source").count() == 4
            click("nav [data-section=snap]")
        page.select_option("#snapCase", "records_available")
        assert "Send to the committee for review" in page.inner_text("#snapOutput")
        for mode in ["full", "hybrid", "expanded"]:
            click("#compare")
            click(f"[data-method={mode}]")
            click("nav [data-section=sources]")
            assert page.locator(".source").count() == 4
            click("nav [data-section=clause]")
            assert page.locator(".clause p").count() == 2
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    click("[data-case=parks]")
    click("#edit")
    page.fill("#draft", "Set a new payment threshold.")
    click("[data-action=apply]")
    assert "Local draft" in page.inner_text("#mode")
    assert not page.locator(".reviewCard").count()
    click("#no")
    assert "Hold payment" in page.inner_text("#reason")
    click("[data-action=restore]")
    assert "Offline replay" in page.inner_text("#mode")


def check_replay_links(page, url):
    page.goto(url + "?case=connections&view=snap&packet=records_available#review")
    assert (
        page.locator("nav [data-section=snap]").get_attribute("aria-pressed") == "true"
    )
    assert page.locator("#snapCase").input_value() == "records_available"
    assert "Send to the committee for review" in page.inner_text("#snapOutput")
    page.goto(url + "?case=connections&view=clause#review")
    assert (
        page.locator("nav [data-section=clause]").get_attribute("aria-pressed")
        == "true"
    )
    assert "recoverable pre-financing advance" in page.inner_text(".clause")
    page.goto(url + "?case=parks&view=snap&packet=unknown#review")
    assert page.locator("#snapCase").input_value() == "counts_only"
    assert "Request independent records" in page.inner_text("#snapOutput")


def main(channel):
    errors = []
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), server.Handler) as httpd,
        sync_playwright() as p,
    ):
        httpd.live = False
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        browser = p.chromium.launch(channel=channel)
        for width, height in [(1280, 720), (320, 760)]:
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
            url = (
                (server.WEB / "index.html").as_uri()
                if width == 320
                else f"http://127.0.0.1:{httpd.server_port}/"
            )
            check_replay_links(page, url)
            page.goto(url)
            keyboard_walk(page)
            page.reload()
            walk(page)
            page.click("#live")
            page.fill("#draft", "Review an amended clause")
            page.click("#editor [type=submit]")
            if width == 320:
                page.wait_for_selector("#localOnly")
                continue
            page.wait_for_selector("#again")
            httpd.live = True
            with patch.object(server, "api_key", return_value=""):
                page.click("#again")
                page.get_by_text("No SubQ key configured.", exact=False).wait_for()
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
                    server,
                    "review",
                    side_effect=[
                        ReviewError("Interrupted"),
                        {**answer, "evidence": [None]},
                        answer,
                    ],
                ) as review,
            ):
                httpd.live = True
                page.click("#again")
                page.get_by_text("Review failed.", exact=False).wait_for()
                page.click("#again")
                page.get_by_text("The review was incomplete.", exact=False).wait_for()
                assert page.inner_text("#mode") == "Offline replay"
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
