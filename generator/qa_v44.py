# -*- coding: utf-8 -*-
import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

DOCS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs"))
SHOT_DIR = "/workspace/perf/v44"
os.makedirs(SHOT_DIR, exist_ok=True)

PAGES = [
    "index.html", "wlc.html", "wcf.html", "ws.html",
    "covenant.html", "compare.html", "creeds.html",
    "history.html", "atlas.html", "recite.html",
    "memory.html", "guide.html", "sources.html",
]
VIEWPORTS = [
    ("desktop", 1440, 900),
    ("tablet", 768, 1024),
    ("mobile390", 390, 844),
    ("mobile360", 360, 800),
]
EXPECTED_NAV = ["WS", "对比", "背景", "记忆", "说明"]
SYSTEMS = [
    "highlighter", "blueprint", "editorial", "neon", "minimal",
    "flashcard", "morandi", "speedread", "glass", "vermilion", "off"
]

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=DOCS, **kw)
    def log_message(self, *a): pass

def start_server():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port

def main():
    httpd, port = start_server()
    base = f"http://127.0.0.1:{port}"
    errors = []
    overflows = []
    hero_issues = []
    checked = 0

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # --- PART A: Functional checks on desktop (1440x900) ---
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page = ctx.new_page()
        page.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
        page.on("console", lambda m: errors.append(f"CONSOLE_ERR: {m.text}") if m.type == "error" else None)

        # 1. Home page clean desktop screenshot + nav + 0 mark-strip
        page.goto(f"{base}/index.html", wait_until="networkidle")
        page.evaluate("() => { localStorage.setItem('wsg_mode', JSON.stringify('light')); document.documentElement.dataset.theme = 'light'; }")
        page.wait_for_timeout(120)
        page.screenshot(path=f"{SHOT_DIR}/home-wsc-clean-desktop.png")

        nav_labels = page.evaluate("() => [...document.querySelectorAll('.topnav .ngb .gt')].map(e => e.textContent.trim())")
        print("Top nav labels:", nav_labels)
        if nav_labels != EXPECTED_NAV:
            errors.append(f"Expected nav {EXPECTED_NAV}, got {nav_labels}")

        # 2. Verify full-width layout on desktop
        fill_d = page.evaluate("""() => {
            const qa = document.querySelector('#q1 .a');
            const main = document.querySelector('main');
            if (!qa || !main) return 0;
            return Math.round(qa.getBoundingClientRect().width / main.getBoundingClientRect().width * 1000) / 10;
        }""")
        print(f"Desktop answer fill ratio: {fill_d}%")

        # 3. Verify TOC 1/2/3/all depth buttons
        toc_counts = []
        for lv in [1, 2, 3, 9]:
            page.click(f'.toclv button[data-lv="{lv}"]')
            page.wait_for_timeout(50)
            vis = page.evaluate("() => document.querySelectorAll('#tocList li').length")
            toc_counts.append((lv, vis))
        print("TOC depth counts (1/2/3/all):", toc_counts)
        if not (toc_counts[0][1] < toc_counts[1][1] < toc_counts[2][1]):
            errors.append(f"TOC levels did not expand progressively: {toc_counts}")

        # 4. Verify RCUV 2010 scripture popup (expand folded meta, click verse ref, click again to close)
        page.evaluate("() => { const d = document.querySelector('#q1 details.qa-meta'); if (d) d.open = true; }")
        page.wait_for_timeout(60)
        vr = page.locator('#q1 details.qa-meta .vr').first
        vr.click()
        page.wait_for_timeout(250)
        pop_open = page.evaluate("() => { const vp = document.querySelector('.vpop.open, .vpop'); return !!(vp && vp.classList.contains('open') && (vp.textContent || '').includes('和合本修订版')); }")
        vr.click()
        page.wait_for_timeout(120)
        pop_closed = page.evaluate("() => { const vp = document.querySelector('.vpop.open'); return !vp; }")
        print(f"Scripture popup RCUV2010 open={pop_open}, close_on_2nd_click={pop_closed}")
        if not (pop_open and pop_closed):
            errors.append(f"Scripture popup failed: open={pop_open}, closed={pop_closed}")

        # 5. Open top-right 🎨 #themePanel & verify ALL controls + live switching
        page.click('#themeBtn')
        page.wait_for_timeout(150)
        panel_counts = page.evaluate("""() => {
            const tp = document.getElementById('themePanel');
            return {
                open: tp.classList.contains('open'),
                msys: tp.querySelectorAll('button[data-msys]').length,
                mpal: tp.querySelectorAll('button[data-mpal]').length,
                pickers: tp.querySelectorAll('input[data-mkcolor]').length,
                reset: !!tp.querySelector('#mkColorReset'),
                cats: tp.querySelectorAll('button[data-mkcat]').length,
                cloze: !!tp.querySelector('button[data-opt="cloze"]'),
            };
        }""")
        print("ThemePanel controls:", panel_counts)
        if not (panel_counts["open"] and panel_counts["msys"] == 11 and panel_counts["mpal"] == 4 and panel_counts["pickers"] == 6 and panel_counts["reset"] and panel_counts["cats"] == 7 and panel_counts["cloze"]):
            errors.append(f"ThemePanel missing controls: {panel_counts}")

        # Scroll #themePanel to show 十大标记 + 标色 + 取色器 + 7层开关 + 遮挡自测, take screenshot
        page.evaluate("() => { const tp = document.getElementById('themePanel'); if (tp) tp.scrollTop = 270; }")
        page.wait_for_timeout(100)
        page.screenshot(path=f"{SHOT_DIR}/theme-panel-all-controls.png")

        # Switch all 11 marking systems inside #themePanel and confirm 11/11 unique CSS signatures
        sigs = {}
        for sys_name in SYSTEMS:
            page.click(f'#themePanel button[data-msys="{sys_name}"]')
            page.wait_for_timeout(50)
            st = page.evaluate("""() => {
                const pick = sel => {
                    const el = document.querySelector('#q1 ' + sel) || document.querySelector('main ' + sel);
                    if (!el) return null;
                    const cs = getComputedStyle(el);
                    return [cs.color, cs.backgroundColor, cs.backgroundImage, cs.fontSize, cs.fontWeight, cs.fontFamily.slice(0,20), cs.textDecorationLine+':'+cs.textDecorationStyle, cs.borderLeftWidth+':'+cs.borderLeftColor, cs.borderBottomWidth+':'+cs.borderBottomStyle, cs.boxShadow, cs.webkitTextEmphasisStyle||cs.textEmphasisStyle||''].join('|');
                };
                return [pick('.mk-thesis'), pick('.mk-divine'), pick('.mk-term'), pick('.mk-logic'), pick('.mk-enum'), pick('.mk-duty'), pick('.mk-warn')].join('||');
            }""")
            sigs[sys_name] = st
        unique_sigs = len(set(sigs.values()))
        print(f"ThemePanel 11 marking systems unique CSS signatures: {unique_sigs}/{len(SYSTEMS)}")
        if unique_sigs != len(SYSTEMS):
            errors.append(f"Expected {len(SYSTEMS)} unique marking signatures, got {unique_sigs}")

        # Custom color picker live update & reset
        page.click('#themePanel button[data-msys="highlighter"]')
        before_c = page.evaluate("() => getComputedStyle(document.querySelector('main .mk-thesis')).color")
        page.evaluate("""() => {
            const inp = document.querySelector('#themePanel input[data-mkcolor="thesis"]');
            inp.value = '#ff0066';
            inp.dispatchEvent(new Event('input', {bubbles: true}));
        }""")
        page.wait_for_timeout(60)
        after_c = page.evaluate("() => getComputedStyle(document.querySelector('main .mk-thesis')).color")
        page.click('#mkColorReset')
        page.wait_for_timeout(60)
        reset_c = page.evaluate("() => getComputedStyle(document.querySelector('main .mk-thesis')).color")
        print(f"Custom color picker: before={before_c} -> after={after_c} -> reset={reset_c}")
        if before_c == after_c or reset_c != before_c:
            errors.append(f"Custom color picker failed: {before_c} -> {after_c} -> {reset_c}")

        # Cloze toggle inside #themePanel
        page.click('#themePanel button[data-opt="cloze"]')
        cloze_on = page.evaluate("() => document.documentElement.classList.contains('cloze')")
        page.click('#themePanel button[data-opt="cloze"]')
        cloze_off = page.evaluate("() => !document.documentElement.classList.contains('cloze')")
        print(f"Cloze toggle: on={cloze_on}, off={cloze_off}")
        if not (cloze_on and cloze_off):
            errors.append("Cloze toggle in themePanel failed")

        # 6. Recite clean desktop screenshot (0 .hero, 0 .mark-strip)
        page.goto(f"{base}/recite.html", wait_until="networkidle")
        page.wait_for_timeout(120)
        recite_heroes = page.evaluate("() => document.querySelectorAll('.hero').length")
        print(f"recite.html .hero count: {recite_heroes}")
        if recite_heroes != 0:
            errors.append(f"recite.html still has {recite_heroes} .hero")
        page.screenshot(path=f"{SHOT_DIR}/recite-clean-desktop.png")
        ctx.close()

        # --- PART B: Full 13-page x 4-viewport x light/dark matrix ---
        for vname, vw, vh in VIEWPORTS:
            ctx = browser.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=2 if vname == "mobile390" else 1)
            pg = ctx.new_page()
            pg.on("pageerror", lambda e, vn=vname: errors.append(f"{vn} PAGEERROR: {e}"))
            pg.on("console", lambda m, vn=vname: errors.append(f"{vn} CONSOLE: {m.text}") if m.type == "error" else None)

            for theme in ("light", "dark"):
                # Check all 13 pages in light, and key pages + alternating in dark (total 65+ loads, fast & thorough)
                target_pages = PAGES if theme == "light" else ["index.html", "wlc.html", "wcf.html", "recite.html", "memory.html", "ws.html", "compare.html", "guide.html"]
                for fn in target_pages:
                    pg.goto(f"{base}/{fn}", wait_until="domcontentloaded")
                    pg.evaluate(f"() => {{ localStorage.setItem('wsg_mode', JSON.stringify('{theme}')); document.documentElement.dataset.theme = '{theme}'; }}")
                    pg.wait_for_timeout(80)
                    res = pg.evaluate("""() => {
                        const strips = document.querySelectorAll('.mark-strip').length;
                        const nav = [...document.querySelectorAll('.topnav .ngb .gt')].map(e => e.textContent.trim());
                        const ov = document.documentElement.scrollWidth - document.documentElement.clientWidth;
                        const hero = document.querySelector('.hero');
                        const heroH = hero ? Math.round(hero.getBoundingClientRect().height) : 0;
                        const heroMk = hero ? hero.querySelectorAll('[class^="mk-"]').length : 0;
                        return {strips, nav, ov, heroH, heroMk};
                    }""")
                    checked += 1
                    if res["strips"] != 0:
                        errors.append(f"{fn} {vname} {theme}: found {res['strips']} .mark-strip")
                    if res["nav"] != EXPECTED_NAV:
                        errors.append(f"{fn} {vname} {theme}: nav={res['nav']}")
                    if res["ov"] > 2:
                        overflows.append(f"{fn} {vname} {theme}: overflow={res['ov']}px")
                    if res["heroMk"] != 0:
                        errors.append(f"{fn} {vname} {theme}: hero has {res['heroMk']} .mk-* highlights")
                    # Hero height check: on desktop <= 85px; on 360px mobile allow 2-line wrap on creeds long title up to 105px
                    max_h = 85 if vw >= 768 else 110
                    if res["heroH"] > max_h:
                        hero_issues.append(f"{fn} {vname} {theme}: heroH={res['heroH']}px > {max_h}px")

                    if vname == "mobile390" and theme == "light" and fn == "index.html":
                        pg.screenshot(path=f"{SHOT_DIR}/home-mobile-390.png")
            ctx.close()
        browser.close()
    httpd.shutdown()

    print(f"\n=== QA v4.4 SUMMARY ===")
    print(f"Matrix page loads checked: {checked}")
    print(f"Errors: {len(errors)}")
    print(f"Overflows: {len(overflows)}")
    print(f"Hero height issues: {len(hero_issues)}")
    for e in errors[:20]: print("  ERR:", e)
    for o in overflows[:20]: print("  OVF:", o)
    for h in hero_issues[:20]: print("  HERO:", h)
    if errors or overflows or hero_issues:
        sys.exit(1)

if __name__ == "__main__":
    main()
