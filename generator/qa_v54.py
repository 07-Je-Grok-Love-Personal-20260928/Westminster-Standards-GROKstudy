#!/usr/bin/env python3
"""v5.4 QA: deduped mind maps + full-site structure/layout."""
import json, os, threading, http.server, socketserver, re, glob, collections, html
from playwright.sync_api import sync_playwright
ROOT="/workspace/Westminster-Standards-GROKstudy/docs"; OUT="/workspace/perf/v54"
os.makedirs(OUT, exist_ok=True)
PAGES=["index.html","wlc.html","wcf.html","ws.html","covenant.html","compare.html","creeds.html","history.html","atlas.html","recite.html","memory.html","guide.html","sources.html"]
pages={p:open(os.path.join(ROOT,p)).read() for p in PAGES+["wsc.html"]}
ids={p:set(re.findall(r'\bid="([^"]+)"',s)) for p,s in pages.items()}
broken=[]
for p in PAGES:
    for h in re.findall(r'href="([^"]+)"', pages[p]):
        if h.startswith(('http','mailto','tel:','javascript','data:')): continue
        path,_,frag=html.unescape(h).partition('#'); path=path.split('?')[0]
        tgt=p if path=='' else path
        if tgt not in pages:
            if not os.path.exists(os.path.join(ROOT,tgt)): broken.append((p,h))
            continue
        if frag and frag not in ids[tgt]: broken.append((p,h))
static={"broken_links":broken,"mark_strip":0,"stars":0,"qa_meta":0,"qa_meta_open":0}
for p in PAGES:
    s=pages[p]; main=s[s.find("<main"):s.find("</main>")]
    static["mark_strip"]+=len(re.findall(r'class="[^"]*mark-strip', main))
    static["stars"]+=re.sub(r'<[^>]+>','',main).count("☆")
    static["qa_meta"]+=len(re.findall(r'<details class="qa-meta"', s))
    static["qa_meta_open"]+=len(re.findall(r'<details class="qa-meta"[^>]*\sopen', s))

class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self,*a): pass
httpd=socketserver.TCPServer(("127.0.0.1",0),Q); port=httpd.server_address[1]
threading.Thread(target=httpd.serve_forever,daemon=True).start()
BASE=f"http://127.0.0.1:{port}"
CN='零一二三四五六七八九十'
def cn(n):
    if n<=10: return CN[n]
    if n<20: return '十'+CN[n-10]
    return CN[n//10]+'十'+(CN[n%10] if n%10 else '')
VPS=[("d1440",1440,900),("t768",768,1024),("m390",390,844),("m360",360,800)]
loads=[]; problems=[]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for vpn,w,h in VPS:
        for theme in ("light","dark"):
            ctx=b.new_context(viewport={"width":w,"height":h})
            ctx.add_init_script(f"try{{localStorage.setItem('wsg_mode', JSON.stringify('{theme}'))}}catch(e){{}}")
            pg=ctx.new_page(); errs=[]
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
            for p in PAGES:
                errs.clear()
                pg.goto(f"{BASE}/{p}", wait_until="networkidle"); pg.wait_for_timeout(200)
                pg.evaluate("document.querySelectorAll('details.qa-meta, details.discuss, details.grp').forEach(d=>{d.open=true})")
                if p in ("index.html","creeds.html"):
                    pg.evaluate("document.querySelectorAll('.mmb-tile-btn').forEach(b=>b.click())")
                pg.evaluate("""async()=>{const H=document.body.scrollHeight;for(let y=0;y<H;y+=Math.max(600,innerHeight)){scrollTo(0,y);await new Promise(r=>setTimeout(r,25))}scrollTo(0,0)}""")
                pg.wait_for_timeout(200)
                m=pg.evaluate("""()=>{const de=document.documentElement;return {sw:de.scrollWidth,cw:de.clientWidth,v54:document.body.innerText.includes('v5.4'),pal:de.dataset.palette,toc:JSON.parse(document.getElementById('tocData').textContent)}}""")
                toc=m["toc"]
                numbered=[it[3] for it in toc if it[0]==1 and len(it)>3 and it[3]]
                seq_ok = numbered==[cn(i) for i in range(1,len(numbered)+1)]
                prev=0; jump=False
                for it in toc:
                    if it[0]>prev+1: jump=True
                    prev=it[0]
                mm={}
                if p=="index.html":
                    mm=pg.evaluate("""()=>{const sh=[...document.querySelectorAll('.mmb-wsc-sheet')];return {sheets:sh.length,badCols:sh.filter(s=>{const th=[...s.querySelectorAll('thead th')].map(t=>t.textContent.replace(/\\s/g,''));return th.join('|')!=='主题|概况'}).length,qcol:document.querySelectorAll('#mmx-wsc-kb .mmb-th-q, #mmx-wsc-kb .mmb-col-q').length,badges:document.querySelectorAll('#mmx-wsc-kb .mmb-col-t a.mmb-qnum').length,verbose:[...document.querySelectorAll('#mmx-wsc-kb th')].filter(t=>/（/.test(t.textContent)).length}}""")
                if p=="creeds.html":
                    mm=pg.evaluate("""()=>{const sh=[...document.querySelectorAll('.mmb-hc-sheet')];return {sheets:sh.length,badCols:sh.filter(s=>{const th=[...s.querySelectorAll('thead th')].map(t=>t.textContent.replace(/\\s/g,''));return th.join('|')!=='主题|要点|概况'}).length,ldcol:document.querySelectorAll('#mmx-hc-kb .mmb-th-ld, #mmx-hc-kb .mmb-hc-ld').length,bannerOk:sh.filter(s=>/^主日 \\d+（[^）]+问）· /.test(s.querySelector('.mmb-btitle').textContent.trim())).length,verbose:[...document.querySelectorAll('#mmx-hc-kb th')].filter(t=>/（/.test(t.textContent)).length}}""")
                rec={"vp":vpn,"theme":theme,"page":p,"overflow":m["sw"]>m["cw"]+1,"errs":len(errs),"seq_ok":seq_ok,"jump":jump,"v54":m["v54"],"mm":mm}
                loads.append(rec)
                badmm = mm and (mm.get("badCols") or mm.get("qcol") or mm.get("ldcol") or mm.get("verbose") or (p=="creeds.html" and mm.get("bannerOk")!=52))
                if rec["overflow"] or errs or not seq_ok or jump or not m["v54"] or badmm:
                    problems.append({**rec,"errtxt":list(errs)[:3]})
            ctx.close()

    inter={}
    ctx=b.new_context(viewport={"width":1440,"height":900}); pg=ctx.new_page()
    pg.goto(f"{BASE}/index.html", wait_until="networkidle")
    pg.locator('#mmx-wsc-kb .mmb-tpill[data-sheet="wsc-s10"]').click(); pg.wait_for_timeout(300)
    badge=pg.locator('#mmx-wsc-kb .mmb-sheet.on a.mmb-qnum').first
    inter["wsc_badge_text"]=badge.inner_text()
    badge.click(); pg.wait_for_timeout(1200)
    inter["wsc_badge_jump"]=pg.evaluate("location.hash")
    tgt=inter["wsc_badge_jump"][1:]
    inter["wsc_badge_target_top"]=pg.evaluate(f"()=>{{const e=document.getElementById('{tgt}');return e?Math.round(e.getBoundingClientRect().top):null}}")
    pg.goto(f"{BASE}/creeds.html", wait_until="networkidle")
    pg.locator('#mmx-hc-kb .mmb-tpill[data-sheet="hc-ld2"]').click(); pg.wait_for_timeout(300)
    pg.locator('#mmx-hc-kb .mmb-sheet.on a.mmb-jump-orig').click(); pg.wait_for_timeout(1200)
    inter["hc_jump_hash"]=pg.evaluate("location.hash")
    inter["hc_ld2_open"]=pg.evaluate("document.getElementById('ld2')?.open===true")
    # TOC level buttons
    tocres={}
    for p in PAGES:
        pg.goto(f"{BASE}/{p}", wait_until="networkidle")
        res={}
        for lv in ("1","2","3"):
            pg.locator(f'.toclv button[data-lv="{lv}"]').click(); pg.wait_for_timeout(120)
            res[lv]=pg.evaluate("""()=>{const vis=l=>[...document.querySelectorAll('#tocList li.t'+l)].filter(x=>x.offsetParent!==null).length;return [vis(1),vis(2),vis(3)]}""")
        tocres[p]=res
    inter["toc_levels"]=tocres
    # screenshots desktop light
    pg.goto(f"{BASE}/index.html", wait_until="networkidle")
    pg.locator('#mmx-wsc-kb .mmb-tpill[data-sheet="wsc-s10"]').click(); pg.wait_for_timeout(300)
    el=pg.locator('#mmx-wsc-kb'); el.scroll_into_view_if_needed(); pg.wait_for_timeout(400)
    el.screenshot(path=f"{OUT}/01-wsc-2col-clean-light.png")
    pg.goto(f"{BASE}/creeds.html", wait_until="networkidle")
    el=pg.locator('#mmx-hc-kb'); el.scroll_into_view_if_needed(); pg.wait_for_timeout(400)
    el.screenshot(path=f"{OUT}/02-hc-3col-clean-light.png")
    pg.goto(f"{BASE}/compare.html", wait_until="networkidle")
    el=pg.locator('#dual-mindmap').locator('xpath=following-sibling::*[1]')
    try:
        el.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
        el.screenshot(path=f"{OUT}/06-compare-dual.png")
    except Exception as e: inter["dual_shot_err"]=str(e)
    ctx.close()

    ctx=b.new_context(viewport={"width":390,"height":844}); pg=ctx.new_page()
    pg.goto(f"{BASE}/index.html", wait_until="networkidle")
    el=pg.locator('#mmx-wsc-kb'); el.scroll_into_view_if_needed(); pg.wait_for_timeout(400)
    el.screenshot(path=f"{OUT}/03-mobile-390-wsc-hc-clean.png")
    inter["mobile_wsc_overflow"]=pg.evaluate("document.documentElement.scrollWidth>document.documentElement.clientWidth+1")
    inter["mobile_wsc_stage_scroll"]=pg.evaluate("""()=>{const s=document.querySelector('#mmx-wsc-kb .mmb-sheet.on .mmb-stage');return {scroll:s.scrollWidth,client:s.clientWidth}}""")
    pg.goto(f"{BASE}/creeds.html", wait_until="networkidle")
    el=pg.locator('#mmx-hc-kb'); el.scroll_into_view_if_needed(); pg.wait_for_timeout(400)
    el.screenshot(path=f"{OUT}/04-mobile-390-hc-clean.png")
    inter["mobile_hc_overflow"]=pg.evaluate("document.documentElement.scrollWidth>document.documentElement.clientWidth+1")
    inter["mobile_hc_stage_scroll"]=pg.evaluate("""()=>{const s=document.querySelector('#mmx-hc-kb .mmb-sheet.on .mmb-stage');return {scroll:s.scrollWidth,client:s.clientWidth}}""")
    ctx.close()
    b.close()
httpd.shutdown()
summary={"static":static,"loads":len(loads),"problems":len(problems),"problem_list":problems[:8],
 "overflow":sum(l["overflow"] for l in loads),"errs":sum(l["errs"] for l in loads),
 "seq_bad":sum(not l["seq_ok"] for l in loads),"jumps":sum(l["jump"] for l in loads),
 "mm_index":[l["mm"] for l in loads if l["page"]=="index.html"][:1],"mm_creeds":[l["mm"] for l in loads if l["page"]=="creeds.html"][:1],
 "interactions":inter}
json.dump(summary,open(f"{OUT}/qa_v54_report.json","w"),ensure_ascii=False,indent=1)
print(json.dumps(summary,ensure_ascii=False,indent=1))
