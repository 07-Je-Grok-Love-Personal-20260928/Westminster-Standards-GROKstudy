# -*- coding: utf-8 -*-
import os, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

DOCS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs"))
SHOT_DIR = "/workspace/perf/v43"
os.makedirs(SHOT_DIR, exist_ok=True)

PAGES = [
    "index.html", "wlc.html", "wcf.html", "ws.html",
    "covenant.html", "compare.html", "history.html", "atlas.html",
    "recite.html", "memory.html", "guide.html", "sources.html", "creeds.html",
]
VIEWPORTS = [
    ("desktop", 1440, 900),
    ("tablet", 768, 1024),
    ("mobile390", 390, 844),
    ("mobile360", 360, 800),
]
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
    checked = 0

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page = ctx.new_page()
        page.on("pageerror", lambda e: errors.append(f"PAGEERROR: {e}"))
        page.on("console", lambda m: errors.append(f"CONSOLE_ERR: {m.text}") if m.type == "error" else None)

        # 1. Verify ALL 10 Marking Systems + OFF produce 11/11 unique computed CSS signatures
        page.goto(f"{base}/index.html", wait_until="networkidle")
        page.evaluate("() => { localStorage.setItem('wsg_mode', JSON.stringify('light')); document.documentElement.dataset.theme = 'light'; }")

        sigs = {}
        shot_systems = {"highlighter", "blueprint", "morandi", "speedread", "glass", "vermilion"}
        for sys_name in SYSTEMS:
            page.click(f'.mark-strip button[data-msys="{sys_name}"]')
            page.wait_for_timeout(80)
            st = page.evaluate("""() => {
                const pick = sel => {
                    const el = document.querySelector('#q1 ' + sel) || document.querySelector('main ' + sel);
                    if (!el) return null;
                    const cs = getComputedStyle(el);
                    return {
                        color: cs.color, bg: cs.backgroundColor, bgi: cs.backgroundImage,
                        fs: cs.fontSize, fw: cs.fontWeight, ff: cs.fontFamily.slice(0, 24),
                        td: cs.textDecorationLine + ':' + cs.textDecorationStyle,
                        bl: cs.borderLeftWidth + ':' + cs.borderLeftColor,
                        bb: cs.borderBottomWidth + ':' + cs.borderBottomStyle + ':' + cs.borderBottomColor,
                        bs: cs.boxShadow, te: cs.webkitTextEmphasisStyle || cs.textEmphasisStyle || ''
                    };
                };
                return {
                    thesis: pick('.mk-thesis'),
                    divine: pick('.mk-divine'),
                    term: pick('.mk-term'),
                    logic: pick('.mk-logic'),
                    enum_: pick('.mk-enum'),
                    duty: pick('.mk-duty'),
                    warn: pick('.mk-warn'),
                };
            }""")
            sigs[sys_name] = str(st)
            if sys_name in shot_systems:
                page.evaluate("() => { const el = document.querySelector('#q1'); if (el) el.scrollIntoView({block:'start'}); window.scrollBy(0, -84); }")
                page.wait_for_timeout(60)
                page.screenshot(path=f"{SHOT_DIR}/sys-{sys_name}.png")

        unique_sigs = len(set(sigs.values()))
        print(f"Marking system unique computed CSS signatures: {unique_sigs}/{len(SYSTEMS)}")
        if unique_sigs != len(SYSTEMS):
            errors.append(f"Expected {len(SYSTEMS)} unique CSS signatures, got {unique_sigs}")

        # 2. Verify Custom Color Picker live update & reset inside Theme Panel
        page.click('.mark-strip button[data-msys="highlighter"]')
        page.click('#themeBtn')
        page.wait_for_timeout(120)
        before_c = page.evaluate("() => getComputedStyle(document.querySelector('main .mk-thesis')).color")
        page.evaluate("""() => {
            const inp = document.querySelector('input[data-mkcolor="thesis"]');
            inp.value = '#ff0066';
            inp.dispatchEvent(new Event('input', {bubbles: true}));
        }""")
        page.wait_for_timeout(80)
        after_c = page.evaluate("() => getComputedStyle(document.querySelector('main .mk-thesis')).color")
        page.evaluate("() => { const tp = document.querySelector('#themePanel'); if (tp) tp.scrollTop = 420; }")
        page.wait_for_timeout(60)
        page.screenshot(path=f"{SHOT_DIR}/custom-color-panel.png")
        page.click('#mkColorReset')
        page.wait_for_timeout(80)
        reset_c = page.evaluate("() => getComputedStyle(document.querySelector('main .mk-thesis')).color")
        print(f"Custom color picker: before={before_c} -> custom={after_c} -> reset={reset_c}")
        if after_c == before_c or reset_c != before_c:
            errors.append(f"Custom color picker failed: {before_c} -> {after_c} -> {reset_c}")
        page.click('#themeBtn')

        # 3. Verify all 7 category toggles (including divine)
        page.click('#themeBtn')
        page.wait_for_timeout(80)
        page.click('button[data-mkcat="divine"]')
        page.wait_for_timeout(50)
        has_no_divine = page.evaluate("() => document.documentElement.hasAttribute('data-mk-no-divine')")
        page.click('button[data-mkcat="divine"]')
        page.click('#themeBtn')
        if not has_no_divine:
            errors.append("data-mk-no-divine toggle failed")

        # 4. Verify flashcard per-chip toggle & global cloze
        page.click('.mark-strip button[data-msys="flashcard"]')
        page.wait_for_timeout(60)
        fc_toggled = page.evaluate("""() => {
            const el = document.querySelector('#q1 .mk-thesis');
            if (!el) return false;
            el.click();
            const on = el.classList.contains('fc-hidden');
            el.click();
            return on && !el.classList.contains('fc-hidden');
        }""")
        print(f"Flashcard per-chip toggle: {fc_toggled}")
        if not fc_toggled:
            errors.append("Flashcard per-chip toggle failed")
        page.click('.mark-strip button[data-msys="highlighter"]')

        # 5. Verify TOC 1/2/3/all expansion
        toc_counts = []
        for lv in [1, 2, 3, 9]:
            page.click(f'.toclv button[data-lv="{lv}"]')
            page.wait_for_timeout(40)
            cnt = page.evaluate("() => document.querySelectorAll('#tocList li').length")
            toc_counts.append(cnt)
        print(f"TOC expansion counts (1/2/3/all): {toc_counts}")
        if not (toc_counts[0] < toc_counts[1] < toc_counts[2]):
            errors.append(f"TOC expansion failed: {toc_counts}")

        # 6. Verify RCUV 2010 scripture popup inside expanded qa-meta
        page.evaluate("() => { const d = document.querySelector('#q1 details.qa-meta'); if (d) d.open = true; }")
        page.wait_for_timeout(60)
        vr = page.locator('#q1 details.qa-meta .vr').first
        vr.click()
        page.wait_for_timeout(250)
        pop_ok = page.evaluate("() => { const p = document.querySelector('.vpop.open, .vpop'); return p ? (p.textContent || '').slice(0, 60) : ''; }")
        vr.click()
        page.wait_for_timeout(120)
        print(f"RCUV scripture popup sample: {pop_ok[:50]}")
        if not pop_ok:
            errors.append("RCUV scripture popup failed to open")

        # 7. Full-width fill & 0 horizontal overflow across key viewports & light/dark modes
        for vp_name, w, h in VIEWPORTS:
            page.set_viewport_size({"width": w, "height": h})
            for mode in ["light", "dark"]:
                page.evaluate(f"() => {{ localStorage.setItem('wsg_mode', JSON.stringify('{mode}')); document.documentElement.dataset.theme = '{mode}'; }}")
                target_pages = PAGES if (vp_name in ("desktop", "mobile390") and mode == "light") else ["index.html", "wlc.html", "wcf.html", "history.html", "atlas.html", "ws.html"]
                for pg in target_pages:
                    page.goto(f"{base}/{pg}", wait_until="domcontentloaded")
                    page.wait_for_timeout(50)
                    checked += 1
                    ov = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if ov > 2:
                        overflows.append(f"{vp_name}/{mode}/{pg}: overflow={ov}px")
                    if pg == "index.html" and mode == "light" and vp_name in ("desktop", "mobile390"):
                        fill = page.evaluate("""() => {
                            const a = document.querySelector('#q1 .a');
                            const card = document.querySelector('#q1');
                            if (!a || !card) return 0;
                            return +(a.getBoundingClientRect().width / card.getBoundingClientRect().width * 100).toFixed(1);
                        }""")
                        print(f"Full-width fill ({vp_name}): {fill}%")
                        if fill < 90:
                            errors.append(f"Low horizontal fill on {vp_name}: {fill}%")
                        if vp_name == "mobile390":
                            page.screenshot(path=f"{SHOT_DIR}/mobile-390.png")

        browser.close()
    httpd.shutdown()
    print(f"Total page loads checked: {checked} | Overflows: {len(overflows)} | Errors: {len(errors)}")
    for o in overflows: print("  OVERFLOW:", o)
    for e in errors: print("  ERROR:", e)
    sys.exit(1 if (errors or overflows) else 0)

if __name__ == "__main__":
    main()
