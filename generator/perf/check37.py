# -*- coding: utf-8 -*-
"""v3.7 feature QA: question width, discuss, toolbar, plan, band, glossary, compact, scales."""
import sys, json
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:18737/'
WS=[360,390,414,768,1440]
PAGES=['index','history','atlas','wcf','wlc','wsc','compare','recite','memory','creeds','sources']
out=[]; loads=0
JS_QWIDTH='''() => {
  const bad=[];
  for (const q of document.querySelectorAll('.qa .q')) {
    const row=q.getBoundingClientRect().width;
    const qt=q.querySelector('.qt'); if(!qt) continue;
    const tw=qt.getBoundingClientRect().width;
    if (row>100 && tw/row < 0.70) bad.push({id:q.closest('.qa')?.id, row:Math.round(row), tw:Math.round(tw), pct:+(tw/row).toFixed(2)});
  }
  return bad.slice(0,8);
}'''
JS_FEAT='''() => {
  const r={};
  r.discuss=document.querySelectorAll('.discuss').length;
  r.qannot=document.querySelectorAll('.qannot').length;
  r.creedx=document.querySelectorAll('.creed-x').length;
  r.aband=!!document.getElementById('aband');
  r.scales=!!document.getElementById('scales');
  r.mxcards=!!document.getElementById('mxcards');
  r.plan=!!document.getElementById('memoPlan');
  r.glossary=!!document.getElementById('glossary');
  r.glossData=!!document.getElementById('glossData');
  r.rbar=!!document.getElementById('rbar');
  r.rMore=!!document.getElementById('rMore');
  const bar=document.getElementById('rbar');
  r.rbarH=bar?Math.round(bar.getBoundingClientRect().height):null;
  r.routes=document.querySelectorAll('.route').length;
  r.compactBtn=!!document.querySelector('[data-opt=compact]');
  r.tocL1=!!document.querySelector('[data-tc=l1]');
  r.overflow=document.documentElement.scrollWidth-innerWidth;
  return r;
}'''
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
  for w in WS:
    for page in PAGES:
      ctx=b.new_context(viewport={'width':w,'height':844 if w<500 else 900})
      ctx.add_init_script("localStorage.setItem('wsg_palette',JSON.stringify('aurora'));localStorage.setItem('wsg_mode',JSON.stringify('light'));")
      pg=ctx.new_page(); errs=[]
      pg.on('pageerror',lambda e:errs.append(str(e)[:120]))
      pg.goto(base+page+'.html',wait_until='load',timeout=90000); loads+=1
      pg.wait_for_timeout(400)
      # hydrate some
      pg.evaluate("window.scrollTo(0, document.body.scrollHeight/3)")
      pg.wait_for_timeout(300)
      feat=pg.evaluate(JS_FEAT)
      qw=[]
      if page in ('wsc','wlc','recite') and w<=414:
        # open first few details
        pg.evaluate('''() => {document.querySelectorAll('details.grp').forEach((d,i)=>{if(i<3)d.open=true});
          document.querySelectorAll('.lz').forEach((z,i)=>{if(i<5 && window.hydrate) try{hydrate(z)}catch(e){}});
        }''')
        pg.wait_for_timeout(500)
        qw=pg.evaluate(JS_QWIDTH)
      # compact toggle on phone
      if w<=420 and page=='index':
        pg.click('#themeBtn'); pg.wait_for_timeout(200)
        pg.click('[data-opt=compact]'); pg.wait_for_timeout(200)
        feat['compactOn']=pg.evaluate("document.documentElement.classList.contains('compact')")
      # recite toolbar height after collapse
      if page=='recite' and w<=414:
        pg.evaluate('''() => {
          const m=document.getElementById('rMore'); const x=document.getElementById('rExtra');
          if(m&&x){m.setAttribute('aria-expanded','false'); x.hidden=true;}
        }''')
        feat['rbarCollapsedH']=pg.evaluate("Math.round(document.getElementById('rbar').getBoundingClientRect().height)")
      # assembly click
      if page=='history' and w==390:
        pg.click('.aband-n'); pg.wait_for_timeout(400)
        feat['abandOn']=pg.evaluate("document.querySelectorAll('.aband-n.on,.tl .ev.on').length")
      # glossary click
      if page=='wcf' and w==390:
        feat['glossClick']=pg.evaluate('''() => {
          const t=document.querySelector('.c-term[data-gloss]'); if(!t) return 'none';
          t.click(); return !!document.querySelector('.gloss-pop');
        }''')
      out.append({'w':w,'page':page,'feat':feat,'qwidth':qw,'errs':errs[:3]})
      ctx.close()
  b.close()
Path='/workspace/Westminster-Standards-GROKstudy/generator/perf'
import os
os.makedirs('/workspace/perf/v37', exist_ok=True)
json.dump({'loads':loads,'rows':out}, open('/workspace/perf/v37/feat.json','w'), ensure_ascii=False, indent=1)
# summary
bad_qw=[r for r in out if r['qwidth']]
ov=[r for r in out if r['feat'].get('overflow',0)>1]
print('loads',loads)
print('qwidth_problems',len(bad_qw), bad_qw[:3])
print('overflow',len(ov), ov[:3])
print('recite collapsed', [(r['w'],r['feat'].get('rbarCollapsedH'),r['feat'].get('rbarH')) for r in out if r['page']=='recite' and r['w']<=414])
print('discuss sample', [(r['page'],r['feat'].get('discuss')) for r in out if r['w']==390 and r['page'] in ('wcf','wsc','wlc','compare','creeds','history')])
print('compact', [r['feat'].get('compactOn') for r in out if 'compactOn' in r['feat']])
print('aband', [r['feat'].get('abandOn') for r in out if 'abandOn' in r['feat']])
print('gloss', [r['feat'].get('glossClick') for r in out if 'glossClick' in r['feat']])
print('errs', sum(len(r['errs']) for r in out))
