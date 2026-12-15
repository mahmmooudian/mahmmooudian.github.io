"""Browser checks using a local HTTP server; no external services are required."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"
try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width, height in [(1440, 1000), (390, 844)]:
            page = browser.new_page(viewport={"width":width,"height":height}, reduced_motion="reduce")
            errors=[]
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url, wait_until="load")
            assert page.locator(".project-card").count()==8
            assert "Amir Mohammad" in page.locator("h1").inner_text()
            assert page.locator(".avatar-portrait").count()==1
            assert not page.locator(".wave-button").is_visible()
            assert page.locator(".avatar-portrait").evaluate("(img) => img.complete && img.naturalWidth > 0")
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "Horizontal overflow"
            page.get_by_role("button", name="AI systems", exact=True).click()
            assert page.locator(".project-card:visible").count()==3
            page.get_by_role("button", name="All projects", exact=True).click()
            assert page.locator(".project-card:visible").count()==8
            if width < 731:
                page.get_by_role("button", name="Menu", exact=True).click()
                assert page.locator("#navigation").is_visible()
                page.locator("#navigation").get_by_text("Projects", exact=True).click()
                assert not page.locator("#navigation").is_visible()
            for card in page.locator(".project-main").all():
                href=card.get_attribute("href")
                detail=browser.new_page(viewport={"width":width,"height":height})
                detail.goto(url+href, wait_until="load")
                assert detail.locator("h1").count()==1
                assert detail.locator(".diagram-card").count()==2
                assert detail.locator(".graph-figure img").count()==2
                for image in detail.locator(".graph-figure img").all():
                    image.scroll_into_view_if_needed()
                    assert image.evaluate("(img) => img.complete && img.naturalWidth > 0")
                assert detail.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), href
                detail.close()
            assert not errors, errors
            page.close()
        page=browser.new_page(viewport={"width":1440,"height":1000},reduced_motion="no-preference")
        page.goto(url,wait_until="load")
        # Graceful fallback is correct if rendering is unavailable.
        wave=page.locator(".wave-button")
        if wave.is_visible():
            wave.click()
            page.wait_for_selector(".avatar-wrap.wave-active")
            page.wait_for_function("!document.querySelector('.avatar-wrap').classList.contains('wave-active')")
            assert page.locator(".avatar-portrait").is_visible()
        assert page.locator(".avatar-portrait").evaluate("(img) => img.naturalWidth > 0")
        page.close()
        browser.close()
finally:
    server.shutdown()
