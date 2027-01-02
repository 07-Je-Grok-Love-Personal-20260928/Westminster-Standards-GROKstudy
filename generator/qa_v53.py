#!/usr/bin/env python3
"""v5.3 full-site structure / TOC / layout QA."""
import json, os, threading, http.server, socketserver, re, glob, collections
from playwright.sync_api import sync_playwright

ROOT = "/workspace/Westminster-Standards-GROKstudy/docs"
OUT = "/workspace/perf/v53"
os.makedirs(OUT, exist_ok=True)
PAGES = ["index.html","wlc.html","wcf.html","ws.html","covenant.html","compare.html","creeds.html","history.html","atlas.html","recite.html","memory.html","guide.html","sources.html"]

class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self,*a): pass
httpd = socketserver.TCPServer(("127.0.0.1",0), Q)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
BASE=f"http://127.0.0.1:{port}"

# static checks
static={"dup_ids":{}, "mark_strip":0, "stars":0, "toc_check":0, "qa_meta_open":0, "qa_meta":0}
for p in PAGES:
    s=open(os.path.join(ROOT,p)).read()
    main=s[s.find("<main"):s.find("</main>")]
    c=collections.Counter(re.findall(r'\bid="([^"]+)"', s))
    d=[k for k,v in c.items() if v>1 and not re.match(r'^(L-|A$|B$|C$|D$|E$|[A-Z]-)', k)]
    if d: static["dup_ids"][p]=d
    static["mark_strip"]+=len(re.findall(r'class="[^"]*mark-strip', main))
    static["stars"]+=re.sub(r'<[^>]+>','',main).count("☆")
    static["toc_check"]+=s.count("✅")
    static["qa_meta"]+=len(re.findall(r'<details class="qa-meta"', s))
    static["qa_meta_open"]+=len(re.findall(r'<details class="qa-meta"[^>]*\sopen', s))

VPS=[("d1440",1440,900),("t768",768,1024),("m390",390,844),("m360",360,800)]
loads=[]; problems=[]
CN='零一二三四五六七八九十'
def cn(n):
    if n<=10: return CN[n]
    if n<20: return '十'+CN[n-10]
    return CN[n//10]+'十'+(CN[n%10] if n%10 else '')

with sync_playwright() as pw:
    b=pw.chromium.launch()
    for vpn,w,h in VPS:
        for theme in ("light","dark"):
            ctx=b.new_context(viewport={"width":w,"height":h})
            ctx.add_init_script(f"try{{localStorage.setItem('wsg_mode', JSON.stringify('{theme}'))}}catch(e){{}}")
            pg=ctx.new_page()
            errs=[]
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
            for p in PAGES:
                errs.clear()
                pg.goto(f"{BASE}/{p}", wait_until="networkidle")
                pg.wait_for_timeout(250)
                # expand all qa-meta + details for expanded-state check
                pg.evaluate("document.querySelectorAll('details.qa-meta, details.discuss, details.grp').forEach(d=>{d.open=true})")
                # hydrate lazy blocks by scrolling
                pg.evaluate("""async()=>{const H=document.body.scrollHeight;for(let y=0;y<H;y+=Math.max(600,innerHeight)){scrollTo(0,y);await new Promise(r=>setTimeout(r,30))}scrollTo(0,0)}""")
                pg.wait_for_timeout(200)
                m=pg.evaluate("""()=>{
                  const de=document.documentElement;
                  const td=JSON.parse(document.getElementById('tocData').textContent);
                  return {sw:de.scrollWidth, cw:de.clientWidth, theme:de.dataset.theme, pal:de.dataset.palette,
                          v53:document.body.innerText.includes('v5.3'), toc:td};
                }""")
                toc=m["toc"]
                # numbering checks
                nums=[(it[3] if len(it)>3 else '') for it in toc if it[0]==1]
                numbered=[n for n in nums if n]
                expect=[cn(i) for i in range(1,len(numbered)+1)]
                seq_ok = numbered==expect
                prev=0; jump=False
                for it in toc:
                    if it[0]>prev+1: jump=True
                    prev=it[0]
                ids_missing=pg.evaluate("(ids)=>ids.filter(i=>!document.getElementById(i))", [it[1] for it in toc])
                rec={"vp":vpn,"theme":theme,"page":p,"overflow":m["sw"]>m["cw"]+1,"sw":m["sw"],"cw":m["cw"],
                     "errs":len(errs),"seq_ok":seq_ok,"jump":jump,"toc_missing":ids_missing,"v53":m["v53"],"pal":m["pal"],"dtheme":m["theme"]}
                loads.append(rec)
                if rec["overflow"] or errs or not seq_ok or jump or ids_missing or not m["v53"]:
                    problems.append({**rec,"errtxt":list(errs)[:3]})
            ctx.close()

    # interaction checks on desktop
    inter={}
    ctx=b.new_context(viewport={"width":1440,"height":900})
    pg=ctx.new_page()
    for p in PAGES:
        pg.goto(f"{BASE}/{p}", wait_until="networkidle")
        res={}
        for lv in ("1","2","3","9"):
            btn=pg.locator(f'.toclv button[data-lv="{lv}"]')
            if not btn.is_visible():
                pg.locator('#tocBtn').click(); pg.wait_for_timeout(200)
            btn.click(); pg.wait_for_timeout(150)
            res[lv]=pg.evaluate("""()=>{const vis=l=>[...document.querySelectorAll('#tocList li.t'+l)].filter(x=>x.offsetParent!==null).length;return [vis(1),vis(2),vis(3)]}""")
        inter[p]=res
    # index structure
    pg.goto(f"{BASE}/index.html", wait_until="networkidle")
    inter["index_parts"]=pg.evaluate("""()=>[...document.querySelectorAll('.part')].map(e=>(e.querySelector('.hn')?.textContent||'')+'：'+e.querySelector('.pt').textContent)""")
    inter["index_order_ok"]=pg.evaluate("""()=>{const a=document.getElementById('wsc-mindmap'),g=document.getElementById('p-guide');return !!(a&&g&&(a.compareDocumentPosition(g)&4)&&a.classList.contains('part'))}""")
    # TOC click on 三：思维导图 scrolls correctly and heading not hidden under top nav
    pg.locator('#tocList a[href="#wsc-mindmap"]').click(); pg.wait_for_timeout(900)
    inter["toc_click_mindmap"]=pg.evaluate("""()=>{const r=document.getElementById('wsc-mindmap').getBoundingClientRect();const top=document.querySelector('.top, header, .topbar');const th=top?top.getBoundingClientRect().bottom:0;return {top:Math.round(r.top), navBottom:Math.round(th), ok:r.top>=th-1 && r.top<innerHeight/2}}""")
    # top nav click reliability: open WS group and click 1.2
    nav=pg.evaluate("""()=>{const as=[...document.querySelectorAll('a[href="wlc.html"]')].filter(a=>a.offsetParent!==null);return as.length}""")
    inter["nav_visible_wlc_links"]=nav
    ctx.close()

    # top nav on desktop: click group then item
    ctx=b.new_context(viewport={"width":1440,"height":900})
    pg=ctx.new_page()
    pg.goto(f"{BASE}/index.html", wait_until="networkidle")
    try:
        grp=pg.locator('.topnav .ng, nav .ng, .navgrp').first
        inter["nav_groups"]=pg.evaluate("document.querySelectorAll('.ng, .navgrp, .tn-g').length")
    except Exception as e:
        inter["nav_err"]=str(e)
    ctx.close()

    # screenshots
    ctx=b.new_context(viewport={"width":1440,"height":900})
    pg=ctx.new_page()
    pg.goto(f"{BASE}/index.html", wait_until="networkidle")
    pg.locator('.toclv button[data-lv="2"]').click(); pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('wsc-mindmap').scrollIntoView()")
    pg.evaluate("scrollBy(0,-160)")
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/01-index-toc-mindmap-level1.png")
    pg.goto(f"{BASE}/creeds.html", wait_until="networkidle")
    pg.locator('.toclv button[data-lv="3"]').click(); pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('hc').scrollIntoView()")
    pg.evaluate("scrollBy(0,-120)")
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/02-creeds-toc-3level.png")
    ctx.close()

    ctx=b.new_context(viewport={"width":390,"height":844})
    pg=ctx.new_page()
    pg.goto(f"{BASE}/index.html#wsc-mindmap", wait_until="networkidle")
    pg.wait_for_timeout(900)
    inter["mobile_anchor"]=pg.evaluate("""()=>{const r=document.getElementById('wsc-mindmap').getBoundingClientRect();const top=document.querySelector('.top, header, .topbar');const th=top?top.getBoundingClientRect().bottom:0;return {top:Math.round(r.top), navBottom:Math.round(th), ok:r.top>=th-1}}""")
    pg.screenshot(path=f"{OUT}/03-mobile-390-mindmap-anchor.png")
    # mobile top nav click
    try:
        pg.locator('#tocBtn').click(); pg.wait_for_timeout(400)
        pg.screenshot(path=f"{OUT}/04-mobile-390-toc.png")
    except Exception as e:
        inter["mobile_toc_err"]=str(e)
    ctx.close()
    b.close()
httpd.shutdown()

summary={"static":static,"loads":len(loads),"problems":problems,
         "overflow":sum(1 for l in loads if l["overflow"]),"errs":sum(l["errs"] for l in loads),
         "seq_bad":sum(1 for l in loads if not l["seq_ok"]),"jumps":sum(1 for l in loads if l["jump"]),
         "palettes":sorted(set(l["pal"] for l in loads)),"themes":sorted(set(l["dtheme"] for l in loads)),
         "interactions":inter}
json.dump(summary, open(f"{OUT}/qa_v53_report.json","w"), ensure_ascii=False, indent=1)
print(json.dumps({k:v for k,v in summary.items() if k!="problems"}, ensure_ascii=False, indent=1))
print("problems:", len(problems))
for p in problems[:10]: print(p)
