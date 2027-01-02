#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

ROOT = "/workspace/Westminster-Standards-GROKstudy/docs"

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a):
        pass

JS_AUDIT = """async () => {
  const ctx = document.createElement('canvas').getContext('2d');
  function parseColor(str) {
    if (!str || str === 'transparent' || str === 'rgba(0, 0, 0, 0)') return [0,0,0,0];
    ctx.clearRect(0,0,1,1);
    ctx.fillStyle = str;
    ctx.fillRect(0,0,1,1);
    const d = ctx.getImageData(0,0,1,1).data;
    return [d[0], d[1], d[2], d[3]/255];
  }
  function blend(fg, bg) {
    const a = fg[3];
    if (a >= 0.999) return [fg[0], fg[1], fg[2], 1];
    return [Math.round(fg[0]*a + bg[0]*(1-a)), Math.round(fg[1]*a + bg[1]*(1-a)), Math.round(fg[2]*a + bg[2]*(1-a)), 1];
  }
  function effectiveBg(el) {
    const chain = [];
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const c = parseColor(getComputedStyle(cur).backgroundColor);
      if (c[3] > 0.01) chain.push(c);
      if (c[3] >= 0.999) break;
      cur = cur.parentElement;
    }
    let acc = [255, 255, 255, 1];
    const bodyBg = parseColor(getComputedStyle(document.body).backgroundColor);
    const htmlBg = parseColor(getComputedStyle(document.documentElement).backgroundColor);
    if (htmlBg[3] > 0.5) acc = [htmlBg[0], htmlBg[1], htmlBg[2], 1];
    if (bodyBg[3] > 0.5) acc = blend(bodyBg, acc);
    for (let i = chain.length - 1; i >= 0; i--) acc = blend(chain[i], acc);
    return acc;
  }
  function relLum(c) {
    const f = v => { v /= 255; return v <= 0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); };
    return 0.2126*f(c[0]) + 0.7152*f(c[1]) + 0.0722*f(c[2]);
  }
  function contrast(fg, bg) {
    const l1 = relLum(fg), l2 = relLum(bg);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  }
  function checkEl(el, minRatio, label) {
    if (!el) return null;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.2) return null;
    const bg = effectiveBg(el);
    const fg = blend(parseColor(cs.color), bg);
    const cr = contrast(fg, bg);
    if (cr < minRatio) {
      return { label, cr: +cr.toFixed(2), min: minRatio, fg: 'rgb('+fg[0]+','+fg[1]+','+fg[2]+')', bg: 'rgb('+bg[0]+','+bg[1]+','+bg[2]+')' };
    }
    return null;
  }

  const themeBtns = [...document.querySelectorAll('.swatches button')];
  const modeLight = document.querySelector('#modeSeg button[data-mode="light"]');
  const modeDark = document.querySelector('#modeSeg button[data-mode="dark"]');
  const markBtns = [...document.querySelectorAll('#markSeg button[data-msys]')];
  const mpalBtns = [...document.querySelectorAll('#mpalSeg button[data-mpal]')];

  // Open a Bible popup once to measure its contrast too
  const vref = document.querySelector('.vref');
  if (vref) vref.click();
  await new Promise(r => setTimeout(r, 150));

  const themeIssues = [];
  for (const tb of themeBtns) {
    const pal = tb.dataset.pal || tb.dataset.palette || tb.textContent.trim();
    for (const modeBtn of [modeLight, modeDark]) {
      tb.click();
      if (modeBtn) modeBtn.click();
      await new Promise(r => requestAnimationFrame(r));
      const mode = document.documentElement.getAttribute('data-theme') || 'light';
      const thName = pal + ':' + mode;
      const checks = [
        [document.querySelector('main p'), 4.5, 'body-p'],
        [document.querySelector('main h2.h, main h2'), 3.0, 'heading'],
        [document.querySelector('.toc a'), 4.5, 'toc-link'],
        [document.querySelector('.tnav .ng > button, .tnav a'), 4.5, 'topnav-btn'],
        [document.querySelector('.callout'), 4.5, 'callout'],
        [document.querySelector('main table td'), 4.5, 'table-td'],
        [document.querySelector('.mmb-hl-y'), 4.5, 'mmb-hl-y'],
        [document.querySelector('.mmb-hl-g'), 4.5, 'mmb-hl-g'],
        [document.querySelector('.mmb-hl-b'), 4.5, 'mmb-hl-b'],
        [document.querySelector('.mmb-hl-p'), 4.5, 'mmb-hl-p'],
        [document.querySelector('.mmb-hl-o'), 4.5, 'mmb-hl-o'],
        [document.querySelector('.mmb-hl-v'), 4.5, 'mmb-hl-v'],
        [document.querySelector('.mmb-qnum.mmb-qinline'), 3.0, 'mmb-qinline'],
        [document.querySelector('.mmb-topic-txt'), 4.5, 'mmb-topic-txt'],
        [document.querySelector('.mmb-btitle'), 4.5, 'mmb-btitle'],
        [document.querySelector('.vref'), 4.5, 'vref'],
        [document.querySelector('.vpop .vp-body, .vpop'), 4.5, 'vpop'],
      ];
      for (const [el, minR, lbl] of checks) {
        const iss = checkEl(el, minR, lbl);
        if (iss) themeIssues.push({ theme: thName, ...iss });
      }
    }
  }

  // Close vpop
  if (vref) vref.click();

  // 2) All 12 marking systems + off on light (dawn) and dark (dawn:dark & ink/nord dark)
  const mkSelectors = [
    ['.mk-thesis', 'mk-thesis'],
    ['.mk-divine', 'mk-divine'],
    ['.mk-term', 'mk-term'],
    ['.mk-logic', 'mk-logic'],
    ['.mk-enum', 'mk-enum'],
    ['.mk-duty', 'mk-duty'],
    ['.mk-warn', 'mk-warn'],
    ['mark', 'mark'],
  ];
  const markIssues = [];
  const dawnBtn = themeBtns.find(b => (b.dataset.pal||b.dataset.palette) === 'dawn') || themeBtns[0];
  for (const modeBtn of [modeLight, modeDark]) {
    dawnBtn.click();
    if (modeBtn) modeBtn.click();
    const thName = 'dawn:' + (document.documentElement.getAttribute('data-theme') || 'light');
    for (const mb of markBtns) {
      mb.click();
      await new Promise(r => requestAnimationFrame(r));
      for (const [sel, lbl] of mkSelectors) {
        const el = document.querySelector('main ' + sel);
        const iss = checkEl(el, 4.5, lbl);
        if (iss) markIssues.push({ theme: thName, msys: mb.dataset.msys, ...iss });
      }
    }
  }

  // 3) All 12 marking palettes on light & dark across key systems
  const mpalIssues = [];
  const hlBtn = markBtns.find(b => b.dataset.msys === 'highlighter') || markBtns[0];
  hlBtn.click();
  for (const modeBtn of [modeLight, modeDark]) {
    dawnBtn.click();
    if (modeBtn) modeBtn.click();
    const thName = 'dawn:' + (document.documentElement.getAttribute('data-theme') || 'light');
    for (const pb of mpalBtns) {
      pb.click();
      await new Promise(r => requestAnimationFrame(r));
      for (const [sel, lbl] of mkSelectors) {
        const el = document.querySelector('main ' + sel);
        const iss = checkEl(el, 4.5, lbl);
        if (iss) mpalIssues.push({ theme: thName, mpal: pb.dataset.mpal, ...iss });
      }
    }
  }

  // Reset to dawn light fresh highlighter
  dawnBtn.click(); if (modeLight) modeLight.click(); hlBtn.click(); mpalBtns[0]?.click();

  return {
    counts: { themes: themeBtns.length, marks: markBtns.length, mpals: mpalBtns.length },
    themeIssues,
    markIssues,
    mpalIssues
  };
}"""

def main():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), Quiet)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
        page.wait_for_timeout(300)
        res = page.evaluate(JS_AUDIT)
        browser.close()
    httpd.shutdown()
    with open("/workspace/perf/v55/contrast_after.json", "w") as f:
        json.dump(res, f, indent=2, ensure_ascii=False)
    print("Counts:", res["counts"])
    print("Theme issues (32 combos = 16 themes x light/dark):", len(res["themeIssues"]))
    # Group theme issues by label
    by_lbl = {}
    for x in res["themeIssues"]:
        by_lbl.setdefault(x["label"], []).append(x)
    for lbl, items in by_lbl.items():
        worst = min(items, key=lambda i: i["cr"])
        print(f"  TH [{lbl:14s}] count={len(items):2d} worst={worst['cr']} ({worst['theme']} fg={worst['fg']} bg={worst['bg']})")
    print("Mark issues (13 msys x light/dark):", len(res["markIssues"]))
    by_mk = {}
    for x in res["markIssues"]:
        by_mk.setdefault((x["theme"], x["label"]), []).append(x)
    for (th, lbl), items in sorted(by_mk.items()):
        worst = min(items, key=lambda i: i["cr"])
        print(f"  MK [{th:10s} {lbl:10s}] count={len(items):2d} worst={worst['cr']} (msys={worst['msys']} fg={worst['fg']} bg={worst['bg']})")
    print("Mpal issues (12 mpals x light/dark):", len(res["mpalIssues"]))
    by_mp = {}
    for x in res["mpalIssues"]:
        by_mp.setdefault((x["theme"], x["label"]), []).append(x)
    for (th, lbl), items in sorted(by_mp.items()):
        worst = min(items, key=lambda i: i["cr"])
        print(f"  MP [{th:10s} {lbl:10s}] count={len(items):2d} worst={worst['cr']} (mpal={worst['mpal']} fg={worst['fg']} bg={worst['bg']})")

if __name__ == "__main__":
    main()
