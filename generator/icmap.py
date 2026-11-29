"""v3.5 icon memory maps (图标记忆地图): one reusable renderer + per-module data builders.
Every label is derived from the site's own data (standards.json, cci_struct.json, content_*.py)
or is a short paraphrase of an existing heading; nothing here adds new historical/doctrinal claims."""
import re, json, os, html as _h
esc=lambda s:_h.escape(str(s),quote=True)
_D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
D=json.load(open(os.path.join(_D,'standards.json')))
C=json.load(open(os.path.join(_D,'cci_struct.json')))
from common import CATS
CC={k:f'var(--c-{k})' for k in CATS}

# ---------------------------------------------------------------- renderer
# A map = items (tiles) + 5 mode specs.  Only the first mode is rendered as HTML; the others are
# described in a compact JSON block and rendered by app.js on first tab click (keeps pages light).
# item keys: h href, n number/label, e emoji, s short label, f full title, c colour, k keyword, dk/kp/kt memo keys
# mode spec: dict(k=kind[fit|mini|full|kw|grp|bands], i=[idx] (default all), g=[(name,sub,colour,[idx],emoji)], arr=1, bc=1 (band colour on tiles))
def _ix(i,n): return i if n<=40 else int(i*36/n)
def _tile(it,i,n,kind,c=None):
    st=f'--c:{c or it["c"]};--i:{_ix(i,n)}'
    if kind=='kw': return f'<a class="mm-kw" href="{esc(it["h"])}" style="{st}"><b>{esc(it["n"])}</b><span>{esc(it["k"])}</span></a>'
    e=f' data-e="{esc(it["e"])}"' if it.get('e') and kind in('fit','mini') else ''
    k=(f' data-k="{esc(it["dk"])}"' if it.get('dk') else '')+(f' data-kp="{esc(it["kp"])}" data-kt="{it["kt"]}"' if it.get('kp') else '')
    tt='' if kind=='full' else f' title="{esc(str(it["n"])+" "+(it.get("f") or it.get("s","")))}"'
    if kind=='fit': inner=f'<b>{esc(it["n"])}</b><small>{esc(it["s"])}</small>'; cl='mt'
    elif kind=='mini': inner=f'<b>{esc(it["n"])}</b>'; cl='mt mi'+(' me' if e else '')
    else: inner=f'<b>{esc(it["n"])}</b><span>{esc(it.get("f") or it["s"])}</span>'; cl='mt mf'
    return f'<a class="{cl}" href="{esc(it["h"])}" style="{st}"{e}{k}{tt}>{inner}</a>'
def _grid(items,idx,kind,c=None,cls=''):
    n=len(idx); w='mm-kws' if kind=='kw' else f'mm-g mm-{kind}'
    return f'<div class="{w}{(" "+cls) if cls else ""}">'+''.join(_tile(items[j],i,n,kind,c) for i,j in enumerate(idx))+'</div>'
def render(spec,items):
    k=spec['k']; idx=spec.get('i') or list(range(len(items)))
    if k in('fit','mini','full','kw'): return _grid(items,idx,k,cls=spec.get('cls',''))
    if k=='grp':
        G=spec['g']; n=len(G)
        return '<div class="mm-grp">'+''.join(f'<details class="mm-gd" style="--c:{c};--i:{_ix(i,n)}"><summary><i aria-hidden="true">{e}</i><b>{esc(nm)}</b><small>{esc(sub)}</small></summary>'+_grid(items,ix,spec.get('ik','mini'))+'</details>' for i,(nm,sub,c,ix,e) in enumerate(G))+'</div>'
    out=[]
    for j,(nm,sub,c,ix,e) in enumerate(spec['g']):
        if spec.get('arr') and j: out.append('<div class="mm-arr" aria-hidden="true">↓</div>')
        out.append(f'<div class="mm-band" style="--c:{c}"><div class="mm-bh"><b>{esc((e+" ") if e else "")}{esc(nm)}</b>'+(f'<small>{esc(sub)}</small>' if sub else '')+'</div>'+_grid(items,ix,spec.get('ik','fit'),c if spec.get('bc') else None)+'</div>')
    return '<div class="mm-bands">'+''.join(out)+'</div>'
_KEYS=['h','n','e','s','f','c','k','dk','kp','kt']
def mmap(uid,title,legend,stats,items,modes,note=''):
    """modes: [(key,label,tip,spec)]"""
    cols=[]; 
    def ci(c):
        if c not in cols: cols.append(c)
        return cols.index(c)
    def cell(x,k):
        if k=='c': return ci(x[k])
        v=x.get(k,'')
        if k in('k','f') and v==x.get('s'): return ''
        if k=='dk' and v: return 1
        return v
    it=[[cell(x,k) for k in _KEYS] for x in items]
    while all(r and r[-1]=='' for r in it) and it and len(it[0])>6:
        for r in it: r.pop()
    ms={}
    for k,lb,tip,sp in modes[1:]:
        sp=dict(sp)
        if 'g' in sp: sp['g']=[[nm,sub,c,ix,e] for nm,sub,c,ix,e in sp['g']]
        ms[k]=sp
    h=[f'<div class="mm" data-mm="{uid}" id="mm-{uid}">']
    h.append('<div class="mm-h"><b class="mm-t">'+esc(title)+'</b><span class="mm-lg">'+''.join(f'<span style="--c:{c}"><i></i>{esc(n)}</span>' for n,c in legend)+'</span></div>')
    if stats: h.append('<div class="mm-st">'+''.join(f'<span><b>{esc(a)}</b>{esc(b)}</span>' for a,b in stats)+'</div>')
    h.append('<div class="mm-tabs" role="tablist" aria-label="'+esc(title)+'">'+''.join(f'<button type="button" class="mm-tab" role="tab" data-pane="{k}" aria-selected="{"true" if i==0 else "false"}" title="{esc(tip)}">{esc(lb)}</button>' for i,(k,lb,tip,_) in enumerate(modes))+'</div>')
    h.append(f'<div class="mm-p" data-pane="{modes[0][0]}" role="tabpanel">{render(modes[0][3],items)}</div>')
    for k,*_ in modes[1:]: h.append(f'<div class="mm-p" data-pane="{k}" role="tabpanel" hidden></div>')
    dp=next((x['dk'][:-len(str(x['n']))] for x in items if x.get('dk')),'')
    data=json.dumps({'c':cols,'it':it,'m':ms,'dp':dp},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    h.append(f'<script type="application/json" class="mm-d">{data}</script>')
    if note: h.append(f'<p class="mm-note">{note}</p>')
    h.append('</div>')
    return ''.join(h)

# ---------------------------------------------------------------- shared helpers
def _plain(s): return re.sub(r'<[^>]+>','',s)
def qtrim(q):
    q=q.strip().rstrip('？?')
    for a in ('什么是','何谓'):
        if q.startswith(a): q=q[len(a):]
    for b in ('是什么','是怎样的','有哪些'):
        if q.endswith(b): q=q[:-len(b)]
    return q
KEYCAP=['1️⃣','2️⃣','3️⃣','4️⃣','5️⃣','6️⃣','7️⃣','8️⃣','9️⃣','🔟']
CN10='一二三四五六七八九十'
QEMO=[('主祷文','🙏'),('祈求','🙏'),('祷告','🙏'),('主的晚餐','🍷'),('圣餐','🍷'),('洗礼','💧'),('圣礼','🔏'),('圣经','📖'),('神的话','📖'),('道','📖'),
      ('三个位格','🔺'),('三位','🔺'),('预旨','📜'),('预定','📜'),('拣选','🎯'),('创造','🌍'),('护理','🤲'),('天使','👼'),('生命之约','🍎'),('行为之约','🍎'),('恩典之约','🤝'),('约','🤝'),
      ('堕落','🍂'),('原罪','💔'),('罪','💔'),('死','⚰️'),('先知','📣'),('祭司','🕯️'),('君王','👑'),('降卑','⬇️'),('升高','⬆️'),('复活','🌅'),('升天','☁️'),('审判','⚖️'),
      ('中保','✝️'),('救赎主','✝️'),('基督','✝️'),('圣灵','🕊️'),('呼召','📢'),('称义','⚖️'),('收养','👨‍👧'),('成圣','🌱'),('悔改','🔄'),('信心','🙌'),('确据','🛡️'),('坚忍','🛡️'),
      ('教会','⛪'),('律法','📜'),('诫命','📜'),('十诫','📜'),('荣耀','✨'),('神','✨'),('人','🧑')]
def qemoji(ques,gic):
    m=re.search(r'第([一二三四五六七八九十])条?诫',ques)
    if m: return KEYCAP[CN10.index(m.group(1))]
    for k,e in QEMO:
        if k in ques: return e
    return gic

# ---------------------------------------------------------------- WSC / WLC
WSC_SHORT=['序言','神是谁','生命之约·堕落','恩典之约·基督','救赎的施行','道德律·十诫序','十诫逐条','罪·信心·悔改','圣道与圣礼','祷告·主祷文']
WLC_SHORT=['序言','属性·三一','预旨·创造·护理','堕落·罪','恩典之约','中保基督','救赎的施行','有形无形教会','恩典中相交','荣耀中相交','道德律','十诫详解','罪的轻重','圣道与圣礼','祷告·主祷文']
GCOL=['var(--c-rev)','var(--c-god)','var(--c-god)','var(--c-man)','var(--c-cov)','var(--c-chr)','var(--c-sal)','var(--c-chu)','var(--c-sal)','var(--c-end)','var(--c-law)','var(--c-law)','var(--c-man)','var(--c-chu)','var(--c-end)']
def _cat_col(g): return CC.get(g.get('cat'),'var(--a1)')
def catechism_map(doc,G,base='',recite=False):
    """doc wsc|wlc. base: '' on own page, or 'wsc.html' etc. for links from another page."""
    Q=D[doc]; N=len(Q); short=WSC_SHORT if doc=='wsc' else WLC_SHORT
    gof={}
    for gi,g in enumerate(G):
        for q in range(g['r'][0],g['r'][1]+1): gof[q]=gi
    pre='r-'+doc+'-' if recite else 'q'
    items=[]
    for x in Q:
        g=G[gof[x['q']]]; c=_cat_col(g)
        items.append(dict(h=f'{base}#{pre}{x["q"]}',n=x['q'],e=qemoji(x['ques'],g['icon']),s=qtrim(x['ques']),f=x['ques'],c=c,k=qtrim(x['ques']),dk=f'{doc}-{x["q"]}'))
    split=38 if doc=='wsc' else 90; pref=3 if doc=='wsc' else 5
    legend=[]; seen=set()
    for g in G:
        k=g.get('cat')
        if k not in seen: seen.add(k); legend.append((CATS[k][0],CC[k]))
    nrefs=sum(len(x.get('refs') or []) for x in Q)
    stats=[(f'{N}','问'),(f'{len(G)}','主题板块'),(f'{nrefs}','处证明经文'),('2','大部分')]
    rg=lambda a,b:list(range(a-1,b))
    gs=[(f'{g["r"][0]}–{g["r"][1]}',short[i],_cat_col(g),rg(*g['r']),g['icon']) for i,g in enumerate(G)]
    parts=[('序言',f'第1–{pref}问',CC['rev'],rg(1,pref),'🎯'),('当信什么',f'第{pref+1}–{split}问',CC['sal'],rg(pref+1,split),'🙌'),('当尽何本分',f'第{split+1}–{N}问',CC['law'],rg(split+1,N),'📜')]
    modes=[('fit','一屏图块','每问一块；颜色=主题类别；点按跳转',dict(k='mini',cls='mm-'+doc)),
           ('grp','主题分组',f'{len(G)}个主题板块，点开展开该组各问',dict(k='grp',g=gs)),
           ('parts','信与行','序言 · 当信什么 · 当尽何本分（第2–3问自己给出的结构）',dict(k='bands',g=parts,arr=1,ik='mini',cls='mm-'+doc)),
           ('full','问题全文','每问的完整问题（本站译文）',dict(k='full')),
           ('kw','关键词谱','由问题原文截取的关键词',dict(k='kw'))]
    name='小要理问答' if doc=='wsc' else '大要理问答'
    return mmap(doc+('r' if recite else ''),f'图标记忆地图 · {name} {N} 问',legend,stats,items,modes,
                note='图标由问题中的关键词自动匹配（十诫用数字键帽），仅作记忆提示；标题与关键词取自本站问题原文。')

# ---------------------------------------------------------------- WCF
WCF_SHORT=['圣经','神与三一','永恒预旨','创造','护理','堕落与罪','神的约','中保基督','自由意志','有效呼召','称义','收养','成圣','得救的信心','悔改得生','善行','圣徒坚忍','得救确据',
           '神的律法','基督徒自由','崇拜与安息日','起誓许愿','政府官员','婚姻离婚','教会','圣徒相通','圣礼','洗礼','圣餐','教会惩戒','总会与会议','死后与复活','末日审判']
WCF_PARTS=[(1,1,'启示','rev','📖'),(2,5,'神与他的作为','god','✨'),(6,9,'人、罪与约','man','💔'),(10,18,'救恩的施行','sal','🌱'),(19,24,'律法·自由·敬拜','law','📜'),(25,31,'教会与圣礼','chu','⛪'),(32,33,'末后之事','end','🌅')]
def wcf_map(base='',recite=False):
    from content_wcf import WCF
    pc={}
    for a,b,nm,k,e in WCF_PARTS:
        for n in range(a,b+1): pc[n]=k
    items=[]
    for ch in D['wcf']:
        n=ch['no']; w=WCF[n]
        kw='、'.join(_plain(m) for m in re.findall(r'<mark>(.*?)</mark>',w['key']))
        items.append(dict(h=f'{base}#{("r-wcf-" if recite else "c")}{n}',n=n,e=w['icon'],s=WCF_SHORT[n-1],f=ch['title'],c=CC[pc[n]],k=kw,kp=f'wcf-{n}-',kt=len(ch['secs'])))
    secs=sum(len(c['secs']) for c in D['wcf']); refs=sum(len(s.get('refs') or []) for c in D['wcf'] for s in c['secs'])
    legend=[(nm,CC[k]) for a,b,nm,k,e in WCF_PARTS]
    parts=[(nm,f'第{a}–{b}章' if a!=b else f'第{a}章',CC[k],list(range(a-1,b)),e) for a,b,nm,k,e in WCF_PARTS]
    cats=[]
    for k,(nm,ic) in CATS.items():
        ix=[i for i,it in enumerate(items) if WCF[it['n']]['cat']==k]
        if ix: cats.append((nm,f'{len(ix)}章',CC[k],ix,ic))
    modes=[('fit','一屏图块','33章一屏看全；颜色=七大板块',dict(k='fit')),
           ('full','完整标题','本站译本的完整章名',dict(k='full')),
           ('parts','七大板块','启示→神→人与约→救恩→律法→教会→末世',dict(k='bands',g=parts,arr=1)),
           ('cat','教义类别','按本站九类标注（启示论/神论/…）重组',dict(k='bands',g=cats,bc=1)),
           ('kw','关键词谱','每章「要点」里标出的关键句',dict(k='kw'))]
    return mmap('wcf'+('r' if recite else ''),'图标记忆地图 · 信仰告白 33 章',legend,[('33','章'),(f'{secs}','节'),(f'{refs}','处证明经文'),('7','大板块')],items,modes,
                note='短标题为本站章名的缩写；「七大板块」与本页导览分部一致。')
