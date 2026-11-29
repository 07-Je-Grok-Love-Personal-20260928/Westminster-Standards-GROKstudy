"""v3.5 icon-memory-map QA: widths (default 320,360,390) x palettes x light/dark x pages; every map x 5 modes (+ group mode with all groups open).
Viewports: 320x568 (iPhone SE 1), 360x740, 390x844. Resumable jsonl in /workspace/perf/v35/mm_{tag}.jsonl"""
import sys,json,os,re
from playwright.sync_api import sync_playwright
sys.path.insert(0,os.path.dirname(__file__))
from mmjs import MMJS
WS=[int(x) for x in sys.argv[1].split(',')]; base=sys.argv[2]; tag=sys.argv[3]
VH={320:568,360:740,390:844}
PAGES=os.environ.get('PAGES','index,history,atlas,wcf,wlc,wsc,compare,recite,memory,creeds').split(',')
PALS=os.environ.get('PALS','aurora,jade,crimson,ocean,sunset,parchment,ink,sakura,royal,nord,prism,meadow').split(',')
f=f'/workspace/perf/v35/mm_{tag}.jsonl'; DONE=set()
if os.path.exists(f):
    for l in open(f): r=json.loads(l); DONE.add((r['w'],r['pal'],r['md']))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for w in WS:
        for pal in PALS:
            for md in ('light','dark'):
                if (w,pal,md) in DONE: continue
                ctx=b.new_context(viewport={'width':w,'height':VH.get(w,844)},has_touch=True,is_mobile=True,device_scale_factor=2)
                ctx.route(re.compile(r'openstreetmap|arcgisonline|opentopomap|autonavi|earthdata|cyclosm'),lambda r:r.abort())
                ctx.add_init_script(f"localStorage.setItem('wsg_palette',JSON.stringify('{pal}'));localStorage.setItem('wsg_mode',JSON.stringify('{md}'))")
                rows=[]
                for n in PAGES:
                    x=ctx.new_page(); errs=[]
                    x.on('pageerror',lambda e:errs.append('PE '+str(e)[:140]))
                    x.goto(base+n+'.html',wait_until='load',timeout=90000); x.wait_for_timeout(300)
                    try: res=x.evaluate(MMJS,{'grp':False}); res2=x.evaluate(MMJS,{'grp':True,'only':['grp']})
                    except Exception as e: res=[{'map':'?','mode':'?','o':['fail '+str(e)[:120]]}]; res2=[]
                    for q in res2: q['mode']='grp-open'
                    # tap test: first tile of the first mode navigates to its target and pulses
                    try:
                        nav=x.evaluate('''async()=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));const m=document.querySelector('.mm');m.querySelector('.mm-tab').click();await sl(50);
                          const ts=[...m.querySelectorAll('.mm-p:not([hidden]) a[href]')];const t=ts[Math.floor(ts.length/2)];const h=t.getAttribute('href');t.scrollIntoView({block:'center',behavior:'instant'});await sl(50);
                          if(!h.startsWith('#'))t.addEventListener('click',e=>e.preventDefault(),{once:true});t.click();const pulsed=t.classList.contains('tap')||document.documentElement.classList.contains('no-motion');await sl(2400);
                          if(!h.startsWith('#'))return {h,ok:!!t.href,pulsed,cross:1};
                          const el=document.getElementById(decodeURIComponent(h.slice(1)));if(!el)return {h,ok:false,why:'missing',pulsed};const r=el.getBoundingClientRect();
                          return {h,ok:r.top>-2&&r.top<innerHeight*0.6||(r.top<0&&r.bottom>60),top:Math.round(r.top),pulsed}}''')
                    except Exception as e: nav={'ok':False,'why':str(e)[:100]}
                    rows.append(dict(page=n,w=w,pal=pal,md=md,maps=res+res2,nav=nav,errs=errs)); x.close()
                ctx.close()
                with open(f,'a') as fh:
                    for r in rows: fh.write(json.dumps(r,ensure_ascii=False)+'\n')
                print(tag,w,pal,md,'done',flush=True)
    b.close()
