"""v3.8: build-time hierarchical outline (3 levels) for every page.
Modeled on whole-bible-study-continental-GROKstudy:
- Level 1: 一、二、三、… (in both page heading .hn and TOC)
- Level 2: 1. 2. 3. … (unless label already carries a number like 第1章 / Q1)
- Level 3: 1.1 1.2 … (when parent Level 2 has a numeric index and child has no leading number)
Returns compact JSON [[level,id,label,num],...] rendered by app.js as a collapsible tree."""
import re, json, html as H
CN='零一二三四五六七八九十'
def cnum(n):
    if n<=10: return CN[n]
    if n<20: return '十'+CN[n-10]
    return CN[n//10]+'十'+(CN[n%10] if n%10 else '')
LEVELS={'default':{'h2':1,'h3':2,'h4':3},
        'atlas.html':{'h2':2,'h4':3},
        'wcf.html':{'h2':2,'h3':3},
        'wlc.html':{'h2':2,'h3':3},
        'wsc.html':{'h2':2,'h3':3},
        'index.html':{'h2':2,'h3':3},
        'ws.html':{'h2':2,'h3':3},
        'covenant.html':{'h2':2,'h3':3},
        'guide.html':{'h2':2,'h3':3},
        'compare.html':{'h2':2,'h3':3},
        'memory.html':{'h2':2,'h3':3},
        'history.html':{'h2':1,'h3':2,'h4':3}}
OPEN=re.compile(r'<(h2|h3|h4|div|section|details|p|li|article)\b([^>]*)>')
def _label(raw):
    raw=re.sub(r'<(span|small) class="(?:muted|hn)[^"]*"[^>]*>.*?</\1>','',raw,flags=re.S)
    raw=re.sub(r'<button\b.*?</button>','',raw,flags=re.S)
    raw=re.sub(r'<sup\b.*?</sup>','',raw,flags=re.S)
    t=H.unescape(re.sub(r'<[^>]+>',' ',raw))
    t=re.sub(r'\s+',' ',t).strip()
    return t
def outline(fn, body):
    lv_of=LEVELS.get(fn,LEVELS['default'])
    items=[];edits=[];used=set(re.findall(r'\bid="([^"]+)"',body));n=0
    for m in OPEN.finditer(body):
        tag,attrs=m.group(1),m.group(2)
        d=re.search(r'\bdata-lv="(\d)"',attrs)
        if d: lv=int(d.group(1))
        elif tag in ('h2','h3','h4') and 'data-notoc' not in attrs:
            if tag=='h2' and not re.search(r'class="h\b',attrs): continue
            lv=lv_of.get(tag)
        else: continue
        if not lv: continue
        if 'mmb-btitle' in attrs: continue  # v5.3: mind-map sheet titles are widget UI, not outline entries
        tm=re.search(r'\bdata-toc="([^"]*)"',attrs)
        if tm: label=H.unescape(tm.group(1))
        elif tag in ('h2','h3','h4'):
            e=body.find(f'</{tag}>',m.end()); label=_label(body[m.end():e])
        elif tag=='details':
            s=re.match(r'\s*<summary[^>]*>(.*?)</summary>',body[m.end():],re.S); label=_label(s.group(1)) if s else ''
        else:
            label=_label(body[m.end():m.end()+300])[:40]
        if not label: continue
        im=re.search(r'\bid="([^"]+)"',attrs)
        if im: id_=im.group(1)
        else:
            n+=1; id_=f't{n}'
            while id_ in used: n+=1; id_=f't{n}'
            used.add(id_); edits.append((m.start()+1+len(tag),f' id="{id_}"'))
        items.append([lv,id_,label,'',m.end(),tag,attrs])
    # v5.3: an h2 placed before the first level-1 part (e.g. 图标记忆地图 on 1.1/1.2/1.3)
    # is a top-level entry; list it as an unnumbered level-1 root instead of an orphan level-2.
    if any(it[0]==1 for it in items):
        for it in items:
            if it[0]==1: break
            if it[0]==2: it[0]=1; it.append('nonum')
    _prev=0; _lift=0; _from=0
    for it in items:
        o=it[0]
        if _lift and o>=_from:
            it[0]=o-_lift
        else:
            _lift=0
            if o>_prev+1:
                _lift=o-(_prev+1); _from=o; it[0]=o-_lift  # v5.3: no orphan level-3 directly under level-1
        _prev=it[0]
    k1=0; groups2={}; groups3={}; cur1=None; cur2=None
    for it in items:
        if it[0]==1 and len(it)>7: cur1=it[1]; cur2=None; groups2[cur1]=[]; continue
        if it[0]==1:
            k1+=1; it[3]=cnum(k1); cur1=it[1]; cur2=None; groups2[cur1]=[]
        elif it[0]==2 and cur1:
            groups2[cur1].append(it); cur2=it[1]; groups3[cur2]=[]
        elif it[0]==3 and cur2:
            groups3[cur2].append(it)
    NUMRE=re.compile(r'^\W*(第\s*[\d一二三四五六七八九十]|\d{1,3}(?!\d)|Q\d|[一二三四五六七八九十]+[、.])')  # v5.4: 4-digit years (1640年代 / 1647原文) are not section numbers
    l2_idx={}
    for g in groups2.values():
        if g and all(re.match(r'^信条\s*\d', x[2]) for x in g):
            continue  # v5.4: labels already carry 信条 N. — avoid "1 信条 1." double numbering
        if g and not any(NUMRE.match(x[2]) for x in g):
            for i,x in enumerate(g,1):
                x[3]=f'{i}'
                l2_idx[x[1]]=i
    for pid, g in groups3.items():
        pnum=l2_idx.get(pid)
        if pnum and g and not any(NUMRE.match(x[2]) for x in g):
            for j,x in enumerate(g,1):
                x[3]=f'{pnum}.{j}'
    for it in items:
        if it[0]==1 and len(it)<=7 and (it[5] in ('h2',) or 'class="part' in it[6]):
            edits.append((it[4],f'<span class="hn" aria-hidden="true">{it[3].rstrip("、")}</span>'))
    for pos,ins in sorted(edits,key=lambda e:-e[0]): body=body[:pos]+ins+body[pos:]
    data=[[a,b,c,d] if d else [a,b,c] for a,b,c,d,*_ in items]
    return body, json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
