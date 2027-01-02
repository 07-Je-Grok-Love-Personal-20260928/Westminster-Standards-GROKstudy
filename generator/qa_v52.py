#!/usr/bin/env python3
"""v5.2 Playwright Multi-Device QA & Visual Verification for Faithful Mind Maps."""
import json, os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

ROOT = "/workspace/Westminster-Standards-GROKstudy/docs"
OUT = "/workspace/perf/v52"
os.makedirs(OUT, exist_ok=True)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)
    def log_message(self, format, *args):
        pass

httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
port = httpd.server_address[1]
t = threading.Thread(target=httpd.serve_forever, daemon=True)
t.start()
BASE = f"http://127.0.0.1:{port}"

results = []
errors = []

VIEWPORTS = [
    ("desktop-1440", 1440, 900),
    ("tablet-768", 768, 1024),
    ("phone-390", 390, 844),
    ("phone-360", 360, 800),
]

PAGES = [
    ("index.html", "#mmx-wsc-kb"),
    ("creeds.html", "#mmx-hc-kb"),
    ("compare.html", "#dual-mindmap"),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    for vp_name, w, h in VIEWPORTS:
        for theme in ("light", "dark"):
            ctx = browser.new_context(viewport={"width": w, "height": h})
            page = ctx.new_page()
            js_errs = []
            page.on("pageerror", lambda e: js_errs.append(str(e)))
            page.on("console", lambda m: js_errs.append(m.text) if m.type == "error" else None)
            for pg, sel in PAGES:
                url = f"{BASE}/{pg}"
                page.goto(url, wait_until="networkidle")
                page.evaluate(f"document.documentElement.setAttribute('data-theme', '{theme}')")
                page.wait_for_timeout(120)
                metrics = page.evaluate("""() => {
                    const sw = document.documentElement.scrollWidth;
                    const cw = document.documentElement.clientWidth;
                    const ver = document.body.innerText.includes('v5.2');
                    const markStrips = document.querySelectorAll('main .mark-strip').length;
                    const stars = (document.querySelector('main')?.innerText || '').includes('☆');
                    const svgs = document.querySelectorAll('.mmb svg path').length;
                    return { sw, cw, overflow: sw > cw + 1, ver, markStrips, stars, svgs };
                }""")
                results.append({"vp": vp_name, "theme": theme, "page": pg, **metrics, "js_errs": len(js_errs)})
                if metrics["overflow"] or metrics["markStrips"] > 0 or metrics["stars"] or js_errs:
                    errors.append({"vp": vp_name, "theme": theme, "page": pg, "metrics": metrics, "js_errs": list(js_errs)})
            ctx.close()

    # Interactive functional tests + 4 crisp verification screenshots!
    # 1. Desktop Light: WSC faithful original mind-map board (switch to Q11-12 护理 or Q29-31 圣灵 to show rich braces!)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto(f"{BASE}/index.html", wait_until="networkidle")
    page.evaluate("document.documentElement.setAttribute('data-theme', 'light')")
    wsc_el = page.locator("#mmx-wsc-kb")
    wsc_el.scroll_into_view_if_needed()
    # Click '下一图' twice -> wsc-s03 (7-8 神的预旨), or click topic pill 'wsc-s10' (29-31 圣灵的拯救工作)
    wsc_el.locator(".mmb-tpill[data-sheet='wsc-s10']").click()
    page.wait_for_timeout(300)
    wsc_counter = wsc_el.locator("[data-counter]").inner_text()
    wsc_brace_count = wsc_el.locator(".mmb-sheet.on .mmb-brace path").count()
    wsc_el.screenshot(path=f"{OUT}/01-wsc-mindmap-board-light.png")

    # 2. Desktop Dark: WSC Horizontal Bezier Panorama
    page.evaluate("document.documentElement.setAttribute('data-theme', 'dark')")
    wsc_el.locator(".mmx-vbtn[data-view='panorama']").click()
    page.wait_for_timeout(350)
    pan_curves = wsc_el.locator(".mmb-pan-svg path").count()
    # Test clicking a panorama leaf node jumps back to board on that sheet
    wsc_el.locator(".mmb-pan-leaf[data-open-sheet='wsc-s03']").click()
    page.wait_for_timeout(200)
    pan_jump_ok = wsc_el.locator(".mmb-sheet.on").get_attribute("data-sheet") == "wsc-s03"
    # Switch back to panorama for screenshot
    wsc_el.locator(".mmx-vbtn[data-view='panorama']").click()
    page.wait_for_timeout(300)
    wsc_el.screenshot(path=f"{OUT}/02-wsc-panorama-dark.png")
    ctx.close()

    # 3. Desktop Light: Heidelberg faithful original 4-col mind-map board + #ld2 auto-open + Bible ref popup!
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto(f"{BASE}/creeds.html", wait_until="networkidle")
    page.evaluate("document.documentElement.setAttribute('data-theme', 'light')")
    hc_el = page.locator("#mmx-hc-kb")
    hc_el.scroll_into_view_if_needed()
    # Screenshot Lord's Day 1 (classic 唯一的安慰) or click Lord's Day 2 to test Bible ref (太 22:37-40) + #ld2 jump
    page.wait_for_timeout(300)
    hc_el.screenshot(path=f"{OUT}/03-hc-mindmap-board-light.png")
    hc_el.locator(".mmb-tpill[data-sheet='hc-ld2']").click()
    page.wait_for_timeout(250)
    # Test Bible ref popup inside LD 2 mind map
    vref = hc_el.locator(".mmb-sheet.on .vr").first
    vref_ok = False
    if vref.count() > 0:
        vref.click()
        page.wait_for_timeout(350)
        pop = page.locator("#vpop.open, #vpop.on, .vpop.open, .vpop.on")
        vref_ok = pop.count() > 0 or page.evaluate("!!document.querySelector('#vpop')?.classList.contains('show') || !!document.querySelector('#vpop')?.style.display && document.querySelector('#vpop').style.display !== 'none'")
        # dismiss
        vref.click()
        page.wait_for_timeout(150)
    # Test clicking 主日 2 jump badge auto-opens <details id="ld2">
    hc_el.locator(".mmb-sheet.on a[data-open-ld='ld2']").first.click()
    page.wait_for_timeout(250)
    ld2_open = page.evaluate("document.getElementById('ld2')?.open === true")
    ctx.close()

    # 4. Phone 390px Light: WSC faithful board on mobile (verify zero page overflow!)
    ctx = browser.new_context(viewport={"width": 390, "height": 844})
    page = ctx.new_page()
    page.goto(f"{BASE}/index.html", wait_until="networkidle")
    page.evaluate("document.documentElement.setAttribute('data-theme', 'light')")
    wsc_m = page.locator("#mmx-wsc-kb")
    wsc_m.scroll_into_view_if_needed()
    page.wait_for_timeout(250)
    mob_ov = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
    wsc_m.screenshot(path=f"{OUT}/04-mindmap-mobile-390.png")
    ctx.close()

    browser.close()

httpd.shutdown()

summary = {
    "total_loads": len(results),
    "errors_count": len(errors),
    "errors": errors,
    "wsc_counter_s10": wsc_counter,
    "wsc_brace_count_s10": wsc_brace_count,
    "pan_curves": pan_curves,
    "pan_jump_ok": pan_jump_ok,
    "hc_ld2_vref_popup_ok": vref_ok,
    "hc_ld2_auto_open_ok": ld2_open,
    "mobile_390_page_overflow": mob_ov,
}
with open(f"{OUT}/qa_v52_report.json", "w") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print(json.dumps(summary, ensure_ascii=False, indent=2))
