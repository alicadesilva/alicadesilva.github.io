"""Click through the site's interactive parts and check each one does what it should."""
import functools, http.server, json, re, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(SITE)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_address[1]}/"
results = []

def check(name, ok, detail=""):
    results.append(("PASS" if ok else "FAIL", name, detail))

with sync_playwright() as p:
    b = p.chromium.launch()
    # ---- desktop
    page = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE, wait_until="networkidle")

    # poem tabs
    tab2 = page.get_by_role("tab", name="The Last Goodbye")
    tab2.scroll_into_view_if_needed(); page.wait_for_timeout(800)
    box_before = tab2.bounding_box()
    tab2.click()
    page.wait_for_timeout(300)
    box_after = tab2.bounding_box()
    vis = page.evaluate("[...document.querySelectorAll('.poem')].map(p => !p.hidden)")
    check("Poem tab shows only The Last Goodbye", vis == [False, True, False], str(vis))
    check("Clicked poem tab stays where it was", abs(box_before["y"] - box_after["y"]) < 1 and abs(box_before["x"] - box_after["x"]) < 1, f"{box_before} -> {box_after}")
    check("Selected tab is pink", page.evaluate("getComputedStyle(document.querySelector('#tab-the-last-goodbye')).backgroundColor") == "rgb(255, 79, 154)")
    tab2.focus(); page.keyboard.press("ArrowRight"); page.wait_for_timeout(200)
    check("Arrow key moves to The Ink", page.evaluate("document.activeElement.id") == "tab-the-ink"
          and page.evaluate("!document.getElementById('poem-the-ink').hidden"))
    page.get_by_role("tab", name="A Place Called Taiwan").click()

    # photo viewer
    page.locator(".photos a").nth(2).click()
    page.wait_for_timeout(500)
    check("Photo viewer opens", page.evaluate("document.getElementById('viewer').open"))
    src1 = page.evaluate("document.querySelector('#viewer img').src")
    check("Viewer shows the full photo 3", src1.endswith("photo-03.jpg"), src1)
    check("Viewer counter says 3 of 16", page.inner_text(".viewer-count") == "3 of 16")
    page.screenshot(path=str(OUT / "viewer-desktop.png"))
    page.keyboard.press("ArrowRight"); page.wait_for_timeout(200)
    check("Right arrow goes to photo 4", page.evaluate("document.querySelector('#viewer img').src").endswith("photo-04.jpg"))
    page.click(".viewer-prev"); page.click(".viewer-prev"); page.wait_for_timeout(200)
    check("Previous button goes back to photo 2", page.evaluate("document.querySelector('#viewer img').src").endswith("photo-02.jpg"))
    page.keyboard.press("Escape"); page.wait_for_timeout(300)
    check("Escape closes the viewer", not page.evaluate("document.getElementById('viewer').open"))
    check("Focus returns to the photo", page.evaluate("document.activeElement.closest('.photos') !== null"))
    page.locator(".photos a").nth(0).click(); page.wait_for_timeout(300)
    page.click(".viewer-close"); page.wait_for_timeout(300)
    check("Close button closes the viewer", not page.evaluate("document.getElementById('viewer').open"))

    # every photo fits on screen in the viewer, portrait ones too
    for size in [(1440, 900), (1280, 720)]:
        page.set_viewport_size({"width": size[0], "height": size[1]})
        worst = 0
        for n in range(16):
            page.locator(".photos a").nth(n).click(); page.wait_for_timeout(250)
            page.wait_for_function("document.querySelector('#viewer img').complete")
            worst = max(worst, page.evaluate("document.querySelector('#viewer img').getBoundingClientRect().bottom"))
            page.keyboard.press("Escape"); page.wait_for_timeout(150)
        check(f"All 16 photos fit the screen in the viewer at {size[0]}x{size[1]}", worst <= size[1] - 48, f"lowest photo edge {worst}")
    page.set_viewport_size({"width": 1440, "height": 900})

    # nav anchors land below the sticky header
    for name, target in [("Writing", "writing"), ("Photography", "photography"), ("About", "about")]:
        page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
        page.locator(".site-nav").get_by_role("link", name=name, exact=True).click()
        page.wait_for_timeout(1500)
        top = page.evaluate(f"document.getElementById('{target}').getBoundingClientRect().top")
        check(f"Menu link {name} lands its section just under the header", 90 <= top <= 110, f"top={top}")
    page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    page.get_by_role("link", name="Get in touch").click(); page.wait_for_timeout(1500)
    top = page.evaluate("document.getElementById('about').getBoundingClientRect().top")
    check("Get in touch goes to About", 90 <= top <= 110, f"top={top}")
    check("Header stays at the top while scrolling", page.evaluate("document.querySelector('.site-header').getBoundingClientRect().top") == 0)

    # links on the home page
    hrefs = page.evaluate("[...document.querySelectorAll('a')].map(a => a.getAttribute('href'))")
    check("Email buttons use the right address", hrefs.count("mailto:alicadesilva@gmail.com") == 2)
    check("6 writing links go to sidehustles.com", sum(1 for h in hrefs if h and h.startswith("https://sidehustles.com/")) == 6)

    # blog: links work, video plays, share links get filled in
    page.goto(BASE + "blog/", wait_until="networkidle")
    page.get_by_role("link", name="Fiction", exact=True).click(); page.wait_for_load_state("networkidle")
    check("Fiction category lists 2 posts", page.locator(".post-card").count() == 2, page.url)
    page.goto(BASE + "blog/", wait_until="networkidle")
    hs = page.evaluate("[...document.querySelectorAll('.post-card')].map(c => Math.round(c.getBoundingClientRect().height))")
    check("All blog cards are the same height as on Wix (386px)", all(h == 386 for h in hs), str(hs))
    page.goto(BASE + "blog/fiction/", wait_until="networkidle")
    page.locator(".post-card h2 a").first.click(); page.wait_for_load_state("networkidle")
    check("Post opens from the list", "/blog/mission-failed/" in page.url, page.url)
    cp = page.locator(".copy-link")
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    w0 = cp.bounding_box()["width"]; cp.click(); page.wait_for_timeout(200)
    check("Copy link keeps its size when clicked", abs(cp.bounding_box()["width"] - w0) < 0.5 and "copied" in cp.inner_text(), f"{w0} -> {cp.bounding_box()['width']} '{cp.inner_text()}'")
    check("Recent Posts match Wix (Not Drunk Enough only)", page.locator(".recent li").count() == 1 and "Not Drunk" in page.inner_text(".recent li"))
    fb = page.get_attribute("[data-share=facebook]", "href")
    check("Share links include the post address", "mission-failed" in fb, fb)
    page.goto(BASE + "blog/how-to-sink-successfully/", wait_until="networkidle")
    ok = page.evaluate("""async () => { const v = document.querySelector('video'); v.muted = true; await v.play(); await new Promise(r => setTimeout(r, 1500)); return v.currentTime > 0.5; }""")
    check("Blog video plays", ok)
    # all internal links on all pages resolve
    seen, todo, bad = set(), [BASE], []
    while todo:
        url = todo.pop()
        if url in seen: continue
        seen.add(url)
        r = page.goto(url)
        if r.status >= 400: bad.append(f"{r.status} {url}"); continue
        for h in page.evaluate("[...document.querySelectorAll('a[href], img[src], source[src]')].map(a => a.href || a.src)"):
            h = h.split("#")[0]
            if h.startswith(BASE) and h not in seen:
                if h.endswith((".jpg", ".mp4", ".png", ".svg")):
                    rr = page.request.get(h)
                    seen.add(h)
                    if rr.status >= 400: bad.append(f"{rr.status} {h}")
                else:
                    todo.append(h)
    check("Every internal link and image loads", not bad, "; ".join(bad[:5]) + f" (checked {len(seen)})")
    r = page.goto(BASE + "no-such-page/")
    check("Unknown address gives 404 (host serves 404.html)", r.status == 404)
    check("No script errors on desktop", not errors, "; ".join(errors))

    # ---- phone
    m = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    m.goto(BASE, wait_until="networkidle")
    btn = m.locator(".menu-button")
    before = btn.bounding_box()
    check("Phone menu is hidden at first", not m.locator("#site-nav").is_visible())
    btn.click(); m.wait_for_timeout(300)
    check("Menu button opens the menu", m.locator("#site-nav").is_visible())
    check("Menu button stays put and becomes Close", btn.bounding_box() == before and btn.get_attribute("aria-expanded") == "true"
          and m.inner_text(".menu-button .visually-hidden") == "Close menu")
    m.screenshot(path=str(OUT / "menu-mobile.png"))
    m.locator("#site-nav").get_by_role("link", name="Poetry").click(); m.wait_for_timeout(1500)
    check("Tapping a menu link closes the menu and jumps", not m.locator("#site-nav").is_visible()
          and 60 <= m.evaluate("document.getElementById('poetry').getBoundingClientRect().top") <= 90)
    check("No sideways scrolling on phone", m.evaluate("document.documentElement.scrollWidth <= innerWidth"))
    m.locator(".photos a").first.tap(); m.wait_for_timeout(500)
    m.screenshot(path=str(OUT / "viewer-mobile.png"))
    check("Photo viewer opens on phone", m.evaluate("document.getElementById('viewer').open"))
    b.close()
srv.shutdown()
for r in results:
    print(*r, sep=" | ")
print("FAILS:", sum(1 for r in results if r[0] == "FAIL"))
