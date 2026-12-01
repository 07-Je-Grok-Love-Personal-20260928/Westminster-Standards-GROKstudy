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
        out.append(f'<div class="mm-band" style="--c:{c}"><div class="mm-bh"><b>{esc((e+" ") if e else "")}{esc(nm)}</b>'+(f'<small>{esc(sub)}</small>' if sub else '')+'</div>'+_grid(items,ix,spec.get('ik','fit'),c if spec.get('bc') else None,spec.get('cls',''))+'</div>')
    return '<div class="mm-bands">'+''.join(out)+'</div>'
_KEYS=['h','n','e','s','f','c','k','dk','kp','kt']
def mmap(uid,title,legend,stats,items,modes,note=''):
    """modes: [(key,label,tip,spec)]"""
    cols=[]; 
    def ci(c):
        if c not in cols: cols.append(c)
        return cols.index(c)
    pfx={x['dk'][:-len(str(x['n']))] for x in items if x.get('dk')}
    one=len(pfx)==1
    def cell(x,k):
        if k=='c': return ci(x[k])
        v=x.get(k,'')
        if k in('k','f') and v==x.get('s'): return ''
        if k=='dk' and v and one: return 1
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
    h.append('<div class="mm-tools"><label>⌕ <input class="mm-find" type="search" placeholder="筛选图块…" aria-label="筛选图标记忆地图"></label><button type="button" class="mm-density" aria-pressed="false">舒展</button><span class="mm-count" role="status"></span></div>')
    h.append('<div class="mm-tabs" role="tablist" aria-label="'+esc(title)+'">'+''.join(f'<button type="button" class="mm-tab" role="tab" id="{uid}-{k}-tab" aria-controls="{uid}-{k}-pane" data-pane="{k}" aria-selected="{"true" if i==0 else "false"}" title="{esc(tip)}">{esc(lb)}</button>' for i,(k,lb,tip,_) in enumerate(modes))+'</div>')
    h.append(f'<div class="mm-p" data-pane="{modes[0][0]}" id="{uid}-{modes[0][0]}-pane" role="tabpanel" aria-labelledby="{uid}-{modes[0][0]}-tab">{render(modes[0][3],items)}</div>')
    for k,*_ in modes[1:]: h.append(f'<div class="mm-p" data-pane="{k}" id="{uid}-{k}-pane" role="tabpanel" aria-labelledby="{uid}-{k}-tab" hidden></div>')
    dp=next(iter(pfx)) if one else ''
    data=json.dumps({'c':cols,'it':it,'m':ms,'dp':dp},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    h.append(f'<script type="application/json" class="mm-d">{data}</script>')
    h.append('<div class="mm-preview" role="status" aria-live="polite"><span>🧭 指向或聚焦图标，查看完整标题；点按进入对应内容。</span></div>')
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
    stats=[(f'{N}','问'),(f'{len(G)}','主题板块'),(f'{nrefs}','条经文脚注'),('2','大部分')]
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
    return mmap('wcf'+('r' if recite else ''),'图标记忆地图 · 信仰告白 33 章',legend,[('33','章'),(f'{secs}','节'),(f'{refs}','条经文脚注'),('7','大板块')],items,modes,
                note='短标题为本站章名的缩写；「七大板块」与本页导览分部一致。')

# ---------------------------------------------------------------- history timeline (37 events)
TL_SHORT=['尼西亚会议','使徒信经','亚他那修信经','九十五条','布林格论约','基督教要义','苏格兰信条','比利时信条','海德堡要理','德布利殉道','抗辩书','爱尔兰信纲','多特大会',
          '查理一世即位','祈祷书骚乱','国民圣约','主教战争','长期国会','内战爆发','西敏会议开幕','起草新文件','马斯顿荒原','辩护陈述','纳斯比战役','告白呈交','告白获批','要理获批',
          '查理被处决','萨伏伊宣言','王政复辟','1689浸信会信条','苏格兰复长老制','采纳法案','美国修订','比利时36条','OPC成立','简中译本']
TL_EMO={'creed':'🕊️','ref':'🔥','cont':'🇳🇱','brit':'🇬🇧','war':'⚔️','wa':'🏛️','am':'🇺🇸','cn':'🇨🇳'}
TL_SPEC={4:'🔨',6:'📚',13:'⚖️',16:'✍️',20:'🏛️',25:'📘',28:'👑',37:'📗'}
def history_map():
    from content_more import TIMELINE, TL_CATS
    assert len(TIMELINE)==len(TL_SHORT)
    cn=dict(TL_CATS)
    items=[dict(h=f'#tl{i}',n=y,e=TL_SPEC.get(i,TL_EMO[cat]),s=TL_SHORT[i-1],f=_plain(t),c=col,k=TL_SHORT[i-1]) for i,(y,t,cat,col,big) in enumerate(TIMELINE,1)]
    cats=[k for k,_ in TL_CATS if k!='all']
    colof={}
    for y,t,cat,col,big in TIMELINE: colof.setdefault(cat,col)
    legend=[(cn[k],colof[k]) for k in cats if k in colof]
    bycat=[(cn[k],f'{sum(1 for x in TIMELINE if x[2]==k)}项',colof[k],[i for i,x in enumerate(TIMELINE) if x[2]==k],TL_EMO[k]) for k in cats if k in colof]
    eras=[('古代教会','4–6世纪 · 普世信经',1,3,'🕊️'),('宗教改革','1517–1567',4,10,'🔥'),('风暴前夜','1610–1640',11,18,'⛈️'),('西敏时代','1642–1649',19,28,'🏛️'),('传承与传播','1658–今天',29,37,'🌍')]
    era=[(nm,sub,'var(--a1)' if j%2==0 else 'var(--a2)',list(range(a-1,b)),e) for j,(nm,sub,a,b,e) in enumerate(eras)]
    modes=[('fit','一屏图块','37个事件一屏看全；颜色=时间线筛选类别',dict(k='fit',cls='mm-col')),
           ('full','完整事件','时间线原文',dict(k='full')),
           ('cat','分类','普世信经 · 宗教改革 · 欧陆 · 不列颠 · 战争 · 西敏会议 · 北美 · 中文',dict(k='bands',g=bycat)),
           ('era','世纪脉络','古代 → 改教 → 风暴前夜 → 西敏时代 → 传承',dict(k='bands',g=era,arr=1)),
           ('kw','年代谱','年份 + 事件',dict(k='kw'))]
    return mmap('tl','图标记忆地图 · 时间线 37 事',legend,[('37','个事件'),('325–2024','年'),('8','类'),('1643','西敏会议开幕')],items,modes,
                note='标签为本页时间线条目的缩写；点按图块跳到对应条目。')

# ---------------------------------------------------------------- atlas (8 maps + their places)
MAP_SHORT={'reform':'改教传播','dortwm':'多特vs西敏','brit':'1640s不列颠','scot':'苏格兰盟约','london':'西敏区','global':'全球旅程','asia':'东亚传播','geo':'两大家族'}
MAP_REG=[('欧陆：改教与会议','p-eu',['reform','dortwm'],'🇪🇺'),('不列颠：盟约、内战与会议','p-brit',['brit','scot','london'],'🏴'),('走向世界：北美与东亚','p-world',['global','asia'],'🌏'),('两大改革宗家族','p-fam',['geo'],'🧭')]
MCOL=['#2563eb','#7c3aed','#dc2626','#0891b2','#d97706','#059669','#be185d','#b45309']
def _yr(s):
    m=re.search(r'(\d{3,4})',s); return int(m.group(1)) if m else 9999
def atlas_map():
    from content_atlas import MAPS
    col={m['id']:MCOL[i] for i,m in enumerate(MAPS)}
    items=[]; pl={}
    for m in MAPS:
        for p in m['places']:
            pid,lat,lon,name,yr,emo=p[:6]
            pl.setdefault(m['id'],[]).append(len(items))
            nm=re.sub(r'（[^）]*）','',name).strip()
            items.append(dict(h=f'#map-{m["id"]}',n=str(len(items)+1),e=emo,s=nm,f=f'{name} · {yr}',c=col[m['id']],k=f'{yr} {nm}'))
    np_=len(items)
    mi=[]
    for m in MAPS:
        mi.append(len(items))
        items.append(dict(h=f'#map-{m["id"]}',n=str(len(pl[m['id']])),e=m['icon'],s=MAP_SHORT[m['id']],f=m['title'],c=col[m['id']],k=MAP_SHORT[m['id']]))
    legend=[(MAP_SHORT[m['id']],col[m['id']]) for m in MAPS]
    bym=[(MAP_SHORT[m['id']],f'{len(pl[m["id"]])}个地点',col[m['id']],pl[m['id']],m['icon']) for m in MAPS]
    reg=[(nm,' · '.join(MAP_SHORT[x] for x in ids),'var(--a1)' if j%2==0 else 'var(--a2)',[mi[[m['id'] for m in MAPS].index(x)] for x in ids],e) for j,(nm,pid,ids,e) in enumerate(MAP_REG)]
    chron=sorted(range(np_),key=lambda i:(_yr(items[i]['k']),i))
    modes=[('fit','一屏地点',f'{np_}个地点，一个图标一个地点；颜色=所在地图',dict(k='mini',i=list(range(np_)),cls='mm-at')),
           ('maps','八幅地图','8幅互动地图；数字=地点数',dict(k='fit',i=mi)),
           ('bymap','按地图','每幅地图里的地点',dict(k='bands',g=bym,ik='fit')),
           ('reg','区域分部','欧陆 → 不列颠 → 世界 → 两大家族（本页四个分部）',dict(k='bands',g=reg,arr=1,ik='fit')),
           ('kw','年代谱','地点按年份排序（取自地图标注）',dict(k='kw',i=chron))]
    return mmap('at',f'图标记忆地图 · 8 幅地图 {np_} 个地点',legend,[('8','幅地图'),(f'{np_}','个地点'),('4','个区域'),(f'{min(_yr(items[i]["k"]) for i in range(np_))}–{max(_yr(items[i]["k"]) for i in range(np_) if _yr(items[i]["k"])<9999)}','年')],items,modes,
                note='地点名、年份与图标取自各幅地图自己的标注；点按跳到该地图。')

# ---------------------------------------------------------------- compare (19 doctrines of the position matrix + 5 density topics)
CMP_ROWS=[('圣经','📖','rev'),('神与三一','🔺','god'),('预定','🎯','god'),('创造与护理','🌍','god'),('堕落与原罪','🍂','man'),('圣约','🤝','cov'),('中保基督','✝️','chr'),('自由意志','🧭','man'),
          ('有效呼召','📢','sal'),('称义','⚖️','sal'),('成圣与善行','🌱','sal'),('坚忍与确据','🛡️','sal'),('律法与十诫','📜','law'),('敬拜与安息日','🕯️','law'),('教会','⛪','chu'),('圣礼','🍞','chu'),
          ('教会惩戒与治理','🗝️','chu'),('政府官员','🏛️','law'),('末后之事','🌅','end')]
CMP_SECS=[('three','📊','三份总览'),('whythree','❓','为何三份'),('density','🔬','逐字对照'),('problems','🎯','各自问题'),('matrix','🧭','位置矩阵'),('vs3fu','🇳🇱','对三项联合信条'),('amrev','🇺🇸','美国修订本'),('ecumenical','🕊️','普世信经')]
def compare_map(mx):
    """mx: the position-matrix rows used on compare.html (doctrine, WCF, WLC, WSC, BC, HC, CD)"""
    from viz32 import TOPICS
    assert [r[0] for r in mx]==[r[0] for r in CMP_ROWS], 'matrix rows changed'
    items=[]
    for i,(r,(nm,e,cat)) in enumerate(zip(mx,CMP_ROWS)):
        items.append(dict(h=f'#mx{i+1}',n=i+1,e=e,s=nm,f=f'{nm}：📘 WCF {r[1]} · 📗 WLC {r[2]} · 📙 WSC {r[3]}',c=CC[cat],k=f'BC {r[4]} · HC {r[5]} · CD {r[6]}'))
    n0=len(items); ti=[]
    for nm,e,(c,sct),lq,sq in [(t[0],t[1],t[2],t[3],t[4]) for t in TOPICS]:
        g=[]
        for lab,h,col in ((f'WCF {c}.{sct}',f'wcf.html#c{c}','var(--a1)'),(f'WLC {lq}',f'wlc.html#q{lq}','var(--a2)'),(f'WSC {sq}',f'wsc.html#q{sq}','var(--a3)')):
            g.append(len(items)); items.append(dict(h=h,n=lab.split()[1],e={'WCF':'📘','WLC':'📗','WSC':'📙'}[lab[:3]],s=lab.split()[0],f=f'{nm} · {lab}',c=col,k=lab))
        ti.append((nm,'同一教义 · 三种密度','var(--a1)',g,e))
    si=[]
    for id_,e,nm in CMP_SECS:
        si.append(len(items)); items.append(dict(h=f'#{id_}',n=len(si),e=e,s=nm,f=nm,c='var(--a2)' if len(si)>5 else 'var(--a1)',k=nm))
    legend=[(CATS[k][0],CC[k]) for k in ['rev','god','man','cov','chr','sal','law','chu','end']]
    wm=[(nm,'',items[i]['c'],[i],'') for i,nm in enumerate(r[0] for r in mx)]
    modes=[('fit','教义图块','19个教义 · 点按跳到位置矩阵对应行',dict(k='fit',i=list(range(n0)))),
           ('wm','西敏三文件','每个教义在 WCF 章 / WLC 问 / WSC 问 的位置',dict(k='full',i=list(range(n0)))),
           ('eu','欧陆三信条','每个教义在 BC 条 / HC 问 / CD 项 的位置',dict(k='kw',i=list(range(n0)))),
           ('dens','逐字对照','五个教义在三份文件中的原文位置（直达原文）',dict(k='bands',g=ti,ik='fit')),
           ('secs','本页板块','本页各节一屏直达',dict(k='fit',i=si))]
    return mmap('cmp','图标记忆地图 · 深度对比',legend,[('19','个教义'),('6','份文件'),('5','组逐字对照'),('8','个板块')],items,modes,
                note='位置对应取自本页「同一教义在三份文件中的位置」表（学习用索引，并非逐字对应）。')

# ---------------------------------------------------------------- creeds: ecumenical + Three Forms of Unity + cross-index
BC_SHORT=['只有一位神','神的启示','圣经','圣经正典','圣经权威','正典与次经','圣经充分','三位一体','三一的经据','基督是真神','圣灵是真神','创造与天使','神的护理','人的被造堕落','原罪','神的拣选',
          '拯救堕落者','道成肉身','神人二性','公义与怜悯','大祭司救赎','因信称义','神前称义','成圣与善行','成全律法','基督的代求','圣而公教会','加入教会','真假教会','教会管理','教会圣职',
          '规章与纪律','圣礼','圣洗礼','圣餐','政府治理','末日审判']
BC_EMO=['☝️','📖','📜','📚','👑','🔍','✅','🔺','🗝️','✝️','🕊️','👼','🤲','🍎','💔','🎯','🛟','👶','✨','💗','🕯️','🙌','🤍','🌱','✔️','🙏','⛪','🚪','🔎','🧭','🙋','📋','🔏','💧','🍷','🏛️','⚖️']
BC_GRP=[(1,11,'神与圣经','#7c3aed'),(12,15,'创造与罪','#dc2626'),(16,26,'基督与救恩','#059669'),(27,35,'教会与圣礼','#0891b2'),(36,37,'政府与末世','#be185d')]
CD_HEAD=[('第一项','拣选与弃绝','🎯','#7c3aed'),('第二项','基督的死与救赎','✝️','#dc2626'),('第三、四项','败坏与归正','🔄','#059669'),('第五项','圣徒的坚忍','🛡️','#0891b2')]
def creeds_map():
    from content_wcf import WCF
    hc=json.load(open(os.path.join(_D,'hc_mmap.json')))
    items=[]
    # 0: overview tiles
    ov=[('apostles-creed','🕊️','使徒信经','普世信经'),('nicene-creed','✨','尼西亚信经','普世信经'),('athanasian-creed','🔺','亚他那修信经','普世信经'),
        ('bc','📕','比利时信条','37条 · 1561'),('hc','📗','海德堡要理问答','52主日 · 1563'),('cd','📙','多特信经','4项教义 · 1619'),('xref','🔗','西敏 × 三项联合信条','对照索引')]
    oi=[]
    for i,(id_,e,nm,sub) in enumerate(ov):
        oi.append(len(items)); items.append(dict(h=f'#{id_}',n=i+1,e=e,s=nm,f=f'{nm}（{sub}）',c='#d4af37' if i<3 else ['#2563eb','#059669','#be185d','#ea580c'][i-3],k=sub))
    bcg={}
    for a,b,nm,c in BC_GRP:
        for n in range(a,b+1): bcg[n]=c
    assert len(C['bc'])==37
    bi=[]
    for a in C['bc']:
        n=a['no']; bi.append(len(items)); items.append(dict(h=f'#bc{n}',n=n,e=BC_EMO[n-1],s=BC_SHORT[n-1],f=re.sub(r'^第.+?条\s*','',a['title']),c=bcg[n],k=BC_SHORT[n-1]))
    hi=[]
    for ld in C['hc']:
        n=ld['ld']; x=hc[str(n)]; qs=[q['q'] if isinstance(q,dict) else q[0] for q in ld['items']]
        hi.append(len(items)); items.append(dict(h=f'#ld{n}',n=n,e=x['e'],s=x['s'],f=f'第{n}主日 · 问{qs[0]}' + (f'–{qs[-1]}' if len(qs)>1 else '') + f' · {x["f"]}',c=x['c'],k=x['s']))
    cdb=[]
    for (no,nm,e,c),sec in zip(CD_HEAD,C['cd']):
        ix=[]
        for j,a in enumerate(sec['arts'],1):
            rej=a['title'].startswith('错谬')
            ix.append(len(items)); items.append(dict(h=f'#cd-{sec["id"]}-{j}',n='驳' if rej else j,e='⛔' if rej else e,s=a['title'],f=a['title'],c=c,k=a['title']))
        cdb.append((f'{no} · {nm}',f'{len(sec["arts"])-1}条 + 错谬反驳',c,ix,e))
    xi=[]
    for ch in D['wcf']:
        n=ch['no']; w=WCF[n]
        bc=', '.join(map(str,w.get('bc') or [])) or '—'; hcq=', '.join(map(str,w.get('hc') or [])) or '—'; cd=', '.join(w.get('cd') or []) or '—'
        xi.append(len(items)); items.append(dict(h=f'wcf.html#c{n}',n=n,e=w['icon'],s=WCF_SHORT[n-1],f=f'WCF {n} {WCF_SHORT[n-1]} → BC {bc} · HC 问{hcq} · CD {cd}',c=CC[w['cat']],k=''))
    hcp=[('总纲','唯一的安慰 · 主日 1',1,1,'#d4af37'),('困苦','认识罪与愁苦 · 主日 2–4',2,4,'#e07a5f'),('拯救','信经与圣礼 · 主日 5–31',5,31,'#5aa9e6'),('感恩','十诫与主祷文 · 主日 32–52',32,52,'#81b29a')]
    legend=[('普世信经','#d4af37'),('困苦','#e07a5f'),('拯救','#5aa9e6'),('感恩','#81b29a')]
    modes=[('ov','一屏总览','3篇普世信经 + 三项联合信条 + 对照索引',dict(k='fit',i=oi)),
           ('bc','比利时37条','比利时信条37条；颜色=学习分组',dict(k='fit',i=bi)),
           ('hc','海德堡52主日','颜色=总纲 · 困苦 · 拯救 · 感恩',dict(k='fit',i=hi)),
           ('cd','多特信经','四项教义（第三、四项合并）各条 + 错谬反驳',dict(k='bands',g=cdb,ik='mini')),
           ('xr','对照索引','西敏信条33章 → 比利时信条 / 海德堡问 / 多特信经',dict(k='full',i=xi))]
    return mmap('cr','图标记忆地图 · 信经与三项联合信条',legend,[('3','篇信经'),('37','条比利时'),('52','主日海德堡'),('4','项多特')],items,modes,
                note='信经与联合信条原文来自 ccifellowship.org（本页正文逐字）；图块短标题为条目标题的缩写，海德堡52主日的图标与短标题沿用本系列《三项联合信条》学习站。比利时信条的五个学习分组仅为记忆用。')

# ---------------------------------------------------------------- recite (clean text + 已背 marks)
def _doc_items(doc,base,recite,emoji=True):
    from content_more import WSC_GROUPS, WLC_GROUPS
    G=WSC_GROUPS if doc=='wsc' else WLC_GROUPS; gof={}
    for g in G:
        for q in range(g['r'][0],g['r'][1]+1): gof[q]=g
    pre=('r-'+doc+'-') if recite else 'q'
    return [dict(h=f'{base}#{pre}{x["q"]}',n=x['q'],e=qemoji(x['ques'],gof[x['q']]['icon']) if emoji else '',s=qtrim(x['ques']),f=x['ques'],c=_cat_col(gof[x['q']]),k=qtrim(x['ques']),dk=f'{doc}-{x["q"]}') for x in D[doc]]
def _wcf_items(base,pre):
    from content_wcf import WCF
    pc={}
    for a,b,nm,k,e in WCF_PARTS:
        for n in range(a,b+1): pc[n]=k
    return [dict(h=f'{base}#{pre}{c["no"]}',n=c['no'],e=WCF[c['no']]['icon'],s=WCF_SHORT[c['no']-1],f=c['title'],c=CC[pc[c['no']]],k=WCF_SHORT[c['no']-1],kp=f'wcf-{c["no"]}-',kt=len(c['secs'])) for c in D['wcf']]
def recite_map():
    from content_more import WSC_GROUPS, WLC_GROUPS
    items=[]; lad=[]
    for doc,e,nm,col in (('wsc','📙','小要理问答','var(--a3)'),('wlc','📗','大要理问答','var(--a2)')):
        N=len(D[doc]); ix=[]
        for a in range(1,N+1,10):
            b=min(N,a+9); ix.append(len(items)); items.append(dict(h=f'#r-{doc}-c{a}',n=f'{a}–{b}',e='',s='问',f=f'{nm} 第{a}–{b}问',c=col,k=f'第{a}–{b}问'))
        lad.append((nm,f'{N}问 · 每10问一段',col,ix,e))
    ix=[]
    for c in D['wcf']:
        ix.append(len(items)); items.append(dict(h=f'#r-wcf-{c["no"]}',n=c['no'],e='',s=WCF_SHORT[c['no']-1],f=c['title'],c='var(--a1)',k=WCF_SHORT[c['no']-1]))
    lad.append(('信仰告白','33章',('var(--a1)'),ix,'📘'))
    o=len(items); items+=_doc_items('wsc','',True); wsc=list(range(o,len(items)))
    o=len(items); items+=_doc_items('wlc','',True); wlc=list(range(o,len(items)))
    o=len(items); items+=_wcf_items('','r-wcf-'); wcf=list(range(o,len(items)))
    gi=[]
    for doc,G,short,e in (('wsc',WSC_GROUPS,WSC_SHORT,'📙'),('wlc',WLC_GROUPS,WLC_SHORT,'📗')):
        ix=[]
        for g,sh in zip(G,short):
            ix.append(len(items)); items.append(dict(h=f'#r-{doc}-{g["r"][0]}',n=f'{g["r"][0]}–{g["r"][1]}',e=g['icon'],s=sh,f=g['title'],c=_cat_col(g),k=sh))
        gi.append(('小要理问答' if doc=='wsc' else '大要理问答',f'{len(G)}个主题板块','var(--a3)' if doc=='wsc' else 'var(--a2)',ix,e))
    legend=[('小要理','var(--a3)'),('大要理','var(--a2)'),('信仰告白','var(--a1)'),('✔ 已背','var(--ok)')]
    modes=[('lad','背诵阶梯','先小要理、再大要理、最后信仰告白；每段10问',dict(k='bands',g=lad,arr=1,ik='fit')),
           ('wsc','小要理107','每问一块；✔=已标记「已背」',dict(k='mini',i=wsc,cls='mm-wsc')),
           ('wlc','大要理196','每问一块；✔=已标记「已背」',dict(k='mini',i=wlc)),
           ('wcf','信条33章','底部绿条=本章已背节数比例',dict(k='fit',i=wcf)),
           ('grp','主题分组','两部要理问答的主题板块',dict(k='bands',g=gi,ik='fit'))]
    return mmap('rc','图标记忆地图 · 背诵全景',legend,[('107','小要理问'),('196','大要理问'),('33','章'),(str(sum(len(c['secs']) for c in D['wcf'])),'节')],items,modes,
                note='在下方原文旁点「☆ 标记」，地图上的图块会即时显示 ✔（进度保存在本机浏览器）。')

# ---------------------------------------------------------------- memory training
PALACE=[('门廊','🚪',1,1),('中殿','🕍',2,5),('地窖','🕳️',6,9),('回廊','🌿',10,18),('法庭','📜',19,24),('圣所','⛪',25,31),('钟楼','🌅',32,33)]
MEM_SECS=[('progress','📈','背诵进度'),('numbers','🔢','五个数字'),('wcf33','📘','33章口诀'),('kcards','🗂️','要点卡片'),('palace','🏛️','记忆宫殿'),('wscmap','📙','小要理结构'),('wlcmap','📗','大要理结构'),('flashsec','🃏','翻转卡片'),('quizsec','✅','小测验')]
def memory_map():
    items=[]; si=[]
    for i,(id_,e,nm) in enumerate(MEM_SECS,1):
        si.append(len(items)); items.append(dict(h=f'#{id_}',n=i,e=e,s=nm,f=nm,c=['var(--a1)','var(--a1)','var(--a2)','var(--a2)','var(--a2)','var(--a2)','var(--a2)','var(--a3)','var(--a3)'][i-1],k=nm))
    o=len(items); items+=_wcf_items('recite.html','r-wcf-'); wcf=list(range(o,len(items)))
    pal=[(f'{nm}',f'第{a}–{b}章' if a!=b else f'第{a}章',items[wcf[a-1]]['c'],[wcf[n-1] for n in range(a,b+1)],e) for nm,e,a,b in PALACE]
    o=len(items); items+=_doc_items('wsc','recite.html',True); wsc=list(range(o,len(items)))
    o=len(items); items+=_doc_items('wlc','recite.html',True); wlc=list(range(o,len(items)))
    legend=[('起步','var(--a1)'),('记忆','var(--a2)'),('自测','var(--a3)'),('✔ 已背','var(--ok)')]
    modes=[('tools','记忆工具','本页九个工具一屏直达',dict(k='fit',i=si)),
           ('palace','七间房','记忆宫殿：33章放进七个房间（与本页「记忆宫殿」一致）',dict(k='bands',g=pal,arr=1)),
           ('wsc','小要理进度','✔=已背（点按去背诵版）',dict(k='mini',i=wsc,cls='mm-wsc')),
           ('wlc','大要理进度','✔=已背（点按去背诵版）',dict(k='mini',i=wlc)),
           ('wcf','信条进度','绿条=本章已背节数比例',dict(k='fit',i=wcf))]
    return mmap('mem','图标记忆地图 · 记忆训练',legend,[('9','个工具'),('7','间房'),('336','问/章'),('1','份本机进度')],items,modes,
                note='进度读取本机「已背」标记（与背诵版、各文件页共用）。')

# ---------------------------------------------------------------- index (site map)
IDX_SECS=[('start','🚀','从这里开始'),('why','🧩','一页读懂'),('bible','🌏','整本圣经'),('river','🌊','救赎历史之河'),('proofs','📊','经文版图'),('topverses','🏅','常引经文'),('covenant','🤝','圣约神学'),('mindmap','🧠','思维导图'),('continental','🇳🇱','两大传统'),('lenses','👓','不同视角')]
def index_map(pages):
    from content_more import WSC_GROUPS, WLC_GROUPS
    items=[]; pi={}
    for i,(fn,e,nm) in enumerate(pages,1):
        pi[fn]=len(items); items.append(dict(h=fn if fn!='index.html' else '#p-start',n='',e=e,s=nm,f=nm,c='var(--a1)' if i<=6 else 'var(--a2)',k=nm))
    si=[]
    for i,(id_,e,nm) in enumerate(IDX_SECS,1):
        si.append(len(items)); items.append(dict(h=f'#{id_}',n=i,e=e,s=nm,f=nm,c='var(--a3)',k=nm))
    o=len(items); items+=_wcf_items('wcf.html','c'); wcf=list(range(o,len(items)))
    for it in items[o:]: it.pop('kp',None)
    gb=[]
    for doc,G,short,e,nm in (('wsc',WSC_GROUPS,WSC_SHORT,'📙','小要理问答'),('wlc',WLC_GROUPS,WLC_SHORT,'📗','大要理问答')):
        ix=[]
        for g,sh in zip(G,short):
            ix.append(len(items)); items.append(dict(h=f'{doc}.html#g{g["r"][0]}',n=f'{g["r"][0]}–{g["r"][1]}',e=g['icon'],s=sh,f=g['title'],c=_cat_col(g),k=sh))
        gb.append((nm,f'{len(G)}个主题板块','var(--a3)' if doc=='wsc' else 'var(--a2)',ix,e))
    path=[('入门','先读小要理问答：最短、最易记','var(--a3)',[pi['wsc.html']],'1️⃣'),('展开','再读大要理问答：更详尽','var(--a2)',[pi['wlc.html']],'2️⃣'),
          ('体系','最后读信仰告白：精确完整','var(--a1)',[pi['wcf.html']],'3️⃣'),('背景与对照','历史 · 地图集 · 深度对比 · 信经','var(--a1)',[pi[x] for x in ('history.html','atlas.html','compare.html','creeds.html')],'4️⃣'),
          ('内化','背诵版 · 记忆训练','var(--a2)',[pi[x] for x in ('recite.html','memory.html')],'5️⃣')]
    legend=[('页面','var(--a1)'),('学习工具','var(--a2)'),('本页板块','var(--a3)')]
    modes=[('pages','全站页面','11个页面一屏直达',dict(k='fit',i=list(pi.values()))),
           ('path','学习路线','先小要理、再大要理、最后信仰告白（参「深度对比 · 教学阶梯」）',dict(k='bands',g=path,arr=1)),
           ('wcf','信条33章','直达信仰告白各章',dict(k='fit',i=wcf)),
           ('cat','要理板块','两部要理问答的主题板块',dict(k='bands',g=gb)),
           ('secs','本页板块','总览页各节',dict(k='fit',i=si))]
    return mmap('idx','图标记忆地图 · 全站一屏',legend,[('11','个页面'),('33','章'),('196','大要理问'),('107','小要理问')],items,modes)
