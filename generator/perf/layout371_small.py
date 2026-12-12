# -*- coding: utf-8 -*-
"""v3.7.1 small layout QA: compare + wlc, 5 widths x light/dark, details expanded. Writes each load incrementally."""
import sys, json
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:18737/'
outp=sys.argv[2] if len(sys.argv)>2 else '/workspace/perf/v371/layout.json'
WS=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [360,390,414,768,1440]
PM=[('aurora','light'),('nord','dark')]
PAGES=sys.argv[4].split(',') if len(sys.argv)>4 else ['compare','wlc']
JSONL=outp+'.jsonl'
open(JSONL,'w').close()
EXPAND='''() => {
  if (window.__hydrateAll) try{__hydrateAll()}catch(e){}
  document.querySelectorAll('.lz').forEach(z=>{ if(window.__hydrate) try{__hydrate(z)}catch(e){} });
  document.querySelectorAll('details').forEach(d=>{ if(d.id!=='src-foot' || true) d.open=true; });
  document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'));
}'''
CHECK='''() => {
  const de=document.documentElement, cw=de.clientWidth;
  const sw=Math.max(de.scrollWidth, document.body.scrollWidth);
  const bad=[];
  const clipped=el=>{let p=el.parentElement;while(p&&p!==document.body&&p!==de){const s=getComputedStyle(p);if(/(auto|hidden|scroll|clip)/.test(s.overflowX))return true;p=p.parentElement;}return false;};
  for (const el of document.querySelectorAll('body *')) {
    if (el.ownerSVGElement || el.closest('svg')) continue;
    const st=getComputedStyle(el); if (st.display==='none'||st.visibility==='hidden') continue;
    const r=el.getBoundingClientRect(); if (r.width<2||r.height<2) continue;
    if (r.right>cw+2 && r.left<cw && !clipped(el)) { bad.push((el.id?'#'+el.id:'')+'.'+(typeof el.className==='string'?el.className:'')+'/'+el.tagName+' r='+Math.round(r.right)); if(bad.length>10) break; }
  }
  // scales-specific
  let sc=null; const box=document.getElementById('scales');
  if (box) {
    const rows=[...document.querySelectorAll('.sc-row')];
    const ticks=[...document.querySelectorAll('.sc-tick')];
    let tickOut=0, tickInvis=0;
    for (const t of ticks){ const b=t.parentElement.getBoundingClientRect(), r=t.getBoundingClientRect();
      if (r.left<b.left-1||r.right>b.right+1) tickOut++; if (r.width<3) tickInvis++; }
    let rowOut=rows.filter(x=>{const r=x.getBoundingClientRect();return r.right>cw+1||r.left<-1}).length;
    let posOut=[...document.querySelectorAll('.sc-pos')].filter(x=>{const r=x.getBoundingClientRect();return r.right>cw+1}).length;
    sc={rows:rows.length, tracks:document.querySelectorAll('.sc-track').length, ticks:ticks.length,
        tickLinks:ticks.filter(t=>t.tagName==='A'&&/^(wcf|wlc|wsc)\.html#[cq]\d+$/.test(t.getAttribute('href'))).length,
        posLinks:[...document.querySelectorAll('.sc-pos a')].length,
        tickOut, tickInvis, rowOut, posOut, mxCards:!!document.getElementById('mxcards'),
        barW: Math.round(document.querySelector('.sc-bar').getBoundingClientRect().width)};
  }
  return {ov: sw-cw, bad, sc};
}'''
rows=[]; loads=0
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for w in WS:
    for pal,md in PM:
      for page in PAGES:
        ctx=b.new_context(viewport={'width':w,'height':844 if w<500 else 900})
        ctx.add_init_script(f"localStorage.setItem('wsg_palette',JSON.stringify('{pal}'));localStorage.setItem('wsg_mode',JSON.stringify('{md}'));")
        pg=ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)[:120]))
        pg.goto(base+page+'.html',wait_until='load',timeout=90000); loads+=1
        pg.wait_for_timeout(300)
        h=pg.evaluate('document.documentElement.scrollHeight')
        for y in range(0,h,700): pg.evaluate(f'scrollTo(0,{y})'); pg.wait_for_timeout(40)
        pg.evaluate(EXPAND); pg.wait_for_timeout(500)
        r=pg.evaluate(CHECK)
        rows.append({'w':w,'pal':pal,'md':md,'page':page,**r,'errs':errs[:3]})
        open(JSONL,'a').write(json.dumps(rows[-1],ensure_ascii=False)+'\n')
        print('done',loads,w,pal,md,page,'ov',r['ov'],'bad',len(r['bad']),'errs',len(errs),flush=True)
        ctx.close()
  b.close()
import os; os.makedirs(os.path.dirname(outp),exist_ok=True)
json.dump({'loads':loads,'rows':rows},open(outp,'w'),ensure_ascii=False,indent=1)
probs=[r for r in rows if r['ov']>1 or r['bad'] or r['errs']]
print('loads',loads,'problems',len(probs))
for r in probs[:20]: print(' ',r['w'],r['pal'],r['md'],r['page'],r['ov'],r['bad'][:4],r['errs'])
for r in rows:
  if r['sc']: print(' scales',r['w'],r['pal'],r['md'],r['sc'])
