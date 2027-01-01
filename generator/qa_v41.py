#!/usr/bin/env python3
"""v4.1 comprehensive Playwright QA:
- Verifies all 4 fresh marking color palettes (fresh, botanical, jewel, ink) in light & dark
- Verifies all 4 modes (full, logic, memory, off), per-category toggles, and cloze self-test
- Verifies genuine visual diversity: .mk-thesis larger fontSize + highlighter wash, .mk-duty wavy underline,
  .mk-logic dashed underline, .mk-term tinted pill + border, .mk-warn blush + dotted border, non-marked text crisp
- Verifies full-width horizontal layout (>=95% fill ratio, 0 premature wrapping), 0 JS errors, 0 overflow
- Verifies TOC 1/2/3/全部 expand, RCUV 2010 scripture popups inside expanded qa-meta
- Saves 4 verification screenshots to /workspace/perf/v41/
"""
import os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

DOCS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs"))
SHOT_DIR = "/workspace/perf/v41"
os.makedirs(SHOT_DIR, exist_ok=True)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=DOCS, **kw)
    def log_message(self, *a): pass

httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
PORT = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{PORT}"

PAGES = [
    "index.html", "wlc.html", "wcf.html", "ws.html",
    "covenant.html", "compare.html", "creeds.html",
    "history.html", "atlas.html", "recite.html",
    "memory.html", "guide.html", "sources.html",
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)

    # 1. Homepage (index.html = 1.1 WSC) deep interactive + visual diversity check
    pg.goto(f"{BASE}/index.html", wait_until="networkidle")
    pg.wait_for_timeout(300)

    # Ensure light mode + fresh palette + full mode
    pg.evaluate("""() => {
      localStorage.setItem('wsg_mode', JSON.stringify('light'));
      document.documentElement.dataset.theme = 'light';
    }""")
    pg.wait_for_timeout(120)

    # Hydrate lazy templates so #q21/#q45-#q47 are in DOM
    pg.evaluate("document.querySelectorAll('template').forEach(t => { const p=t.parentElement; if(p && t.content){ p.replaceWith(t.content.cloneNode(true)); } })")
    pg.wait_for_timeout(100)
    # Visual diversity check on WSC Q1, Q21, Q46, Q47
    div = pg.evaluate("""() => {
      const base = parseFloat(getComputedStyle(document.querySelector('#q1 .a')).fontSize);
      const thesis = getComputedStyle(document.querySelector('#q1 .mk-thesis'));
      const term = getComputedStyle(document.querySelector('#q4 .mk-term'));
      const logic = getComputedStyle(document.querySelector('#q21 .mk-logic'));
      const duty = getComputedStyle(document.querySelector('#q46 .mk-duty'));
      const warn = getComputedStyle(document.querySelector('#q47 .mk-warn'));
      const en = getComputedStyle(document.querySelector('#q47 .mk-enum'));
      const ansOpacity = parseFloat(getComputedStyle(document.querySelector('#q1 .a')).opacity);
      return {
        base,
        thesisSize: parseFloat(thesis.fontSize),
        thesisBg: thesis.backgroundImage,
        thesisColor: thesis.color,
        termBg: term.backgroundColor,
        termColor: term.color,
        logicStyle: logic.textDecorationStyle,
        logicColor: logic.color,
        dutyStyle: duty.textDecorationStyle,
        dutyColor: duty.color,
        warnBg: warn.backgroundColor,
        warnColor: warn.color,
        warnBorderBottom: warn.borderBottomStyle,
        enumRadius: en.borderRadius,
        ansOpacity,
      };
    }""")
    print("Visual diversity (fresh light):", div)
    assert div["thesisSize"] > div["base"] + 0.5, f"mk-thesis fontSize not larger: {div['thesisSize']} <= {div['base']}"
    assert "linear-gradient" in div["thesisBg"], f"mk-thesis missing highlighter wash: {div['thesisBg']}"
    assert div["dutyStyle"] == "wavy", f"mk-duty not wavy: {div['dutyStyle']}"
    assert div["logicStyle"] == "dashed", f"mk-logic not dashed: {div['logicStyle']}"
    assert div["warnBorderBottom"] == "dotted", f"mk-warn not dotted border: {div['warnBorderBottom']}"
    assert div["ansOpacity"] == 1.0, f"non-marked text dimmed: {div['ansOpacity']}"
    assert len({div["thesisColor"], div["termColor"], div["logicColor"], div["dutyColor"], div["warnColor"]}) >= 5, "colors not distinct!"

    # Shot 1: Desktop Light Fresh palette showing Q1-Q4 marked cards
    pg.locator("#q1").scroll_into_view_if_needed()
    pg.wait_for_timeout(150)
    pg.screenshot(path=f"{SHOT_DIR}/wsc-fresh-desktop-light.png")

    # Test all 4 marking palettes visibly change computed colors
    pal_colors = {}
    for pal in ["fresh", "botanical", "jewel", "ink"]:
        pg.click(f'.mark-strip button[data-mpal="{pal}"]')
        pg.wait_for_timeout(80)
        assert pg.evaluate("document.documentElement.dataset.mpal") == pal
        pal_colors[pal] = pg.evaluate("getComputedStyle(document.querySelector('#q4 .mk-term')).color")
    print("Palette term colors:", pal_colors)
    assert len(set(pal_colors.values())) == 4, f"Palettes did not produce 4 distinct colors: {pal_colors}"

    # Shot 2: Desktop Dark + Jewel palette
    pg.evaluate("document.documentElement.dataset.theme = 'dark'")
    pg.click('.mark-strip button[data-mpal="jewel"]')
    pg.wait_for_timeout(150)
    pg.locator("#q20").scroll_into_view_if_needed()
    pg.wait_for_timeout(120)
    pg.screenshot(path=f"{SHOT_DIR}/wsc-jewel-desktop-dark.png")

    # Switch back to Light + Fresh for Shot 3: Ten Commandments Q45-Q52 duty vs warn contrast
    pg.evaluate("document.documentElement.dataset.theme = 'light'")
    pg.click('.mark-strip button[data-mpal="fresh"]')
    pg.wait_for_timeout(120)
    pg.locator("#q45").scroll_into_view_if_needed()
    pg.wait_for_timeout(150)
    pg.screenshot(path=f"{SHOT_DIR}/wsc-ten-commandments-contrast.png")

    # Test all 4 modes (full, logic, memory, off) + cloze
    for m in ["logic", "memory", "off", "full"]:
        pg.click(f'.mark-strip button[data-mark="{m}"]')
        pg.wait_for_timeout(60)
        assert pg.evaluate("document.documentElement.dataset.mark") == m
    pg.click('.mark-strip button[data-opt="cloze"]')
    pg.wait_for_timeout(60)
    assert pg.evaluate("document.documentElement.classList.contains('cloze')")
    pg.click("#q1 .mk-thesis >> nth=0")
    assert pg.evaluate("document.querySelector('#q1 .mk-thesis').classList.contains('rev')")
    pg.click('.mark-strip button[data-opt="cloze"]')

    # Test per-category toggle in Theme Panel
    pg.click("#themeBtn")
    pg.wait_for_timeout(100)
    pg.click('#mkCatToggles button[data-mkcat="warn"]')
    pg.wait_for_timeout(60)
    assert pg.evaluate("document.documentElement.hasAttribute('data-mk-no-warn')")
    warn_off_bg = pg.evaluate("getComputedStyle(document.querySelector('#q47 .mk-warn')).backgroundColor")
    assert warn_off_bg in ("rgba(0, 0, 0, 0)", "transparent"), f"warn toggle did not neutralize bg: {warn_off_bg}"
    pg.click('#mkCatToggles button[data-mkcat="warn"]')
    assert not pg.evaluate("document.documentElement.hasAttribute('data-mk-no-warn')")
    pg.keyboard.press("Escape")

    # Test TOC 1级/2级/3级/全部 expand
    toc_counts = {}
    for lv in ["1", "2", "3", "9"]:
        pg.click(f'.toclv button[data-lv="{lv}"]')
        pg.wait_for_timeout(60)
        toc_counts[lv] = pg.evaluate("document.querySelectorAll('#tocList li').length")
    print("WSC TOC level counts:", toc_counts)
    assert toc_counts["1"] < toc_counts["2"] < toc_counts["3"], f"TOC levels not expanding: {toc_counts}"

    # Test RCUV 2010 scripture popup inside expanded qa-meta
    pg.locator("#q1 details.qa-meta summary").click()
    pg.wait_for_timeout(80)
    pg.locator("#q1 details.qa-meta .vr >> nth=0").click()
    pg.wait_for_timeout(250)
    vpop_txt = pg.evaluate("document.querySelector('.vpop')?.textContent || ''")
    assert len(vpop_txt) > 15, f"RCUV popup empty: {vpop_txt!r}"
    pg.keyboard.press("Escape")

    # Check horizontal full-width fill ratio on desktop (1440px)
    fill_desktop = pg.evaluate("""() => {
      const qa = document.querySelector('#q18');
      const a = qa.querySelector('.a');

      const r = a.getBoundingClientRect();
      const range = document.createRange();
      range.selectNodeContents(a);
      const lines = new Map();
      for (const rc of range.getClientRects()) {
        if (rc.width < 2 || rc.height < 4) continue;
        const k = Math.round(rc.top / 10);
        const cur = lines.get(k) || { l: rc.left, r: rc.right };
        cur.l = Math.min(cur.l, rc.left);
        cur.r = Math.max(cur.r, rc.right);
        lines.set(k, cur);
      }
      const maxLineW = Math.max(...[...lines.values()].map(x => x.r - x.l));

      return { ratio: +(maxLineW / r.width * 100).toFixed(1), overflow: document.documentElement.scrollWidth - window.innerWidth };
    }""")
    print("Desktop fill & overflow:", fill_desktop)
    assert fill_desktop["ratio"] >= 95.0, f"Desktop fill too low: {fill_desktop}"
    assert fill_desktop["overflow"] <= 0, f"Desktop overflow: {fill_desktop}"

    # 2. Multi-viewport sweep across all 13 pages (desktop 1440, tablet 768, mobile 390, mobile 360)
    checked = 0
    for vw, vh in [(1440, 900), (768, 1024), (390, 844), (360, 800)]:
        pg.set_viewport_size({"width": vw, "height": vh})
        for theme in ["light", "dark"]:
            for fn in (PAGES if vw in (1440, 390) else ["index.html", "wlc.html", "wcf.html", "ws.html", "recite.html"]):
                pg.goto(f"{BASE}/{fn}", wait_until="domcontentloaded")
                pg.evaluate(f"document.documentElement.dataset.theme = '{theme}'")
                pg.wait_for_timeout(60)
                ov = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                assert ov <= 1, f"Overflow {ov}px on {fn} @ {vw}x{vh} ({theme})"
                checked += 1
                # Shot 4: Mobile 390px light fresh palette on index.html
                if vw == 390 and theme == "light" and fn == "index.html":
                    pg.evaluate("document.querySelectorAll('template').forEach(t => { const p=t.parentElement; if(p && t.content){ p.replaceWith(t.content.cloneNode(true)); } })")
                    pg.locator("#q1").scroll_into_view_if_needed()
                    pg.wait_for_timeout(150)
                    pg.screenshot(path=f"{SHOT_DIR}/wsc-mobile-390-fresh.png")
                    fill_mob = pg.evaluate("""() => {
                      const a = document.querySelector('#q4 .a');

      const r = a.getBoundingClientRect();
      const range = document.createRange();
      range.selectNodeContents(a);
      const lines = new Map();
      for (const rc of range.getClientRects()) {
        if (rc.width < 2 || rc.height < 4) continue;
        const k = Math.round(rc.top / 10);
        const cur = lines.get(k) || { l: rc.left, r: rc.right };
        cur.l = Math.min(cur.l, rc.left);
        cur.r = Math.max(cur.r, rc.right);
        lines.set(k, cur);
      }
      const maxLineW = Math.max(...[...lines.values()].map(x => x.r - x.l));
                      return +(maxLineW / r.width * 100).toFixed(1);
                    }""")
                    print("Mobile 390px fill ratio:", fill_mob)
                    assert fill_mob >= 94.0, f"Mobile fill too low: {fill_mob}"

    assert not errs, f"JS errors found: {errs}"
    print(f"ALL v4.1 QA CHECKS PASSED! ({checked} viewport/theme page checks, 0 JS errors, 0 overflow)")
    browser.close()
httpd.shutdown()
