import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

DOCS = "/workspace/Westminster-Standards-GROKstudy/docs"
SHOTS = "/workspace/perf/v38"
os.makedirs(SHOTS, exist_ok=True)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DOCS, **kwargs)
    def log_message(self, format, *args):
        pass

httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
port = httpd.server_address[1]
t = threading.Thread(target=httpd.serve_forever, daemon=True)
t.start()
BASE = f"http://127.0.0.1:{port}"

PAGES = [
    "index.html", "wcf.html", "wlc.html", "wsc.html",
    "covenant.html", "compare.html", "creeds.html",
    "history.html", "atlas.html", "recite.html",
    "memory.html", "guide.html", "sources.html"
]

errors = []
overflows = []
checks = []

with sync_playwright() as p:
    browser = p.chromium.launch()
    # 1. Multi-device sweep across all 13 pages (1440 light, 390 dark, 360 light, 768 dark)
    matrix = [
        (1440, 900, "light", "aurora"),
        (390, 844, "dark", "aurora"),
        (360, 800, "light", "nord"),
        (768, 1024, "dark", "parchment"),
    ]
    for w, h, theme, pal in matrix:
        ctx = browser.new_context(viewport={"width": w, "height": h})
        page = ctx.new_page()
        page_errs = []
        page.on("pageerror", lambda e: page_errs.append(str(e)))
        for fn in PAGES:
            page_errs.clear()
            page.goto(f"{BASE}/{fn}", wait_until="domcontentloaded")
            page.evaluate(f"document.documentElement.dataset.theme='{theme}'; document.documentElement.dataset.palette='{pal}';")
            page.wait_for_timeout(120)
            ov = page.evaluate("() => Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)")
            if ov > 1:
                overflows.append((fn, w, theme, pal, ov))
            if page_errs:
                errors.append((fn, w, theme, page_errs[:]))
            # Check bottom-only legend placement on 1440 light pass
            if w == 1440 and theme == "light":
                bad_lg = page.evaluate("() => [...document.querySelectorAll('.legend')].filter(el => !el.closest('.srcnotes')).length")
                if bad_lg > 0:
                    errors.append((fn, w, theme, [f"inline .legend outside .srcnotes: {bad_lg}"]))
        ctx.close()

    # 2. Interactive QA + Screenshots: dropdown nav, TOC level bar, RCUV 2010 verse popover open & click-again close
    # Desktop 1440x900
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()

    # 2a. Homepage desktop light + open dropdown nav
    page.goto(f"{BASE}/index.html", wait_until="networkidle")
    page.evaluate("document.documentElement.dataset.theme='light'; document.documentElement.dataset.palette='aurora';")
    page.wait_for_timeout(200)
    page.screenshot(path=f"{SHOTS}/index-desktop-light.png", full_page=False)

    # Test grouped dropdown nav stays inside viewport
    page.click(".topnav .ng:nth-child(2) .ngb")
    page.wait_for_timeout(150)
    dd_box = page.evaluate("() => { const m=document.querySelector('.ndd.open'); if(!m) return null; const r=m.getBoundingClientRect(); return {left:r.left, right:r.right, vw:document.documentElement.clientWidth, visible:r.width>0&&r.height>0}; }")
    checks.append(("desktop_nav_dropdown", dd_box))
    page.screenshot(path=f"{SHOTS}/nav-dropdown-desktop.png", full_page=False)
    page.keyboard.press("Escape")

    # Test TOC level bar (1级 -> 全部)
    page.click(".toclv button[data-lv='1']")
    page.wait_for_timeout(100)
    l1_state = page.evaluate("() => document.querySelector('.toc').classList.contains('l1-only')")
    page.click(".toclv button[data-lv='9']")
    page.wait_for_timeout(100)
    all_state = page.evaluate("() => !document.querySelector('.toc').classList.contains('l1-only')")
    checks.append(("toc_level_bar", {"l1": l1_state, "all": all_state}))

    # 2b. Covenant page desktop dark + RCUV 2010 verse popover open & click-again-to-close
    page.goto(f"{BASE}/covenant.html", wait_until="networkidle")
    page.evaluate("document.documentElement.dataset.theme='dark'; document.documentElement.dataset.palette='aurora';")
    page.wait_for_timeout(250)
    vr = page.locator(".vr").first
    vr.scroll_into_view_if_needed()
    vr.click()
    page.wait_for_timeout(350)
    vpop_open = page.evaluate("() => { const p=document.getElementById('vpop'); return p ? {open:p.classList.contains('open'), title:p.querySelector('#vpopT')?.textContent, tr:p.querySelector('.vp-tr')?.textContent, text:(p.querySelector('.vp-bd')?.textContent||'').slice(0,60)} : null; }")
    page.screenshot(path=f"{SHOTS}/covenant-vpop-desktop-dark.png", full_page=False)
    # Click SAME .vr again -> must close!
    vr.click()
    page.wait_for_timeout(150)
    vpop_closed = page.evaluate("() => { const p=document.getElementById('vpop'); return p ? !p.classList.contains('open') : true; }")
    checks.append(("verse_popover_toggle", {"open": vpop_open, "closed_on_second_click": vpop_closed}))
    ctx.close()

    # 2c. Mobile 390x844 light & dark screenshots (index + dropdown + wcf + covenant)
    ctx_m = browser.new_context(viewport={"width": 390, "height": 844})
    pm = ctx_m.new_page()
    pm.goto(f"{BASE}/index.html", wait_until="networkidle")
    pm.evaluate("document.documentElement.dataset.theme='light'; document.documentElement.dataset.palette='aurora';")
    pm.wait_for_timeout(200)
    pm.screenshot(path=f"{SHOTS}/index-mobile-390-light.png", full_page=False)

    # Mobile dropdown nav check (no overflow!)
    pm.click(".topnav .ng:nth-child(5) .ngb")
    pm.wait_for_timeout(150)
    m_dd = pm.evaluate("() => { const m=document.querySelector('.ndd.open'); if(!m) return null; const r=m.getBoundingClientRect(); return {left:r.left, right:r.right, vw:document.documentElement.clientWidth, ov:Math.max(0,document.documentElement.scrollWidth-document.documentElement.clientWidth)}; }")
    checks.append(("mobile_nav_dropdown_390", m_dd))
    pm.keyboard.press("Escape")

    # Mobile WCF verse popover check
    pm.goto(f"{BASE}/wcf.html", wait_until="networkidle")
    pm.evaluate("document.documentElement.dataset.theme='dark'; document.documentElement.dataset.palette='royal';")
    pm.wait_for_timeout(200)
    mvr = pm.locator(".vr").first
    mvr.scroll_into_view_if_needed()
    mvr.click()
    pm.wait_for_timeout(350)
    pm.screenshot(path=f"{SHOTS}/wcf-vpop-mobile-390-dark.png", full_page=False)
    m_vpop = pm.evaluate("() => { const p=document.getElementById('vpop'); return p ? {open:p.classList.contains('open'), tr:p.querySelector('.vp-tr')?.textContent} : null; }")
    mvr.click()
    pm.wait_for_timeout(150)
    m_vpop_closed = pm.evaluate("() => !document.getElementById('vpop')?.classList.contains('open')")
    checks.append(("mobile_wcf_vpop", {"open": m_vpop, "closed_on_second_click": m_vpop_closed}))
    ctx_m.close()

    browser.close()

httpd.shutdown()
print("=== QA SUMMARY ===")
print(f"Total page loads checked: {len(PAGES)*len(matrix)} (13 pages x 4 device/theme/palette combos)")
print(f"Errors: {len(errors)}", errors[:5])
print(f"Overflows (>1px): {len(overflows)}", overflows[:10])
for name, res in checks:
    print(f"CHECK {name}: {res}")
sys.exit(1 if (errors or overflows) else 0)
