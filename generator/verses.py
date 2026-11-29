# -*- coding: utf-8 -*-
"""v3.4 verse store: per-page lazy JSON for scripture popovers.
CUV 1919 (public domain; dataset Ezra-Zhao/bible-cuv-dataset, CC BY 4.0) for every verse;
RCUV (和合本修订版, © HKBS) only for the verses in rcuv_cache.json — kept within HKBS's
free-quotation allowance (≤1000 verses, no complete book, < half of the work)."""
import json,os,re,glob
import bible
HERE=os.path.dirname(os.path.abspath(__file__))
CUVC=os.path.join(HERE,'data','cuv_cache.json')
RCUVC=os.path.join(HERE,'data','rcuv_cache.json')
VC=os.path.join(HERE,'data','vcount.json')
FULL='/workspace/cuvdata/data/books'
FILE={'MRK':'MAR'}
_cuv=json.load(open(CUVC)) if os.path.exists(CUVC) else {}
_rcuv=json.load(open(RCUVC)) if os.path.exists(RCUVC) else {}
_vc=json.load(open(VC)) if os.path.exists(VC) else {}
_full=None
def _load_full():
    global _full
    if _full is None:
        _full={}
        for f in glob.glob(FULL+'/*.jsonl'):
            for l in open(f,encoding='utf-8'):
                d=json.loads(l); c=d['book_code']; c={'MAR':'MRK'}.get(c,c)
                _full[f"{c}.{d['chapter']}.{d['verse']}"]=d['text']
                k=f"{c}.{d['chapter']}"; _vc[k]=max(_vc.get(k,0),d['verse'])
    return _full
def vcount(code,ch):
    k=f'{code}.{ch}'
    if k not in _vc and os.path.isdir(FULL): _load_full()
    return _vc.get(k,0)
def cuv(vid):
    if vid not in _cuv and os.path.isdir(FULL):
        t=_load_full().get(vid)
        if t: _cuv[vid]=t
    return _cuv.get(vid)
UNRES=[]
class Page:
    def __init__(self,fn): self.fn=fn; self.refs={}; self.n=0; self.R={}; self.C={}
    def on_ref(self,code,cvn):
        try: ids=bible.verses_of(code,cvn,vcount)
        except Exception: ids=[]
        if not ids or len(ids)>60 or any(int(i.split('.')[2])>vcount(i.split('.')[0],int(i.split('.')[1])) for i in ids) or not all(cuv(i) for i in ids):
            UNRES.append((self.fn,bible.CN.get(code,code),cvn)); return None
        k=bible.key(code,cvn); self.n+=1
        if k not in self.refs:
            rc=all(i in _rcuv for i in ids)
            D=self.R if rc else self.C
            for i in ids: D[i]=_rcuv[i] if rc else cuv(i)
            self.refs[k]=[bible.CN[code]+' '+cvn,1 if rc else 0,ids]
        return k
def link(fn,body):
    pg=Page(fn)
    body=bible.link_html(body,pg.on_ref)
    name=fn[:-5]
    d=os.path.join(HERE,'..','docs','assets','verses'); os.makedirs(d,exist_ok=True)
    # shared per-book shards (only verses actually referenced on the site); cached across pages
    reg=os.path.join(HERE,'data','verse_refs.json')
    R=json.load(open(reg)) if os.path.exists(reg) else {}
    touched=set()
    for k,(t,r,ids) in pg.refs.items():
        b=k.split('.')[0]
        if k not in R.setdefault(b,{}): R[b][k]=[t,r,ids]; touched.add(b)
    for b in touched:
        out={'refs':{},'R':{},'C':{}}
        for k,(t,r,ids) in R[b].items():
            out['refs'][k]=[t,r,[i.split('.',1)[1].replace('.',':') for i in ids]]
            for i in ids:
                vv=i.split('.',1)[1]
                if r: out['R'][vv]=_rcuv[i]
                else: out['C'][vv]=cuv(i)
        json.dump(out,open(os.path.join(d,b+'.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    json.dump(R,open(reg,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    save()
    rep=os.path.join(HERE,'data','verse_report.json')
    r=json.load(open(rep)) if os.path.exists(rep) else {}
    r[name]={'refs':pg.n,'unique':len(pg.refs),'unresolved':[u[1]+u[2] for u in UNRES if u[0]==fn]}
    json.dump(r,open(rep,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    return body
def save():
    json.dump(dict(sorted(_cuv.items())),open(CUVC,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    json.dump(dict(sorted(_vc.items())),open(VC,'w',encoding='utf-8'),separators=(',',':'))
