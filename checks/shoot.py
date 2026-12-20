"""Serve the site locally (inside this script only) and take 2x screenshots plus basic checks.

Usage: python shoot.py <site dir> <out dir>
"""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
Handler = functools.partial(Quiet, directory=str(SITE))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_address[1]}/"

PAGES = ["", "blog/", "blog/college-life/", "blog/being-first-gen-students-sucks/",
         "blog/the-gibraltar-of-the-west-indies/", "blog/how-to-sink-successfully/", "404.html"]
report = {"errors": [], "broken": [], "pages": {}}

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, w, h, mobile in [("desktop", 1440, 900, False), ("mobile", 390, 844, True)]:
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, is_mobile=mobile, has_touch=mobile)
        page = ctx.new_page()
        page.on("console", lambda m: report["errors"].append(f"{m.type}: {m.text}") if m.type == "error" else None)
        page.on("pageerror", lambda ex: report["errors"].append(f"pageerror: {ex}"))
        page.on("response", lambda r: report["broken"].append(f"{r.status} {r.url}") if r.status >= 400 and "127.0.0.1" in r.url and not r.url.endswith("404.html") else None)
        page.on("requestfailed", lambda r: report["broken"].append(f"FAILED {r.failure} {r.url}"))
        for path in PAGES:
            page.goto(BASE + path, wait_until="networkidle")
            page.wait_for_function("[...document.styleSheets].some(s => s.href && s.href.includes('site.css') && s.cssRules.length > 50)", timeout=20000)
            page.evaluate("document.fonts.ready")
            for y in range(0, 12000, 600):
                page.evaluate(f"window.scrollTo({{top:{y},behavior:'instant'}})"); page.wait_for_timeout(60)
            page.evaluate("window.scrollTo({top:0,behavior:'instant'})"); page.wait_for_timeout(500)
            slug = (path.strip("/").replace("/", "_") or "home").replace(".html", "")
            page.add_style_tag(content=".site-header{position:relative!important}")  # sticky headers land mid-page in full-page shots
            page.screenshot(path=str(OUT / f"{slug}-{name}.png"), full_page=True)
            report["pages"][f"{slug}-{name}"] = page.evaluate("""() => ({
              height: document.body.scrollHeight, width: document.documentElement.scrollWidth,
              overflowX: document.documentElement.scrollWidth > innerWidth,
              fonts: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight),
              imgsMissing: [...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.getAttribute('src')).map(i => i.src),
              h1: [...document.querySelectorAll('h1')].map(h => h.innerText)
            })""")
        ctx.close()
    b.close()
srv.shutdown()
(OUT / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print(json.dumps({"errors": report["errors"][:20], "broken": sorted(set(report["broken"]))[:30],
                  "pages": {k: {kk: v[kk] for kk in ("height", "overflowX", "imgsMissing", "h1")} for k, v in report["pages"].items()}}, indent=1))
