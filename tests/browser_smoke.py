"""Exercise the generated static portfolio through its real HTTP entry points."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/"
try:
    with sync_playwright() as p:
        launch={'headless':True}
        if os.getenv('CHROMIUM_EXECUTABLE'): launch['executable_path']=os.environ['CHROMIUM_EXECUTABLE']
        browser=p.chromium.launch(**launch)
        for width,height in [(1440,1000),(1024,768),(390,844),(320,640)]:
            page=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(url,wait_until="load")
            assert page.locator(".project-card").count()==9
            assert "Amir Mohammad" in page.locator("h1").inner_text()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), f"Home overflow {width}"
            assert page.get_by_role("link",name="Download CV",exact=True).get_attribute("href").endswith(".pdf")
            assert page.get_by_role("link",name="Launch Space",exact=False).get_attribute("href").startswith("https://huggingface.co/spaces/")
            page.get_by_role("button",name="AI systems",exact=True).click()
            assert page.locator(".project-card:visible").count()==3
            page.get_by_role("button",name="Research & ML",exact=True).click()
            assert page.locator(".project-card:visible").count()==4
            page.get_by_role("button",name="All projects",exact=True).click()
            assert page.locator(".project-card:visible").count()==9
            search=page.get_by_role("searchbox",name="Search projects")
            search.fill("Type-2")
            assert page.locator(".project-card:visible").count()==1
            assert "Type-2 Uncertainty Lab" in page.locator(".project-card:visible").inner_text()
            search.fill("not-a-project")
            assert page.locator("#empty-state").is_visible()
            page.get_by_role("button",name="Reset filters").click()
            assert page.locator(".project-card:visible").count()==9
            if width<=900:
                page.get_by_role("button",name="Menu",exact=True).click()
                assert page.locator(".sidebar").evaluate("(el)=>!el.inert")
                page.locator("#navigation").get_by_text("Projects",exact=True).click()
                assert not page.locator(".sidebar").evaluate("(el)=>!el.inert")
                assert page.get_by_role("button",name="Menu",exact=True).get_attribute("aria-expanded")=="false"
            for card in page.locator(".project-main").all():
                href=card.get_attribute("href")
                detail=browser.new_page(viewport={"width":width,"height":height})
                detail.goto(url+href,wait_until="load")
                assert detail.locator("h1").count()==1
                assert detail.locator(".diagram-card").count()==2
                assert detail.locator(".graph-figure img").count()==2
                for image in detail.locator(".graph-figure img").all():
                    image.scroll_into_view_if_needed()
                    assert image.evaluate("(img) => img.complete && img.naturalWidth > 0")
                assert detail.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), f"{href} overflow {width}"
                detail.close()
            assert not errors, errors
            if os.getenv('PORTFOLIO_SCREENSHOTS'):
                target=Path(os.environ['PORTFOLIO_SCREENSHOTS']);target.mkdir(parents=True,exist_ok=True)
                page.goto(url,wait_until='load')
                page.screenshot(path=str(target/f'portfolio-{width}.png'),full_page=False)
            page.close()
        browser.close()
        print("Desktop, tablet and mobile smoke tests passed (4 viewports / 9 case studies).")
finally:
    server.shutdown()
