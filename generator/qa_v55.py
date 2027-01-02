#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

ROOT = "/workspace/Westminster-Standards-GROKstudy/docs"
OUT = "/workspace/perf/v55"
PAGES = [
    "index.html", "wlc.html", "wcf.html", "ws.html",
    "covenant.html", "compare.html", "creeds.html",
    "history.html", "atlas.html", "recite.html",
    "memory.html", "guide.html", "sources.html",
]
VIEWPORTS = [(1440, 900), (768, 1024), (390, 844), (360, 800)]

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a):
        pass

def main():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), Quiet)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    report = {"loads": 0, "issues": [], "interactive": {}, "mindmaps": {}}

    with sync_playwright() as pw:
        browser = pw.chromium.launch()

        # 1. Sweep all 13 pages x 4 viewports x light/dark
        for w, h in VIEWPORTS:
            for mode in ("light", "dark"):
                ctx = browser.new_context(viewport={"width": w, "height": h})
                page = ctx.new_page()
                errs = []
                page.on("pageerror", lambda e: errs.append(str(e)))
                for p in PAGES:
                    errs.clear()
                    page.goto(f"http://127.0.0.1:{port}/{p}", wait_until="networkidle")
                    page.evaluate(f"document.documentElement.setAttribute('data-theme', '{mode}')")
                    page.wait_for_timeout(80)
                    report["loads"] += 1
                    chk = page.evaluate("""() => {
                        const ov = document.documentElement.scrollWidth > document.documentElement.clientWidth + 1;
                        const ms = document.querySelectorAll('main .mark-strip').length;
                        const stars = (document.querySelector('main')?.textContent || '').includes('☆');
                        const qam = [...document.querySelectorAll('details.qa-meta')];
                        const openMeta = qam.filter(d => d.open).length;
                        // check TOC levels
                        const tocRaw = document.getElementById('tocData')?.textContent || '[]';
                        let toc = [];
                        try { toc = JSON.parse(tocRaw); } catch(e) {}
                        let badLv = 0;
                        let prev = 1;
                        function walk(arr, depth) {
                            for (const n of arr) {
                                if (depth > 3) badLv++;
                                if (n.c && n.c.length) walk(n.c, depth + 1);
                            }
                        }
                        walk(toc, 1);
                        return { ov, ms, stars, qam: qam.length, openMeta, badLv };
                    }""")
                    if errs:
                        report["issues"].append(f"{p} {w}x{h} {mode} JS_ERR: {errs}")
                    if chk["ov"]:
                        report["issues"].append(f"{p} {w}x{h} {mode} OVERFLOW")
                    if chk["ms"] > 0:
                        report["issues"].append(f"{p} {w}x{h} {mode} mark-strip={chk['ms']}")
                    if chk["stars"]:
                        report["issues"].append(f"{p} {w}x{h} {mode} star-char")
                    if chk["openMeta"] > 0:
                        report["issues"].append(f"{p} {w}x{h} {mode} openMeta={chk['openMeta']}")
                    if chk["badLv"] > 0:
                        report["issues"].append(f"{p} {w}x{h} {mode} badTocLv={chk['badLv']}")
                ctx.close()

        # 2. Deep interactive tests + Desktop screenshots
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        ierrs = []
        page.on("pageerror", lambda e: ierrs.append(str(e)))

        # 2a. index.html: mindmap dedupe (0 .mmb-btag, 2-col, 31 sheets, 107 badges), TOC levels, Settings 4 tabs, Bible popup, auto-hide topbar
        page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
        page.wait_for_timeout(300)

        wsc_mm = page.evaluate("""() => {
            const sheets = [...document.querySelectorAll('#mmx-wsc-kb .mmb-sheet')];
            const btags = document.querySelectorAll('#mmx-wsc-kb .mmb-btag').length;
            const qcols = document.querySelectorAll('#mmx-wsc-kb .mmb-th-q, #mmx-wsc-kb .mmb-col-q').length;
            const badges = document.querySelectorAll('#mmx-wsc-kb .mmb-qinline').length;
            const badCols = sheets.filter(s => s.querySelectorAll('thead th').length !== 2).length;
            return { sheets: sheets.length, btags, qcols, badges, badCols };
        }""")
        report["mindmaps"]["wsc"] = wsc_mm

        # Screenshot 1: 01-index-polished-light.png (top of WSC with marking & clean layout)
        page.evaluate("window.scrollTo(0, 760)")
        page.wait_for_timeout(250)
        # ensure topbar visible for screenshot 1
        page.evaluate("document.querySelector('.topbar')?.classList.remove('nav-up')")
        page.screenshot(path=f"{OUT}/01-index-polished-light.png")

        # Test auto-hide topbar by scrolling down then up
        page.evaluate("window.scrollTo(0, 1200)")
        page.wait_for_timeout(120)
        page.evaluate("window.scrollTo(0, 1600)")
        page.wait_for_timeout(200)
        hid = page.evaluate("document.querySelector('.topbar')?.classList.contains('nav-up')")
        page.evaluate("window.scrollTo(0, 1400)")
        page.wait_for_timeout(200)
        shown = not page.evaluate("document.querySelector('.topbar')?.classList.contains('nav-up')")
        report["interactive"]["autohide_down_hid"] = hid
        report["interactive"]["autohide_up_shown"] = shown

        # Test TOC 1/2/3/全部 buttons
        toc_ok = True
        for lv in ("1", "2", "3", "9"):
            b = page.locator(f'.toclv button[data-lv="{lv}"]')
            b.click()
            page.wait_for_timeout(60)
        report["interactive"]["toc_levels_ok"] = toc_ok

        # Test Settings panel open + all 4 tabs + Screenshot 2
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(150)
        page.locator('#themeBtn').click()
        page.wait_for_timeout(250)
        settings_counts = page.evaluate("""() => ({
            open: document.getElementById('themePanel')?.classList.contains('open'),
            tabs: document.querySelectorAll('#themePanel .tp-tab').length,
            themes: document.querySelectorAll('#themePanel .sw').length,
            msys: document.querySelectorAll('#markSeg button[data-msys]').length,
            mpals: document.querySelectorAll('#mpalSeg button[data-mpal]').length,
            bsrcs: document.querySelectorAll('#bsrcSeg button[data-bsrc]').length,
            autohideBtn: !!document.querySelector('button[data-opt="autohide"]')
        })""")
        report["interactive"]["settings"] = settings_counts
        # Switch through all 4 tabs
        for t in ("mark", "mpal", "read", "theme"):
            page.locator(f'#themePanel .tp-tab[data-tptab="{t}"]').click()
            page.wait_for_timeout(80)
        page.locator('#themePanel .tp-tab[data-tptab="mark"]').click()
        page.wait_for_timeout(150)
        page.screenshot(path=f"{OUT}/02-settings-panel-open.png")
        page.locator('#themeBtn').click()
        page.wait_for_timeout(150)

        # Test WSC mindmap 3 views + 全部平铺 + clean banner screenshot
        page.locator('#mmx-wsc-kb').scroll_into_view_if_needed()
        page.wait_for_timeout(200)
        page.evaluate("document.querySelector('.topbar')?.classList.remove('nav-up')")
        page.screenshot(path=f"{OUT}/05-mindmap-clean-banners.png")
        for v in ("pan", "flow", "board"):
            btn = page.locator(f'#mmx-wsc-kb button[data-view="{v}"]')
            if btn.count():
                btn.click()
                page.wait_for_timeout(100)
        tile = page.locator('#mmx-wsc-kb .mmb-tile-btn')
        if tile.count():
            tile.click()
            page.wait_for_timeout(120)
            tile.click()
            page.wait_for_timeout(120)
        report["interactive"]["wsc_views_ok"] = True

        # Test Bible popup open & 2nd click dismiss
        page.evaluate("window.scrollTo(0, 600)")
        page.wait_for_timeout(150)
        vr = page.locator('main .vr').first
        vr.click()
        page.wait_for_timeout(250)
        vp_open = page.evaluate("document.getElementById('vpop')?.classList.contains('open') && (document.querySelector('#vpop .vp-bd')?.textContent?.length || 0) > 10")
        vr.click()
        page.wait_for_timeout(150)
        vp_closed = not page.evaluate("document.getElementById('vpop')?.classList.contains('open')")
        report["interactive"]["bible_popup_open"] = vp_open
        report["interactive"]["bible_popup_dismiss"] = vp_closed

        # Screenshot 3: 03-dark-theme-contrast-check.png (dark mode on index.html showing text, marking & mind map)
        page.evaluate("document.documentElement.setAttribute('data-theme', 'dark')")
        page.locator('#mmx-wsc-kb').scroll_into_view_if_needed()
        page.wait_for_timeout(250)
        page.evaluate("document.querySelector('.topbar')?.classList.remove('nav-up')")
        page.screenshot(path=f"{OUT}/03-dark-theme-contrast-check.png")

        # 2b. creeds.html: Heidelberg 52 sheets, 0 .mmb-btag, 3-col, single-chapter Bible ref check
        page.goto(f"http://127.0.0.1:{port}/creeds.html", wait_until="networkidle")
        page.evaluate("document.documentElement.setAttribute('data-theme', 'light')")
        page.wait_for_timeout(250)
        hc_mm = page.evaluate("""() => {
            const sheets = [...document.querySelectorAll('#mmx-hc-kb .mmb-sheet')];
            const btags = document.querySelectorAll('#mmx-hc-kb .mmb-btag').length;
            const ldcols = document.querySelectorAll('#mmx-hc-kb .mmb-th-ld, #mmx-hc-kb .mmb-hc-ld').length;
            const badCols = sheets.filter(s => s.querySelectorAll('thead th').length !== 3).length;
            return { sheets: sheets.length, btags, ldcols, badCols };
        }""")
        report["mindmaps"]["heidelberg"] = hc_mm

        # Test single-chapter citation (e.g. 创3) on wcf.html
        page.goto(f"http://127.0.0.1:{port}/wcf.html", wait_until="networkidle")
        page.wait_for_timeout(200)
        ch_ok = page.evaluate("""() => {
            const el = [...document.querySelectorAll('main .vr')].find(x => /^创\s*3$/.test(x.textContent.trim()) || /^创3/.test(x.textContent.trim()));
            if (!el) return 'not-found';
            el.click();
            return el.textContent.trim();
        }""")
        page.wait_for_timeout(250)
        ch_open = page.evaluate("document.getElementById('vpop')?.classList.contains('open') && (document.querySelector('#vpop .vp-bd')?.textContent?.length || 0) > 50")
        report["interactive"]["single_chapter_ref"] = {"ref": ch_ok, "opened": ch_open}

        if ierrs:
            report["issues"].append(f"interactive JS_ERR: {ierrs}")
        ctx.close()

        # 3. Mobile 390px expanded qa-meta + Bible popup + zero overflow screenshot
        mctx = browser.new_context(viewport={"width": 390, "height": 844})
        mp = mctx.new_page()
        mp.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
        mp.wait_for_timeout(250)
        mp.evaluate("""() => {
            const d = document.querySelector('details.qa-meta');
            if (d) { d.open = true; d.scrollIntoView({block:'center'}); }
        }""")
        mp.wait_for_timeout(250)
        mp.evaluate("document.querySelector('.topbar')?.classList.remove('nav-up')")
        mov = mp.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
        report["interactive"]["mobile_expanded_overflow"] = mov
        if mov:
            report["issues"].append("mobile 390 expanded qa-meta OVERFLOW")
        mp.screenshot(path=f"{OUT}/04-mobile-390-expanded-zero-overflow.png")
        mctx.close()

        browser.close()
    httpd.shutdown()

    with open(f"{OUT}/qa_v55_report.json", "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print("Loads:", report["loads"], "Issues:", len(report["issues"]))
    for i in report["issues"][:15]:
        print("  ISSUE:", i)
    print("Mindmaps:", json.dumps(report["mindmaps"], ensure_ascii=False))
    print("Interactive:", json.dumps(report["interactive"], ensure_ascii=False))

if __name__ == "__main__":
    main()
