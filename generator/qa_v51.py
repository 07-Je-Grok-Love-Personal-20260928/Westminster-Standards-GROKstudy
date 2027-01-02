import os, json, re, glob, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

BASE = "/workspace/Westminster-Standards-GROKstudy"
DOCS = os.path.join(BASE, "docs")
OUT = "/workspace/perf/v51"
os.makedirs(OUT, exist_ok=True)

# 1. Static checks
vrep = json.load(open(os.path.join(BASE, "generator/data/verse_report.json")))
unresolved = vrep.get("unresolved", [])
total_refs = vrep.get("total_refs", vrep.get("linked", 0))
mark_strips = 0
stars = 0
toc_checks = 0
for fp in glob.glob(os.path.join(DOCS, "*.html")):
    txt = open(fp, encoding="utf-8").read()
    # exclude redirect stub
    if "location.replace" in txt and len(txt) < 500:
        continue
    if 'class="mark-strip"' in txt:
        mark_strips += 1
    # check body only for ☆
    body_m = re.search(r"<main[^>]*>(.*)</main>", txt, re.S)
    if body_m:
        stars += body_m.group(1).count("☆")
    toc_m = re.search(r'<aside[^>]*id="toc"[^>]*>(.*?)</aside>', txt, re.S)
    if toc_m:
        toc_checks += toc_m.group(1).count("✅")

print(f"STATIC: verse_report_keys={list(vrep.keys())} unresolved={len(unresolved)} mark_strips={mark_strips} stars={stars} toc_checks={toc_checks}")
if unresolved:
    print("UNRESOLVED SAMPLE:", unresolved[:5])

# 2. Local static HTTP server
class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DOCS, **kw)
    def log_message(self, *a):
        pass

httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
port = httpd.server_address[1]
t = threading.Thread(target=httpd.serve_forever, daemon=True)
t.start()
url_base = f"http://127.0.0.1:{port}"

VIEWPORTS = [
    ("desktop", 1440, 900),
    ("tablet", 768, 1024),
    ("mobile390", 390, 844),
    ("mobile360", 360, 800),
]
PAGES = ["index.html", "creeds.html", "compare.html"]

errors = []
overflows = []
checks = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    for vp_name, w, h in VIEWPORTS:
        for mode in ["light", "dark"]:
            ctx = browser.new_context(viewport={"width": w, "height": h})
            page = ctx.new_page()
            js_errs = []
            page.on("pageerror", lambda e: js_errs.append(str(e)))
            for pg in PAGES:
                page.goto(f"{url_base}/{pg}", wait_until="networkidle", timeout=30000)
                if mode == "dark":
                    page.evaluate("document.documentElement.setAttribute('data-theme','dark')")
                else:
                    page.evaluate("document.documentElement.setAttribute('data-theme','light')")
                page.wait_for_timeout(150)

                # Check overflow collapsed
                ov1 = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                if ov1 > 1:
                    overflows.append((vp_name, mode, pg, "default", ov1))

                # Interact with .mmx if present
                mmx = page.locator(".mmx[data-mmx]").first
                if mmx.count() > 0:
                    mmx.scroll_into_view_if_needed()
                    page.wait_for_timeout(150)

                    # Screenshot 1: desktop light WSC mindmap
                    if vp_name == "desktop" and mode == "light" and pg == "index.html":
                        page.evaluate("document.getElementById('wsc-mindmap').scrollIntoView({block:'start'}); window.scrollBy(0,-72);"); page.wait_for_timeout(150); page.screenshot(path=os.path.join(OUT, "01-wsc-mindmap-desktop-light.png"))

                    # Screenshot 3: desktop light HC mindmap on creeds.html
                    if vp_name == "desktop" and mode == "light" and pg == "creeds.html":
                        page.evaluate("document.getElementById('hc-mindmap').scrollIntoView({block:'start'}); window.scrollBy(0,-72);"); page.wait_for_timeout(150); page.screenshot(path=os.path.join(OUT, "03-hc-mindmap-creeds-desktop.png"))

                    # Screenshot 4: mobile 390 light WSC mindmap
                    if vp_name == "mobile390" and mode == "light" and pg == "index.html":
                        page.evaluate("document.getElementById('wsc-mindmap').scrollIntoView({block:'start'}); window.scrollBy(0,-64);"); page.wait_for_timeout(150); page.screenshot(path=os.path.join(OUT, "04-mindmap-mobile-390.png"))

                    # Test expand all & check overflow
                    mmx.locator('[data-act="open-all"]').click()
                    page.wait_for_timeout(120)
                    ov_exp = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ov_exp > 1:
                        overflows.append((vp_name, mode, pg, "expanded-tree", ov_exp))

                    # Test flowchart view
                    mmx.locator('[data-view="flow"]').click()
                    page.wait_for_timeout(180)
                    ov_fl = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ov_fl > 1:
                        overflows.append((vp_name, mode, pg, "flow", ov_fl))

                    # Screenshot 2: desktop dark WSC flowchart
                    if vp_name == "desktop" and mode == "dark" and pg == "index.html":
                        page.evaluate("document.getElementById('wsc-mindmap').scrollIntoView({block:'start'}); window.scrollBy(0,-72);"); page.wait_for_timeout(150); page.screenshot(path=os.path.join(OUT, "02-wsc-flowchart-desktop-dark.png"))

                    # Test cards view
                    mmx.locator('[data-view="cards"]').click()
                    page.wait_for_timeout(150)
                    ov_cd = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ov_cd > 1:
                        overflows.append((vp_name, mode, pg, "cards", ov_cd))

                    # Switch back to tree & test filter pill
                    mmx.locator('[data-view="tree"]').click()
                    page.wait_for_timeout(100)
                    pills = mmx.locator(".mmx-pill")
                    if pills.count() > 1:
                        pills.nth(1).click()
                        page.wait_for_timeout(80)
                        pills.nth(0).click()

                    # Test collapse all
                    mmx.locator('[data-act="close-all"]').click()
                    page.wait_for_timeout(80)

                    # On desktop light, verify clickable Bible ref inside .mmx and jump link
                    if vp_name == "desktop" and mode == "light":
                        mmx.locator('[data-act="open-all"]').click()
                        page.wait_for_timeout(100)
                        vlink = mmx.locator("span.vr").first
                        if vlink.count() > 0:
                            vlink.click()
                            page.wait_for_timeout(250)
                            pop_vis = page.locator("#vpop.on, .vpop.on, #vpop.open, #vpop[data-open='1']").count()
                            pop_txt = page.evaluate("document.querySelector('.vpop, #vpop')?.innerText?.slice(0,90) || ''")
                            vlink.click()
                            page.wait_for_timeout(150)
                            checks.append({"page": pg, "bible_ref_popup": bool(pop_txt.strip()), "sample": pop_txt.strip()[:50]})
                        if pg == "creeds.html":
                            ld_btn = mmx.locator('a[data-open-ld="ld2"]').first
                            ld_btn.click()
                            page.wait_for_timeout(150)
                            ld2_open = page.evaluate("document.getElementById('ld2')?.open === true")
                            checks.append({"page": pg, "ld2_auto_open": ld2_open})
                else:
                    # compare.html dual mindmap
                    dual = page.locator(".mmx-dual").first
                    if dual.count() > 0:
                        dual.scroll_into_view_if_needed()
                        page.wait_for_timeout(100)
                        ov_d = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                        if ov_d > 1:
                            overflows.append((vp_name, mode, pg, "dual", ov_d))
            if js_errs:
                errors.append((vp_name, mode, js_errs))
            ctx.close()
    browser.close()
httpd.shutdown()

print("QA SUMMARY:")
print(json.dumps({
    "loads": len(VIEWPORTS) * 2 * len(PAGES),
    "js_errors": errors,
    "overflows": overflows,
    "interactive_checks": checks,
}, ensure_ascii=False, indent=2))
