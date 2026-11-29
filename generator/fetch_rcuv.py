# -*- coding: utf-8 -*-
"""One-off: choose ≤LIMIT most-cited verses (whole references only) and fetch their
和合本修订版 text (BibleGateway RCU17SS) into data/rcuv_cache.json.  Stays inside the
HKBS free-quotation allowance: ≤1000 verses, no complete book, < half of the work."""
import sys,os,re,json,glob,time,html,collections,urllib.request,urllib.parse
sys.path.insert(0,os.path.dirname(__file__))
import bible,verses
LIMIT=int(os.environ.get('LIMIT','980'))
OSIS={'GEN':'Gen','EXO':'Exod','LEV':'Lev','NUM':'Num','DEU':'Deut','JOS':'Josh','JDG':'Judg','RUT':'Ruth','1SA':'1Sam','2SA':'2Sam','1KI':'1Kgs','2KI':'2Kgs','1CH':'1Chr','2CH':'2Chr','EZR':'Ezra','NEH':'Neh','EST':'Esth','JOB':'Job','PSA':'Ps','PRO':'Prov','ECC':'Eccl','SNG':'Song','ISA':'Isa','JER':'Jer','LAM':'Lam','EZK':'Ezek','DAN':'Dan','HOS':'Hos','JOL':'Joel','AMO':'Amos','OBA':'Obad','JON':'Jonah','MIC':'Mic','NAM':'Nah','HAB':'Hab','ZEP':'Zeph','HAG':'Hag','ZEC':'Zech','MAL':'Mal','MAT':'Matt','MRK':'Mark','LUK':'Luke','JHN':'John','ACT':'Acts','ROM':'Rom','1CO':'1Cor','2CO':'2Cor','GAL':'Gal','EPH':'Eph','PHP':'Phil','COL':'Col','1TH':'1Thess','2TH':'2Thess','1TI':'1Tim','2TI':'2Tim','TIT':'Titus','PHM':'Phlm','HEB':'Heb','JAS':'Jas','1PE':'1Pet','2PE':'2Pet','1JN':'1John','2JN':'2John','3JN':'3John','JUD':'Jude','REV':'Rev'}
REV={v:k for k,v in OSIS.items()}
def collect():
    freq=collections.Counter(); ids={}
    # commentary/creed pages weigh more than the long proof-text lists
    W={'index':6,'compare':6,'memory':6,'history':6,'atlas':6,'creeds':2,'wsc':3,'wcf':2,'wlc':1,'recite':0}
    for f in glob.glob(os.path.join(os.path.dirname(__file__),'..','docs','*.html')):
        pg=os.path.basename(f)[:-5]; s=open(f,encoding='utf-8').read(); s=s[s.find('<body'):]; s=re.sub(r'<span class="vr"[^>]*>(.*?)</span>',r'\1',s)
        def on(code,cvn):
            try: v=bible.verses_of(code,cvn,verses.vcount)
            except Exception: return None
            if not v or any(int(i.split('.')[2])>verses.vcount(i.split('.')[0],int(i.split('.')[1])) for i in v): return None
            k=bible.key(code,cvn); ids[k]=v; freq[k]+=W.get(pg,1); return None
        bible.link_html(s,on)
    return freq,ids
def choose(freq,ids):
    sel=set(); keys=sorted(freq,key=lambda k:(-freq[k]/len(ids[k])**.5,k))
    for k in keys:
        new=set(ids[k])-sel
        if len(sel)+len(new)<=LIMIT: sel|=new
    return sel
def fetch(vids):
    out={}
    vids=sorted(vids)
    for i in range(0,len(vids),20):
        chunk=vids[i:i+20]
        q=';'.join(f"{OSIS[c]} {ch}:{v}" for c,ch,v in (x.split('.') for x in chunk))
        url='https://www.biblegateway.com/passage/?'+urllib.parse.urlencode({'search':q,'version':'RCU17SS'})
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (study-site verse fetch; contact via GitHub)'})
        for t in range(3):
            try: s=urllib.request.urlopen(req,timeout=40).read().decode('utf-8'); break
            except Exception as e: print('retry',e); time.sleep(5)
        s=re.sub(r'<sup[^>]*class=[\'"](?:footnote|crossreference)[\'"][^>]*>.*?</sup>','',s,flags=re.S)
        s=re.sub(r'<sup class="versenum">.*?</sup>|<span class="chapternum">.*?</span>','',s,flags=re.S)
        s=re.sub(r'<h3.*?</h3>','',s,flags=re.S)
        for m in re.finditer(r'<span[^>]*class="text ([1-3]?[A-Za-z]+)-(\d+)-(\d+)"[^>]*>(.*?)</span>(?=\s*(?:<span|</p>|<br|</div>|</h|\s))',s,re.S):
            b,ch,v,txt=m.groups()
            if b not in REV: continue
            vid=f'{REV[b]}.{ch}.{v}'
            t=html.unescape(re.sub(r'<[^>]+>','',txt)).replace('\u3000',' ').strip()
            t=re.sub(r'\s+',' ',t)
            out[vid]=(out.get(vid,'')+t) if vid in out and t not in out[vid] else (out.get(vid) or t)
        print(i,len(out),flush=True); time.sleep(2)
    return out
if __name__=='__main__':
    freq,ids=collect(); sel=choose(freq,ids)
    print('refs',len(freq),'selected verses',len(sel))
    have=json.load(open(verses.RCUVC)) if os.path.exists(verses.RCUVC) else {}
    need=[v for v in sel if v not in have]
    got=fetch(need) if need else {}
    have.update(got)
    if len(sel)<500: raise SystemExit('selection suspiciously small (%d) — not pruning cache'%len(sel))
    have={k:v for k,v in have.items() if k in sel}
    miss=[v for v in sel if v not in have]
    print('fetched',len(got),'missing',len(miss),miss[:20])
    json.dump(dict(sorted(have.items())),open(verses.RCUVC,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
