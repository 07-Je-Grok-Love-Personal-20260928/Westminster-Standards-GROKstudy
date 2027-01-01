# -*- coding: utf-8 -*-
"""v4.0 comprehensive Playwright QA across all 13 pages, 4 viewports, light/dark,
TOC 1/2/3/all expansion, 4 marking modes + cloze, horizontal full-width check, and screenshots."""
import os, sys, json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

os.makedirs("/workspace/perf/v40", exist_ok=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory="docs", **kw)
    def log_message(self, *a): pass

srv = socketserver.TCPServer(("127.0.0.1", 0), Quiet)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{port}"

PAGES = [
    "index.html", "wlc.html", "wcf.html", "ws.html",
    "covenant.html", "compare.html", "creeds.html",
    "history.html", "atlas.html", "recite.html",
    "memory.html", "guide.html", "sources.html"
]

errors = []
overflows = []
width_issues = []
toc_results = {}

with sync_playwright() as p:
    browser = p.chromium.launch()

    # 1. Verify wsc.html#q4 redirect -> index.html#q4
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    pg.goto(f"{BASE}/wsc.html#q4", wait_until="networkidle")
    pg.wait_for_timeout(200)
    assert pg.url.endswith("/index.html#q4"), f"Redirect failed: {pg.url}"
    print("[PASS] wsc.html#q4 redirected to", pg.url)

    # 2. Verify TOC 1级 -> 2级 -> 3级 -> 全部 on index.html, wlc.html, wcf.html, ws.html
    for fn in ["index.html", "wlc.html", "wcf.html", "ws.html"]:
        pg.goto(f"{BASE}/{fn}", wait_until="networkidle")
        pg.wait_for_timeout(200)
        counts = {}
        for lv in ["1", "2", "3", "9"]:
            pg.click(f'.toclv button[data-lv="{lv}"]')
            pg.wait_for_timeout(80)
            n = pg.locator("#tocList li").count()
            pressed = pg.locator(f'.toclv button[data-lv="{lv}"]').get_attribute("aria-pressed")
            assert pressed == "true", f"{fn} lv={lv} aria-pressed={pressed}"
            counts[lv] = n
        assert counts["2"] > counts["1"], f"{fn} 2级 did not expand: {counts}"
        assert counts["3"] > counts["2"], f"{fn} 3级 did not expand: {counts}"
        toc_results[fn] = counts
        print(f"[PASS] TOC expand {fn:11s}: 1级={counts['1']} -> 2级={counts['2']} -> 3级={counts['3']} -> 全部={counts['9']}")

    # Save screenshot of TOC level-3 expanded on index.html (1.1 WSC)
    pg.goto(f"{BASE}/index.html", wait_until="networkidle")
    pg.wait_for_timeout(250)
    pg.click('.toclv button[data-lv="3"]')
    pg.wait_for_timeout(150)
    pg.screenshot(path="/workspace/perf/v40/toc-level3-expanded.png")

    # Scroll to Q1-Q4 on index.html for full-width desktop screenshot
    pg.locator("#q1").scroll_into_view_if_needed()
    pg.wait_for_timeout(200)
    pg.screenshot(path="/workspace/perf/v40/home-wsc-desktop-fullwidth.png")

    # 3. Verify all 4 marking modes (full, logic, memory, off) + cloze on index.html
    mode_styles = {}
    for m in ["full", "logic", "memory", "off"]:
        pg.click(f'.mark-strip button[data-mark="{m}"]')
        pg.wait_for_timeout(100)
        dm = pg.evaluate("document.documentElement.dataset.mark")
        assert dm == m, f"data-mark mismatch: {dm} != {m}"
        st = pg.evaluate("""() => {
          const core = document.querySelector('#q1 .mk-core');
          const term = document.querySelector('#q1 .mk-term');
          const logic = document.querySelector('#q1 .mk-logic');
          const ans = document.querySelector('#q1 .ansbody');
          return {
            coreBg: core ? getComputedStyle(core).backgroundImage : null,
            termBg: term ? getComputedStyle(term).backgroundColor : null,
            logicBorder: logic ? getComputedStyle(logic).borderBottomWidth : null,
            ansColor: ans ? getComputedStyle(ans).color : null,
          };
        }""")
        mode_styles[m] = st
    assert mode_styles["full"]["coreBg"] != "none", f"full mode missing core highlight: {mode_styles}"
    assert mode_styles["off"]["coreBg"] == "none", f"off mode still has core highlight: {mode_styles}"
    assert mode_styles["full"]["ansColor"] == mode_styles["off"]["ansColor"], "Default full mode must NOT dim non-marked text!"
    print("[PASS] 4 marking modes verified (full/logic/memory/off), 0 text dimming in full mode")

    # Test cloze mode + tap-to-reveal
    pg.click('.mark-strip button[data-mark="full"]')
    pg.locator('.mark-strip').scroll_into_view_if_needed()
    pg.evaluate("window.scrollTo(0, 0)")
    pg.click('.mark-strip button[data-opt="cloze"]')
    pg.wait_for_timeout(100)
    assert pg.evaluate("document.documentElement.classList.contains('cloze')")
    pg.locator('#q1').scroll_into_view_if_needed()
    pg.click('#q1 .mk-term >> nth=0')
    pg.wait_for_timeout(80)
    assert pg.evaluate("document.querySelector('#q1 .mk-term').classList.contains('rev')")
    pg.click('.mark-strip button[data-opt="cloze"]')
    pg.wait_for_timeout(80)
    print("[PASS] Cloze self-test + tap-to-reveal verified")

    # Capture marking mode comparison screenshot (logic mode on Q1-Q4)
    pg.evaluate("window.scrollTo(0, 0)")
    pg.click('.mark-strip button[data-mark="logic"]')
    pg.wait_for_timeout(120)
    pg.locator("#q1").scroll_into_view_if_needed()
    pg.wait_for_timeout(120)
    pg.screenshot(path="/workspace/perf/v40/marking-modes-compare.png")
    pg.click('.mark-strip button[data-mark="full"]')
    pg.wait_for_timeout(80)

    # 4. Verify expanded qa-meta + clickable RCUV 2010 scripture popup on index.html
    pg.click('#q1 details.qa-meta > summary')
    pg.wait_for_timeout(120)
    pg.click('#q1 .vr >> nth=0')
    pg.wait_for_timeout(300)
    vpop_txt = pg.locator('.vpop.open').inner_text()
    assert len(vpop_txt) > 10, f"Verse popup empty: {vpop_txt}"
    pg.click('#q1 .vr >> nth=0')  # toggle close
    pg.wait_for_timeout(120)
    print("[PASS] Expanded qa-meta & RCUV 2010 verse popup open/close verified")

    # 5. Full 13-page × 4-viewport × light/dark matrix (overflow + horizontal fill + JS errors)
    VIEWPORTS = [
        (1440, 900, "light"),
        (1440, 900, "dark"),
        (768, 1024, "light"),
        (390, 844, "light"),
        (390, 844, "dark"),
        (360, 800, "light"),
    ]
    fill_stats = {}
    total_loads = 0
    for w, h, theme in VIEWPORTS:
        vctx = browser.new_context(viewport={"width": w, "height": h})
        vpg = vctx.new_page()
        vpg.on("pageerror", lambda err, w=w, th=theme: errors.append(f"{w}/{th}: {err}"))
        vpg.add_init_script(f"localStorage.setItem('wsg_mode', JSON.stringify('{theme}')); localStorage.setItem('wsg_mark', JSON.stringify('full'));")
        for fn in PAGES:
            vpg.goto(f"{BASE}/{fn}", wait_until="domcontentloaded")
            vpg.wait_for_timeout(120)
            total_loads += 1
            m = vpg.evaluate("""() => {
              const ov = document.documentElement.scrollWidth - document.documentElement.clientWidth;
              const main = document.querySelector('main');
              const wrap = document.querySelector('.wrap');
              const wrapRatio = (main && wrap) ? wrap.getBoundingClientRect().width / main.getBoundingClientRect().width : 1;
              const qa = document.querySelector('.qa');
              const ans = document.querySelector('.qa .a') || document.querySelector('.ansbody');
              const qt = document.querySelector('.qa .q .qt');
              let ansRatio = 1, qtRatio = 1, tw = 'wrap';
              if (qa && ans) {
                const csQa = getComputedStyle(qa);
                const qaInner = qa.clientWidth - parseFloat(csQa.paddingLeft) - parseFloat(csQa.paddingRight);
                ansRatio = ans.getBoundingClientRect().width / qaInner;
                tw = getComputedStyle(ans).textWrap;
              }
              if (qa && qt) {
                const q = qa.querySelector('.q');
                const n = qa.querySelector('.q .n');
                const csQ = getComputedStyle(q);
                const avail = q.clientWidth - parseFloat(csQ.paddingLeft) - parseFloat(csQ.paddingRight) - (n ? n.getBoundingClientRect().width + 12 : 0);
                qtRatio = avail > 0 ? qt.getBoundingClientRect().width / avail : 1;
              }
              return { ov, wrapRatio: +wrapRatio.toFixed(3), ansRatio: +ansRatio.toFixed(3), qtRatio: +qtRatio.toFixed(3), tw };
            }""")
            if m["ov"] > 1:
                overflows.append((w, theme, fn, m["ov"]))
            if m["wrapRatio"] < 0.88 or m["ansRatio"] < 0.85 or m["qtRatio"] < 0.85 or m["tw"] in ("balance", "pretty"):
                width_issues.append((w, theme, fn, m))
            if (w, theme) in ((1440, "light"), (390, "light")) and fn in ("index.html", "wlc.html", "wcf.html", "ws.html", "recite.html"):
                fill_stats[f"{w}_{fn}"] = m
        # Save 390 mobile screenshot of index.html (1.1 WSC) with marked Q1-Q3
        if w == 390 and theme == "light":
            vpg.goto(f"{BASE}/index.html", wait_until="networkidle")
            vpg.wait_for_timeout(180)
            vpg.locator("#q1").scroll_into_view_if_needed()
            vpg.wait_for_timeout(180)
            vpg.screenshot(path="/workspace/perf/v40/wsc-mobile-390-marked.png")
        vctx.close()

    browser.close()

srv.shutdown()

print(f"\n=== QA SUMMARY ({total_loads} page loads across 13 pages × 6 viewport/theme combos) ===")
print("JS pageerrors:", errors)
print("Horizontal overflows (>1px):", overflows)
print("Width/wrap issues:", width_issues)
print("Measured horizontal fill ratios:")
for k, v in fill_stats.items():
    print(f"  {k:18s}: wrap/main={v['wrapRatio']*100:.1f}%  ans/qaInner={v['ansRatio']*100:.1f}%  qt/avail={v['qtRatio']*100:.1f}%  textWrap={v['tw']}")

if errors or overflows or width_issues:
    sys.exit(1)
print("ALL v4.0 QA CHECKS PASSED 100%!")
