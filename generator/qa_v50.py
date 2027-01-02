# -*- coding: utf-8 -*-
"""v5.0 comprehensive Playwright QA + scroll smoothness benchmark + 5 screenshots."""
import os, sys, json, time, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO, "docs")
OUT = "/workspace/perf/v50"
os.makedirs(OUT, exist_ok=True)

PAGES = [
    "index.html", "wlc.html", "wcf.html", "ws.html",
    "covenant.html", "compare.html", "creeds.html",
    "history.html", "atlas.html", "recite.html", "memory.html",
    "guide.html", "sources.html"
]

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DOCS, **kw)
    def log_message(self, *a):
        pass

def start_server():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port

def main():
    httpd, port = start_server()
    base = f"http://127.0.0.1:{port}"
    report = {
        "errors": [],
        "default_theme": {},
        "themes_16": {},
        "msys_13": {},
        "mpal_12": {},
        "custom_pickers": {},
        "reading_aids": {},
        "scripture_popups": {},
        "short_screen_360x620": {},
        "toc_levels": {},
        "scroll_bench_390": {},
        "matrix": {"loads": 0, "overflows": [], "js_errors": [], "width_ratios": {}},
    }

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ---------- Desktop 1440x900 deep feature verification ----------
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.on("pageerror", lambda e: report["errors"].append(f"desktop pageerror: {e}"))

        page.goto(f"{base}/index.html", wait_until="networkidle")
        page.evaluate("localStorage.clear()")
        page.reload(wait_until="networkidle")
        page.wait_for_timeout(300)

        # 1. Default theme check (must be dawn + light)
        dt = page.evaluate("""() => ({
            theme: document.documentElement.dataset.theme,
            palette: document.documentElement.dataset.palette,
            msys: document.documentElement.dataset.msys,
            mpal: document.documentElement.dataset.mpal,
            title: document.title,
            h1: document.querySelector('h1')?.textContent?.trim() || '',
            fabOpacity: getComputedStyle(document.querySelector('.fab-main')).opacity,
            fabW: document.querySelector('.fab-main').getBoundingClientRect().width,
        })""")
        report["default_theme"] = dt
        assert dt["theme"] == "light" and dt["palette"] == "dawn", f"Expected light/dawn default, got {dt}"

        # Screenshot 1: Default 晨曦米白 desktop homepage + subtle two-dot FAB
        page.screenshot(path=f"{OUT}/01-home-dawn-desktop.png")

        # 2. TOC 1级 -> 2级 -> 3级 -> 全部 check
        toc_counts = {}
        for lv in ["1", "2", "3", "9"]:
            page.click(f'.toclv button[data-lv="{lv}"]')
            page.wait_for_timeout(120)
            cnt = page.evaluate("() => [...document.querySelectorAll('#tocList li')].filter(li => li.offsetParent !== null).length")
            toc_counts[lv] = cnt
        report["toc_levels"] = toc_counts
        assert toc_counts["3"] > toc_counts["2"] > toc_counts["1"], f"TOC 3-level expand failed: {toc_counts}"

        # 3. Open unified top-right settings panel & test all 16 themes
        page.click("#themeBtn")
        page.wait_for_timeout(200)
        page.screenshot(path=f"{OUT}/02-settings-16themes.png")

        pal_btns = page.locator("#themePanel .sw")
        pal_n = pal_btns.count()
        pal_sigs = set()
        for i in range(pal_n):
            b = pal_btns.nth(i)
            pk = b.get_attribute("data-pal")
            b.click()
            sig = page.evaluate("""() => {
                const cs = getComputedStyle(document.documentElement);
                return cs.getPropertyValue('--a1').trim() + '|' + cs.getPropertyValue('--base').trim();
            }""")
            pal_sigs.add((pk, sig))
        report["themes_16"] = {"count": pal_n, "unique_palettes": len(pal_sigs)}
        assert pal_n == 16, f"Expected 16 themes, got {pal_n}"
        # Switch back to dawn
        page.click('#themePanel .sw[data-pal="dawn"]')

        # 4. Tab 2: Test all 12 Marking Systems + off (13/13 unique computed styles)
        page.click('.tp-tab[data-tptab="mark"]')
        page.wait_for_timeout(150)
        sys_btns = page.locator("#markSeg button[data-msys]")
        sys_n = sys_btns.count()
        sys_sigs = {}
        for i in range(sys_n):
            b = sys_btns.nth(i)
            sk = b.get_attribute("data-msys")
            b.click()
            page.wait_for_timeout(50)
            sig = page.evaluate("""() => {
                const grab = sel => {
                    const el = document.querySelector('main ' + sel);
                    if (!el) return '';
                    const c = getComputedStyle(el);
                    return [c.color, c.backgroundColor, c.backgroundImage, c.fontSize, c.fontWeight, c.fontFamily.slice(0,12), c.borderLeftWidth, c.borderTopWidth, c.borderBottomStyle, c.textDecorationLine, c.textDecorationStyle, c.boxShadow].join('|');
                };
                return grab('.mk-thesis') + '||' + grab('.mk-divine') + '||' + grab('.mk-term') + '||' + grab('.mk-enum');
            }""")
            sys_sigs[sk] = sig
        uniq_sys = len(set(sys_sigs.values()))
        report["msys_13"] = {"count": sys_n, "unique_computed": uniq_sys}
        assert sys_n == 13 and uniq_sys == 13, f"Expected 13/13 unique marking systems, got {sys_n}/{uniq_sys}"
        page.click('#markSeg button[data-msys="highlighter"]')

        # Screenshot 3: Tab 3 (12 Marking Palettes + custom color pickers)
        page.click('.tp-tab[data-tptab="mpal"]')
        page.wait_for_timeout(150)
        page.screenshot(path=f"{OUT}/03-settings-12systems-palettes.png")

        mp_btns = page.locator("#mpalSeg button[data-mpal]")
        mp_n = mp_btns.count()
        mp_sigs = set()
        for i in range(mp_n):
            b = mp_btns.nth(i)
            b.click()
            sig = page.evaluate("() => getComputedStyle(document.documentElement).getPropertyValue('--mt-bg').trim() + '|' + getComputedStyle(document.documentElement).getPropertyValue('--mc-ink').trim() + '|' + getComputedStyle(document.documentElement).getPropertyValue('--ml-ink').trim()")
            mp_sigs.add(sig)
        report["mpal_12"] = {"count": mp_n, "unique_computed": len(mp_sigs)}
        assert mp_n == 12 and len(mp_sigs) == 12, f"Expected 12 marking palettes, got {mp_n} ({len(mp_sigs)} unique)"
        page.click('#mpalSeg button[data-mpal="fresh"]')

        # Test custom color picker + reset
        page.eval_on_selector('#mkPickers input[data-mkcolor="thesis"]', 'el => { el.value = "#ff0066"; el.dispatchEvent(new Event("input", {bubbles:true})); }')
        has_custom = page.evaluate("() => document.documentElement.getAttribute('data-mk-c-thesis') === '1'")
        page.click("#mkColorReset")
        reset_ok = page.evaluate("() => !document.documentElement.hasAttribute('data-mk-c-thesis')")
        report["custom_pickers"] = {"set_ok": has_custom, "reset_ok": reset_ok}
        assert has_custom and reset_ok

        # 5. Tab 4: Reading Aids + 6 Bible Sources
        page.click('.tp-tab[data-tptab="read"]')
        page.wait_for_timeout(150)
        bsrc_n = page.locator("#bsrcSeg button[data-bsrc]").count()
        page.click("#fsInc")
        page.click("#fsInc")
        fs_after = page.evaluate("() => getComputedStyle(document.documentElement).getPropertyValue('--fs').trim()")
        page.click("#fsRst")
        page.click('#ffSeg button[data-font="serif"]')
        ff_serif = page.evaluate("() => document.documentElement.dataset.font")
        page.click('#ffSeg button[data-font="sans"]')
        page.click("#expandAllMeta")
        open_meta = page.evaluate("() => document.querySelectorAll('main details.qa-meta[open]').length")
        page.click("#collapseAllMeta")
        closed_meta = page.evaluate("() => document.querySelectorAll('main details.qa-meta[open]').length")
        report["reading_aids"] = {
            "bible_sources": bsrc_n, "fs_inc": fs_after, "font_serif": ff_serif,
            "expand_all_meta": open_meta, "collapse_all_meta": closed_meta
        }
        assert bsrc_n == 6 and fs_after == "18px" and ff_serif == "serif" and open_meta >= 5 and closed_meta == 0, f"reading_aids failed: {report['reading_aids']}"
        page.click("#themeClose")

        # 6. Scripture Popups: single-verse, single-chapter (创3), multi-chapter (创1–3), source switching, click-again-to-close
        # 6a. Single-verse on index.html (expand Q1 qa-meta)
        page.locator("main details.qa-meta").first.locator("summary").click()
        page.wait_for_timeout(150)
        first_vr = page.locator("main details.qa-meta .vr").first
        first_vr.click()
        page.wait_for_timeout(250)
        sv_text = page.locator("#vpop .vp-bd").inner_text()
        sv_open = page.locator("#vpop.open").count() == 1
        # Click same ref again -> must close!
        first_vr.click()
        page.wait_for_timeout(150)
        sv_closed = page.locator("#vpop.open").count() == 0

        # 6b. Single-chapter & multi-chapter on ws.html
        page.goto(f"{base}/ws.html", wait_until="networkidle")
        page.wait_for_timeout(200)
        # Click single-chapter ref: 创3 (GEN.3)
        ch_vr = page.locator('.vr[data-v="GEN.3"]').first
        ch_vr.scroll_into_view_if_needed()
        ch_vr.click()
        page.wait_for_timeout(300)
        ch_verses = page.locator("#vpop .vp-v").count()
        ch_title = page.locator("#vpopT").inner_text()
        # Switch Bible source to CUV 1919 local right inside popover!
        page.select_option("#vpop .vp-src", "cuv_local")
        page.wait_for_timeout(250)
        cuv_badge = page.locator("#vpop .vp-badge").inner_text()
        cuv_verses = page.locator("#vpop .vp-v").count()
        # Switch back to RCUV 2010
        page.select_option("#vpop .vp-src", "rcuv_local")
        page.wait_for_timeout(200)
        ch_vr.click()  # close
        page.wait_for_timeout(150)

        # Click multi-chapter ref: 创1–3 (GEN.1-3)
        mch_vr = page.locator('.vr[data-v="GEN.1-3"]').first
        mch_vr.scroll_into_view_if_needed()
        mch_vr.click()
        page.wait_for_timeout(300)
        mch_tabs = page.locator("#vpop .vp-tab").count()
        # Switch to chapter 2 tab
        page.locator('#vpop .vp-tab[data-ch="2"]').click()
        page.wait_for_timeout(200)
        mch_ch2_v1 = page.locator("#vpop .vp-v").first.inner_text()
        # Screenshot 4: Multi-chapter scripture popup + source switcher
        page.screenshot(path=f"{OUT}/04-chapter-popup-sources.png")
        mch_vr.click()

        report["scripture_popups"] = {
            "single_verse_open": sv_open, "single_verse_len": len(sv_text), "single_verse_click_again_closed": sv_closed,
            "single_chapter_title": ch_title, "single_chapter_rcuv_verses": ch_verses,
            "single_chapter_cuv_verses": cuv_verses, "cuv_badge": cuv_badge,
            "multi_chapter_tabs": mch_tabs, "multi_chapter_ch2_sample": mch_ch2_v1[:40],
        }
        assert sv_open and sv_closed and len(sv_text) > 10
        assert ch_verses >= 20 and cuv_verses >= 20
        assert mch_tabs == 3 and "2:1" in mch_ch2_v1
        ctx.close()

        # ---------- Short-screen 360x620 Settings Panel overflow check ----------
        ctx_short = browser.new_context(viewport={"width": 360, "height": 620})
        ps = ctx_short.new_page()
        ps.goto(f"{base}/index.html", wait_until="networkidle")
        ps.click("#themeBtn")
        ps.wait_for_timeout(150)
        short_ok = True
        short_tabs = {}
        for tk in ["theme", "mark", "mpal", "read"]:
            ps.click(f'.tp-tab[data-tptab="{tk}"]')
            ps.wait_for_timeout(100)
            box = ps.evaluate("""() => {
                const r = document.querySelector('#themePanel').getBoundingClientRect();
                return { left: r.left, right: r.right, top: r.top, bottom: r.bottom, vw: window.innerWidth, vh: window.innerHeight };
            }""")
            ok = box["left"] >= 0 and box["right"] <= box["vw"] + 1 and box["bottom"] <= box["vh"] + 1
            short_tabs[tk] = {"ok": ok, "box": box}
            if not ok:
                short_ok = False
        report["short_screen_360x620"] = {"all_ok": short_ok, "tabs": short_tabs}
        assert short_ok, f"Settings panel overflowed 360x620: {short_tabs}"
        ctx_short.close()

        # ---------- Mobile 390x844 Scroll Smoothness Benchmark + Screenshot 5 ----------
        ctx_mob = browser.new_context(viewport={"width": 390, "height": 844})
        pm = ctx_mob.new_page()
        pm.goto(f"{base}/index.html", wait_until="networkidle")
        pm.wait_for_timeout(250)
        pm.screenshot(path=f"{OUT}/05-mobile-390-smooth.png")

        # Benchmark scrolling on massive wlc.html (196 Qs)
        pm.goto(f"{base}/wlc.html", wait_until="networkidle")
        pm.wait_for_timeout(300)
        bench = pm.evaluate("""() => new Promise(res => {
            const deltas = [];
            let last = performance.now(), step = 0;
            function tick(now) {
                if (step > 0) deltas.push(now - last);
                last = now;
                window.scrollBy(0, 260);
                step++;
                if (step < 32) requestAnimationFrame(tick);
                else {
                    deltas.sort((a,b)=>a-b);
                    const avg = deltas.reduce((s,x)=>s+x,0)/deltas.length;
                    const p95 = deltas[Math.min(deltas.length-1, Math.floor(deltas.length*0.95))];
                    res({ frames: deltas.length, avg_ms: +avg.toFixed(2), p95_ms: +p95.toFixed(2) });
                }
            }
            requestAnimationFrame(tick);
        })""")
        report["scroll_bench_390"] = bench
        ctx_mob.close()

        # ---------- Multi-viewport Matrix across ALL 13 pages (1440, 768, 390, 360 × light/dark) ----------
        viewports = [(1440, 900), (768, 1024), (390, 844), (360, 800)]
        for vw, vh in viewports:
            for mode in ("light", "dark"):
                c = browser.new_context(viewport={"width": vw, "height": vh})
                pg = c.new_page()
                pg.on("pageerror", lambda e, vw=vw, mode=mode: report["matrix"]["js_errors"].append(f"{vw}-{mode}: {e}"))
                # Test all 13 pages on 1440/390 light, and core 5 pages on other combos -> 52+ loads
                targets = PAGES if (vw in (1440, 390) and mode == "light") else ["index.html", "wlc.html", "wcf.html", "ws.html", "creeds.html", "recite.html"]
                for fn in targets:
                    pg.goto(f"{base}/{fn}", wait_until="domcontentloaded")
                    pg.evaluate(f"() => {{ localStorage.setItem('wsg_mode', '\"{mode}\"'); document.documentElement.dataset.theme = '{mode}'; }}")
                    pg.wait_for_timeout(120)
                    # Expand first qa-meta / discuss if present to check expanded layout
                    pg.evaluate("() => { const d = document.querySelector('main details.qa-meta, main details.discuss'); if (d) d.open = true; }")
                    pg.wait_for_timeout(60)
                    res = pg.evaluate("""() => {
                        const ov = document.documentElement.scrollWidth - document.documentElement.clientWidth;
                        const qa = document.querySelector('.qa .a') || document.querySelector('.sec p') || document.querySelector('main p');
                        const wrap = document.querySelector('main .wrap');
                        const ratio = (qa && wrap) ? +(qa.getBoundingClientRect().width / wrap.getBoundingClientRect().width).toFixed(3) : 1;
                        return { ov, ratio };
                    }""")
                    report["matrix"]["loads"] += 1
                    if res["ov"] > 2:
                        report["matrix"]["overflows"].append(f"{fn}@{vw}x{vh}-{mode}: ov={res['ov']}")
                    if mode == "light" and fn == "index.html" and vw in (1440, 390):
                        report["matrix"]["width_ratios"][f"{vw}"] = res["ratio"]
                c.close()

        browser.close()
    httpd.shutdown()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["errors"] or report["matrix"]["js_errors"] or report["matrix"]["overflows"]:
        sys.exit(1)

if __name__ == "__main__":
    main()
