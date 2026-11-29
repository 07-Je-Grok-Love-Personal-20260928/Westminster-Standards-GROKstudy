# -*- coding: utf-8 -*-
"""v3.4 content modules — all derived from data already on the site (no new claims):
(1) 西敏 ↔ 三项联合信条 对照索引 (creeds page), built from the per-chapter BC/HC/CD links used on the WCF page;
(2) 最常被引用的证明经文 (index page), counted from the proof-text footnotes of WCF/WLC/WSC;
(3) 信仰告白 33 章要点卡片 (memory page), from each chapter's 核心一句话 / 口诀 / 关键经文."""
import json,os,re,collections
from common import esc,h2,tabs
import bible
HERE=os.path.dirname(os.path.abspath(__file__))
S=json.load(open(os.path.join(HERE,'data','standards.json'),encoding='utf-8'))
C=json.load(open(os.path.join(HERE,'data','cci_struct.json'),encoding='utf-8'))
from content_wcf import WCF
TITLE={c['no']:c['title'] for c in S['wcf']}
ABBR={b[0]:b[2] for b in bible.BOOKS}
def _wl(n): return f'<a href="wcf.html#c{n}">{n}. {esc(TITLE[n])}</a>'
def creeds_xref():
    from build_docs import XREF
    bc=collections.defaultdict(list); ld=collections.defaultdict(list); cd=collections.defaultdict(list)
    hcq={i['q']:x['ld'] for x in C['hc'] for i in x['items']}
    for n in range(1,34):
        w=WCF[n]
        for a in w.get('bc',[]): bc[a].append(n)
        for q in w.get('hc',[]):
            if n not in ld[hcq[q]]: ld[hcq[q]].append(n)
        for h in w.get('cd',[]): cd[h].append(n)
    bct={a['no']:a['title'] for a in C['bc']}
    ldq={x['ld']:[i['q'] for i in x['items']] for x in C['hc']}
    def cat(ns):
        xs=sorted({p.strip() for n in ns for p in XREF[n][0].split(',') if p.strip()},key=lambda s:int(re.match(r'\d+',s).group()))
        xl=sorted({p.strip() for n in ns for p in XREF[n][1].split(',') if p.strip()},key=lambda s:int(re.match(r'\d+',s).group()))
        return ('、'.join(xs) or '—'),('、'.join(xl) or '—')
    def table(rows,head):
        return ('<div class="tbl"><table class="xref"><thead><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr></thead><tbody>'
                +''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>')
    r1=[]
    for a in sorted(bc):
        s,l=cat(bc[a]); r1.append((f'<a href="#bc{a}">{esc(bct[a])}</a>','<br>'.join(_wl(n) for n in bc[a]),s,l))
    r2=[]
    for d in sorted(ld):
        qs=ldq[d]; s,l=cat(ld[d])
        r2.append((f'<a href="#ld{d}">主日 {d}</a><small class="muted">（问 {qs[0]}{"–"+str(qs[-1]) if len(qs)>1 else ""}）</small>','<br>'.join(_wl(n) for n in ld[d]),s,l))
    cdn={'I':'第一项 论拣选与弃绝','II':'第二项 论基督的死与救赎','III/IV':'第三、四项 论败坏、归正','V':'第五项 论圣徒坚忍'}
    r3=[]
    for h in ['I','II','III/IV','V']:
        if h in cd: s,l=cat(cd[h]); r3.append((cdn[h],'<br>'.join(_wl(n) for n in cd[h]),s,l))
    head=('欧陆条目','西敏信仰告白','小要理问答','大要理问答')
    intro=('<p>同一套改革宗信仰，两种表述。下表把本站信仰告白逐章精解中标注的「欧陆对照」反过来排：从《比利时信条》《海德堡要理问答》《多特信经》的条目出发，'
           '找到西敏信仰告白对应的章，再顺着本站的章 ↔ 问对照找到小要理、大要理的问号。<b>这是学习用的参考索引，不表示逐字对应</b>；未列出的条目表示本站尚未标注对照。</p>')
    return (h2('西敏标准对照索引：从三项联合信条出发','🔗','xref')+'<div class="card rv">'+intro
            +tabs([('eu-pt',f'📕 比利时信条（{len(r1)}条）',table(r1,head)),('eu-pt',f'📗 海德堡（{len(r2)}个主日）',table(r2,head)),('eu-pt',f'📙 多特信经（{len(r3)}项）',table(r3,head))],'xreftabs')+'</div>')
def top_verses(n=20):
    import verses as V
    cnt=collections.Counter(); per=collections.defaultdict(collections.Counter)
    def feed(doc,refs):
        for k,txt in refs.items():
            seen=set()
            for items in bible.find_refs(txt):
                for (_,_,code,cvn) in items:
                    try: ids=bible.verses_of(code,cvn,V.vcount)
                    except Exception: continue
                    for i in ids:
                        if i in seen: continue
                        seen.add(i); cnt[i]+=1; per[i][doc]+=1
    for c in S['wcf']:
        for s in c['secs']: feed('WCF',s.get('refs',{}))
    for d in ('wlc','wsc'):
        for q in S[d]: feed(d.upper(),q.get('refs',{}))
    top=cnt.most_common(n); mx=top[0][1]
    li=''
    for r,(vid,k) in enumerate(top,1):
        c,ch,v=vid.split('.')
        p=per[vid]
        li+=(f'<li><span class="tv-r">{r}</span><span class="tv-ref">{ABBR[c]}{ch}:{v}</span>'
             f'<span class="tv-bar"><i style="--w:{k/mx*100:.1f}%"></i></span><span class="tv-n">{k}</span>'
             f'<span class="tv-d muted">信条 {p["WCF"]} · 大 {p["WLC"]} · 小 {p["WSC"]}</span></li>')
    total=sum(1 for _ in cnt)
    return (h2('最常被引用的证明经文','🏅','topverses')
            +f'<div class="card rv"><p>把三份文件全部证明经文脚注逐节展开计数（同一脚注里重复的节只算一次），共涉及 <b>{total}</b> 节经文。下面是被引用次数最多的 {n} 节——点按经文即可阅读。</p>'
            +f'<ol class="topv">{li}</ol><p class="muted small">「信条 / 大 / 小」= 该节在信仰告白、大要理问答、小要理问答的证明经文中各出现几次。</p></div>')
def wcf_cards():
    cards=''
    for n in range(1,34):
        w=WCF[n]
        cards+=(f'<details class="kc" style="--k:var(--c-{w["cat"]})"><summary><span class="kc-n">{n}</span><span class="kc-t">{w["icon"]} {esc(TITLE[n])}</span></summary>'
                f'<div class="kc-b"><p>{w["key"]}</p><p class="kc-m">🧠 {w["mem"]}</p><p class="kc-v">📍 {esc(w["verses"])}</p><a class="kc-go" href="wcf.html#c{n}">读第 {n} 章 →</a></div></details>')
    return (h2('信仰告白 33 章要点卡片','🗂️','kcards')
            +'<div class="card rv"><p class="muted" style="margin-top:0">先看章名，在心里说出这一章的核心，再点开核对：核心一句话 · 口诀 · 关键经文（可点按阅读）。</p>'
            +f'<div class="kcg">{cards}</div></div>')
