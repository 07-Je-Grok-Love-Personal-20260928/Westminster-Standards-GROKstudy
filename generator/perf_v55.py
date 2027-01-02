#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, sys, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

ROOT = "/workspace/Westminster-Standards-GROKstudy/docs"
PAGES = ["wlc.html", "wcf.html", "creeds.html", "index.html", "recite.html"]
VIEWPORTS = [("desktop", 1440, 900), ("mobile", 390, 844)]

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a):
        pass

def measure_scroll(page, steps=60):
    return page.evaluate("""async (steps) => {
        const docH = Math.max(document.documentElement.scrollHeight - window.innerHeight, 1000);
        const times = [];
        let last = performance.now();
        for (let i = 1; i <= steps; i++) {
            const y = Math.round((docH * 0.85) * (i / steps));
            window.scrollTo(0, y);
            await new Promise(r => requestAnimationFrame(r));
            const now = performance.now();
            times.push(now - last);
            last = now;
        }
        // scroll back up 20 steps to exercise auto-hide nav reveal
        for (let i = 1; i <= 20; i++) {
            const y = Math.max(0, Math.round((docH * 0.85) * (1 - i / 20)));
            window.scrollTo(0, y);
            await new Promise(r => requestAnimationFrame(r));
            const now = performance.now();
            times.push(now - last);
            last = now;
        }
        times.sort((a,b) => a - b);
        const sum = times.reduce((a,b) => a + b, 0);
        const avg = sum / times.length;
        const p95 = times[Math.min(times.length - 1, Math.floor(times.length * 0.95))];
        const mx = times[times.length - 1];
        const dropped = times.filter(t => t > 20).length;
        return {
            frames: times.length,
            avg_ms: +avg.toFixed(2),
            p95_ms: +p95.toFixed(2),
            max_ms: +mx.toFixed(2),
            dropped_gt20ms: dropped
        };
    }""", steps)

def measure_switches(page):
    return page.evaluate("""async () => {
        const btn = document.querySelector('#themeBtn, .fab-main, [aria-controls="themePop"], button[data-pop="themePop"]');
        const t0 = performance.now();
        // Switch theme
        const themes = ['midnight', 'parchment', 'dawn'];
        let themeSum = 0;
        for (const th of themes) {
            const s = performance.now();
            const b = document.querySelector('button[data-palette="' + th + '"]');
            if (b) b.click();
            else document.documentElement.setAttribute('data-palette', th);
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            themeSum += (performance.now() - s);
        }
        // Switch marking
        const marks = ['underline', 'prism', 'ribbon', 'highlight'];
        let markSum = 0;
        for (const m of marks) {
            const s = performance.now();
            const b = document.querySelector('button[data-mark="' + m + '"]');
            if (b) b.click();
            else document.documentElement.setAttribute('data-mark', m);
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            markSum += (performance.now() - s);
        }
        return {
            theme_switch_avg_ms: +(themeSum / themes.length).toFixed(2),
            mark_switch_avg_ms: +(markSum / marks.length).toFixed(2)
        };
    }""")

def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    httpd = socketserver.TCPServer(("127.0.0.1", 0), Quiet)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    out = {"label": label, "results": {}}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for vp_name, w, h in VIEWPORTS:
            ctx = browser.new_context(viewport={"width": w, "height": h})
            page = ctx.new_page()
            out["results"][vp_name] = {}
            for p in PAGES:
                page.goto(f"http://127.0.0.1:{port}/{p}", wait_until="networkidle")
                page.wait_for_timeout(300)
                sc = measure_scroll(page, steps=50)
                sw = measure_switches(page)
                out["results"][vp_name][p] = {**sc, **sw}
            ctx.close()
        browser.close()
    httpd.shutdown()
    out_path = f"/workspace/perf/v55/perf_{label}.json"
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    # Compact summary
    print(f"=== PERF ({label}) ===")
    for vp_name in out["results"]:
        print(f"  [{vp_name}]")
        for p, m in out["results"][vp_name].items():
            print(f"    {p:12s}: avg={m['avg_ms']:5.1f}ms p95={m['p95_ms']:5.1f}ms max={m['max_ms']:5.1f}ms drop>20={m['dropped_gt20ms']:2d}/{m['frames']} | th={m['theme_switch_avg_ms']:4.1f}ms mk={m['mark_switch_avg_ms']:4.1f}ms")

if __name__ == "__main__":
    main()
