# -*- coding: utf-8 -*-
"""v3.7.1: compare scales click-through + overflow, WLC discussion blocks."""
import sys, json
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:18737/'
res={}
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for w in [360,390,414,768,1440]:
    for compact in ([False,True] if w<=420 else [False]):
      ctx=b.new_context(viewport={'width':w,'height':844 if w<500 else 900})
      pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:100]))
      pg.goto(base+'compare.html',wait_until='load'); pg.wait_for_timeout(400)
      if compact:
        pg.evaluate("document.documentElement.classList.add('compact')")
      pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true); if(window.__hydrateAll) try{__hydrateAll()}catch(e){}")
      pg.locator('#scales').scroll_into_view_if_needed(); pg.wait_for_timeout(600)
      m=pg.evaluate('''() => {const cw=document.documentElement.clientWidth; const S=document.querySelector('.scales');
        const els=[...S.querySelectorAll('*')]; const out=els.filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.right>cw+1||r.left<-1)}).length;
        const bars=[...S.querySelectorAll('.sc-bar')].map(b=>b.getBoundingClientRect());
        return {overflow:document.documentElement.scrollWidth-cw, scaleElsOutside:out, rows:S.querySelectorAll('.sc-row').length,
          minBarW:Math.round(Math.min(...bars.map(b=>b.width))), scalesLeft:Math.round(S.getBoundingClientRect().left), scalesRight:Math.round(S.getBoundingClientRect().right), cw,
          tocHasScales: !!document.querySelector('#toc a[href="#scales"], .toc a[href="#scales"]')} }''')
      pg.screenshot(path=f'/workspace/perf/v371/compare-scales-{w}{"-compact" if compact else ""}.png')
      m['errs']=errs; res[f'{w}{"c" if compact else ""}']=m
      ctx.close()
  # click-through every tick and pos link target existence
  ctx=b.new_context(viewport={'width':390,'height':844}); pg=ctx.new_page()
  pg.goto(base+'compare.html',wait_until='load')
  hrefs=pg.evaluate("[...document.querySelectorAll('.scales a')].map(a=>a.getAttribute('href'))")
  tg={}
  for h in sorted(set(hrefs)):
    f,frag=h.split('#')
    if f not in tg:
      t=ctx.new_page(); t.goto(base+f,wait_until='load'); t.wait_for_timeout(300); tg[f]=t
    ok=tg[f].evaluate("(id)=>{const e=window.__findId?__findId(id):document.getElementById(id); return !!e}", frag)
    if not ok: res.setdefault('missingTargets',[]).append(h)
  res['scaleLinks']=len(hrefs); res['uniqueTargets']=len(set(hrefs))
  # real click on a tick and a pos link
  pg.goto(base+'compare.html',wait_until='load'); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
  t=pg.locator('.sc-row#sc10 .sc-tick.sc-wlc'); t.scroll_into_view_if_needed(); t.click(); pg.wait_for_timeout(1200)
  res['tickClick']=[pg.url, pg.evaluate("(()=>{const e=document.getElementById(location.hash.slice(1)); if(!e) return null; const r=e.getBoundingClientRect(); return {top:Math.round(r.top), text:e.textContent.trim().slice(0,30)}})()")]
  pg.goto(base+'compare.html',wait_until='load')
  t=pg.locator('.sc-row#sc6 .sc-pos a[href="wsc.html#q20"]'); t.scroll_into_view_if_needed(); t.click(); pg.wait_for_timeout(1200)
  res['posClick']=[pg.url, pg.evaluate("(()=>{const e=document.getElementById(location.hash.slice(1)); if(!e) return null; const r=e.getBoundingClientRect(); return {top:Math.round(r.top), text:e.textContent.trim().slice(0,30)}})()")]
  # WLC discussion groups
  pg.goto(base+'wlc.html',wait_until='load'); pg.wait_for_timeout(400)
  pg.evaluate("if(window.__hydrateAll) try{__hydrateAll()}catch(e){}")
  pg.wait_for_timeout(800)
  res['wlcGroups']=pg.evaluate('''() => [...document.querySelectorAll('details.grp')].map(g=>{const sec=g.closest('section'); const d=sec.querySelector('details.discuss');
     return [g.querySelector('summary').textContent.trim(), d? d.querySelectorAll('details.dq').length : 0]})''')
  for gid in ['g12','g61']:
    d=pg.locator(f'#{gid} ~ details.discuss, section:has(#{gid}) details.discuss').first
    d.scroll_into_view_if_needed(); d.locator(':scope > summary').click(); pg.wait_for_timeout(300)
    d.locator('details.dq summary').first.click(); pg.wait_for_timeout(300)
    res['open_'+gid]=d.evaluate("e=>({open:e.open, text:e.textContent.replace(/\\s+/g,' ').slice(0,400)})")
    pg.screenshot(path=f'/workspace/perf/v371/wlc-{gid}-discuss-390.png')
  b.close()
print(json.dumps(res,ensure_ascii=False,indent=1))
