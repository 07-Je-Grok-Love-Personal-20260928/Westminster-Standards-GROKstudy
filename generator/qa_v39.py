# -*- coding: utf-8 -*-
"""v3.9 comprehensive multi-device, multi-theme, closed & expanded Playwright QA."""
import os, sys, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

REPO = "/workspace/Westminster-Standards-GROKstudy"
DOCS = os.path.join(REPO, "docs")
SHOTS = "/workspace/perf/v39"
os.makedirs(SHOTS, exist_ok=True)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DOCS, **kw)
    def log_message(self, *a): pass

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

httpd = ReusableTCPServer(("127.0.0.1", 0), QuietHandler)
PORT = httpd.server_address[1]
t = threading.Thread(target=httpd.serve_forever, daemon=True)
t.start()
BASE = f"http://127.0.0.1:{PORT}"

PAGES = [
    "wsc.html", "wlc.html", "wcf.html", "index.html",
    "covenant.html", "compare.html", "creeds.html",
    "history.html", "atlas.html", "recite.html",
    "memory.html", "guide.html", "sources.html",
]

MATRIX = [
    (1440, 900, "light", "aurora"),
    (768, 1024, "dark", "ocean"),
    (390, 844, "light", "jade"),
    (360, 800, "dark", "parchment"),
]

errors = []
loads = 0

def check_overflow(page, tag):
    ov = page.evaluate("""() => {
        const doc = document.documentElement;
        return {
            overflow: Math.max(0, doc.scrollWidth - doc.clientWidth),
            sw: doc.scrollWidth,
            cw: doc.clientWidth
        };
    }""")
    if ov["overflow"] > 2:
        errors.append(f"OVERFLOW {tag}: {ov}")

with sync_playwright() as p:
    browser = p.chromium.launch()
    # 1. Full 13-page x 4-viewport/theme matrix (52 loads)
    for w, h, mode, pal in MATRIX:
        ctx = browser.new_context(viewport={"width": w, "height": h})
        ctx.add_init_script(f"""
            localStorage.setItem('wsg_mode', JSON.stringify('{mode}'));
            localStorage.setItem('wsg_palette', JSON.stringify('{pal}'));
        """)
        pg = ctx.new_page()
        for fn in PAGES:
            js_errs = []
            pg.on("pageerror", lambda e: js_errs.append(str(e)))
            pg.goto(f"{BASE}/{fn}", wait_until="networkidle")
            pg.wait_for_timeout(120)
            loads += 1
            check_overflow(pg, f"{fn}@{w}x{h}-{mode}-{pal}")
            if js_errs:
                errors.append(f"JSERR {fn}@{w}: {js_errs}")
            # Verify topbar has NO .brand and NO #legendBtn, footer HAS .brand
            chk = pg.evaluate("""() => ({
                topBrand: !!document.querySelector('header.topbar .brand'),
                legendBtn: !!document.querySelector('#legendBtn'),
                footBrand: !!document.querySelector('footer.foot .brand'),
                tpLeg: !!document.querySelector('#themePanel .tp-leg'),
                starInMain: (document.querySelector('main')?.innerText || '').includes('☆'),
                checkInToc: (document.querySelector('#tocList')?.innerText || '').includes('✅'),
                tocVisibleMobile: window.innerWidth <= 900 ? getComputedStyle(document.querySelector('.toc')).transform : 'desktop'
            })""")
            if chk["topBrand"]: errors.append(f"TOP_BRAND {fn}@{w}")
            if chk["legendBtn"]: errors.append(f"LEGEND_BTN {fn}@{w}")
            if not chk["footBrand"]: errors.append(f"NO_FOOT_BRAND {fn}@{w}")
            if not chk["tpLeg"]: errors.append(f"NO_TP_LEG {fn}@{w}")
            if chk["starInMain"]: errors.append(f"STAR_IN_MAIN {fn}@{w}")
            if chk["checkInToc"]: errors.append(f"CHECK_IN_TOC {fn}@{w}")
        ctx.close()

    # 2. Interactive expanded-state tests & screenshots
    # 2a. Desktop 1440 light on wsc.html
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    ctx.add_init_script("""localStorage.setItem('wsg_mode','"light"');localStorage.setItem('wsg_palette','"aurora"');""")
    pg = ctx.new_page()
    pg.goto(f"{BASE}/wsc.html", wait_until="networkidle")
    pg.wait_for_timeout(200)
    # Check first mm-tab is 主题分组 and active
    first_tab = pg.locator(".mm-tab").first.inner_text()
    second_tab = pg.locator(".mm-tab").nth(1).inner_text()
    if first_tab != "主题分组" or second_tab != "一屏图块":
        errors.append(f"WSC_MM_TABS: {first_tab}, {second_tab}")
    pg.screenshot(path=f"{SHOTS}/wsc-desktop-light.png")

    # Open ① WS dropdown & screenshot
    pg.locator(".topnav .ngb").first.click()
    pg.wait_for_timeout(150)
    dd_items = pg.locator(".ndd.open a").all_inner_texts()
    dd_text = " | ".join(dd_items)
    for req in ["1.1", "小要理问答（WSC）", "1.2", "大要理问答(WLC)", "1.3", "信仰告白（WCF）", "1.4", "威斯敏斯特标准(WS)"]:
        if req not in dd_text:
            errors.append(f"MISSING_NAV_ITEM: {req} in {dd_text}")
    pg.screenshot(path=f"{SHOTS}/ws-nav-dropdown.png")
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(100)

    # Open Theme panel + expand 🖊 标注系统 & screenshot
    pg.locator("#themeBtn").click()
    pg.wait_for_timeout(150)
    pg.locator("#themePanel .tp-leg > summary").click()
    pg.wait_for_timeout(150)
    check_overflow(pg, "wsc-theme-legend-open@1440")
    pg.screenshot(path=f"{SHOTS}/theme-legend-panel.png")
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(100)

    # Scroll to Q1, verify qa-meta is closed by default, expand it, click a .vr verse link, verify popup opens & closes on 2nd click
    q1_meta = pg.locator("#q1 details.qa-meta")
    if q1_meta.get_attribute("open") is not None:
        errors.append("Q1_META_OPEN_BY_DEFAULT")
    q1_meta.locator("summary").click()
    pg.wait_for_timeout(150)
    vr = q1_meta.locator(".vr").first
    vr.click()
    pg.wait_for_timeout(300)
    vp_open = pg.evaluate("() => { const p = document.querySelector('#vpop, .vpop'); return p ? (p.classList.contains('open') && p.innerText.length > 10) : false; }")
    if not vp_open:
        errors.append("VERSE_POPUP_DID_NOT_OPEN_INSIDE_QA_META")
    vr.click()
    pg.wait_for_timeout(150)
    vp_closed = pg.evaluate("() => { const p = document.querySelector('#vpop, .vpop'); return p ? !p.classList.contains('open') : true; }")
    if not vp_closed:
        errors.append("VERSE_POPUP_DID_NOT_CLOSE_ON_SECOND_CLICK")
    check_overflow(pg, "wsc-q1-expanded@1440")
    ctx.close()

    # 2b. Mobile 390x844 on wsc.html: expand Q1 qa-meta + open verse popup + test TOC toggle + check fab vertical & icon-only
    ctx = browser.new_context(viewport={"width": 390, "height": 844})
    ctx.add_init_script("""localStorage.setItem('wsg_mode','"light"');localStorage.setItem('wsg_palette','"aurora"');""")
    pg = ctx.new_page()
    pg.goto(f"{BASE}/wsc.html", wait_until="networkidle")
    pg.wait_for_timeout(200)
    # Test mobile TOC open & dismiss
    pg.locator("#tocBtn").click()
    pg.wait_for_timeout(150)
    toc_open = pg.evaluate("() => document.body.classList.contains('toc-open')")
    if not toc_open: errors.append("MOBILE_TOC_NOT_OPEN")
    pg.locator("#tocClose").click()
    pg.wait_for_timeout(150)
    if pg.evaluate("() => document.body.classList.contains('toc-open')"):
        errors.append("MOBILE_TOC_DID_NOT_CLOSE")
    # Check FAB vertical column and icon-only TOC button
    fab_chk = pg.evaluate("""() => {
        const items = document.querySelector('.fab-items');
        const tocB = document.querySelector('.fab-b[data-act="toc"]');
        return {
            dir: getComputedStyle(items).flexDirection,
            tocText: tocB ? tocB.innerText.trim() : ''
        };
    }""")
    if fab_chk["dir"] != "column" or "目录" in fab_chk["tocText"]:
        errors.append(f"FAB_CHECK_FAIL: {fab_chk}")
    # Expand Q1 qa-meta and open verse popup on mobile 390
    pg.locator("#q1").scroll_into_view_if_needed()
    pg.wait_for_timeout(150)
    pg.locator("#q1 details.qa-meta > summary").click()
    pg.wait_for_timeout(150)
    pg.locator("#q1 details.qa-meta .vr").first.click()
    pg.wait_for_timeout(300)
    check_overflow(pg, "wsc-q1-expanded-verse@390")
    pg.screenshot(path=f"{SHOTS}/wsc-expanded-mobile-390.png")
    ctx.close()

    # 2c. Verify wcf.html & wlc.html expanded qa-meta & index.html bottom text
    ctx = browser.new_context(viewport={"width": 390, "height": 844})
    pg = ctx.new_page()
    for fn in ["wlc.html", "wcf.html"]:
        pg.goto(f"{BASE}/{fn}", wait_until="networkidle")
        pg.wait_for_timeout(150)
        d0 = pg.locator("details.qa-meta").first
        if d0.get_attribute("open") is not None:
            errors.append(f"{fn}_QA_META_OPEN_BY_DEFAULT")
        d0.locator("summary").click()
        pg.wait_for_timeout(150)
        check_overflow(pg, f"{fn}-expanded@390")
    pg.goto(f"{BASE}/index.html", wait_until="networkidle")
    pg.wait_for_timeout(150)
    bm = pg.locator(".page-bottom-meta").inner_text()
    if "威斯敏斯特标准（Westminster Standards）是17世纪英国威斯敏斯特会议制定的改革宗信仰体系" not in bm:
        errors.append("INDEX_BOTTOM_TEXT_MISSING")
    ctx.close()

    browser.close()

httpd.shutdown()
print(json.dumps({"loads": loads, "errors": errors}, ensure_ascii=False, indent=2))
sys.exit(1 if errors else 0)
