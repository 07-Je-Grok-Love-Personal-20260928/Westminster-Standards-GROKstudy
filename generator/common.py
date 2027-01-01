# -*- coding: utf-8 -*-
import html, re, json
VERSION='v4.4'; DATE='2026-12-31'
SITE_TITLE='威斯敏斯特标准'
NAV_GROUPS=[
  ('①','📘','WS',[
    ('1.1','index.html','📙','小要理问答（WSC）','107问·10板块精解'),
    ('1.2','wlc.html','📗','大要理问答(WLC)','196问·15板块精解'),
    ('1.3','wcf.html','📜','信仰告白（WCF）','33章全文·逐章精解'),
    ('1.4','ws.html','📘','威斯敏斯特标准(WS)','核心全景·三份文件·圣约架构'),
  ]),
  ('②','⚖️','对比',[
    ('2.1','covenant.html','🤝','圣约与敬拜','三约·律法与福音·规范原则'),
    ('2.2','compare.html','⚖️','深度对比','三份文件对照·欧陆×西敏'),
    ('2.3','creeds.html','🕊️','信经与联合信条','三大普世信经·三项联合信条'),
  ]),
  ('③','🗺️','背景',[
    ('3.1','history.html','⏳','历史·地理','1643–1649会议·人物与处境'),
    ('3.2','atlas.html','🧭','历史地图集','14源实景地图·全球传播'),
  ]),
  ('④','🧠','记忆',[
    ('4.1','recite.html','🎙️','背诵版','干净原文·遮挡自测'),
    ('4.2','memory.html','🧠','记忆训练','背诵计划·间隔复习·闪卡'),
  ]),
  ('⑤','🧭','说明',[
    ('5.1','guide.html','🧭','导览与学习路线','三条路线·全站板块·使用说明'),
    ('5.2','sources.html','🔗','来源与术语','57条术语词典·文本来源·版本'),
  ]),
]
PAGES=[(u,ic,t) for _,_,_,items in NAV_GROUPS for _,u,ic,t,_ in items]
CATS={'rev':('启示论','📖'),'god':('神论','✨'),'man':('人论·罪','💔'),'cov':('圣约','🤝'),'chr':('基督论','✝️'),'sal':('救恩论','🌱'),'law':('律法·伦理·敬拜','📜'),'chu':('教会·圣礼','⛪'),'end':('末世论','🌅')}
PALETTES=[('aurora','晨曦','#4f46e5','#9333ea','#f59e0b'),('jade','翡翠','#059669','#0d9488','#84cc16'),('crimson','绛红金','#b91c1c','#9a3412','#ca8a04'),('ocean','深海','#0369a1','#4338ca','#06b6d4'),('sunset','暮光','#e11d48','#f97316','#a855f7'),('parchment','史卷','#8a5a2b','#9f1239','#0f766e'),('ink','水墨','#334155','#b91c1c','#a16207'),('sakura','樱粉','#be185d','#7e22ce','#f472b6'),('royal','皇家','#1e3a8a','#a16207','#eab308'),('nord','北境','#4c6a92','#2e6f6f','#d08770'),('prism','炫彩','#7c3aed','#db2777','#0891b2'),('meadow','春野','#15803d','#0369a1','#ea580c')]
# light / dark page base used by the picker previews
PBASE={'prism':('#faf7ff','#0d0b1a'),'meadow':('#f5faf4','#08130d'),'aurora':('#f6f6fb','#0b0f1a'),'jade':('#f6f6fb','#0b0f1a'),'crimson':('#fbf7ef','#0b0f1a'),'ocean':('#f6f6fb','#0b0f1a'),'sunset':('#f6f6fb','#0b0f1a'),'parchment':('#f8f3e8','#16120d'),'ink':('#f7f6f1','#111214'),'sakura':('#fdf4f7','#1a0f16'),'royal':('#f5f6fb','#0a1024'),'nord':('#eceff4','#2e3440')}
esc=lambda s: html.escape(str(s),quote=True)
def fmt(t):
    t=esc(t)
    return re.sub(r'⟦(\d+)⟧',r'<sup class="fn">\1</sup>',t)
def refs_html(refs):
    if not refs: return ''
    ks=sorted(refs,key=lambda k:int(re.sub(r'\D','',k) or 0))
    return '<div class="refs">📎 '+'；'.join(f'<b>{esc(k)}</b> {esc(refs[k].strip().rstrip("。；;，, "))}' for k in ks)+'</div>'
def qa_meta_details(refs, ann='', label_override=''):
    r=refs_html(refs)
    if not r and not ann: return ''
    if label_override:
        lbl=label_override
    else:
        ps=[]
        if r: ps.append('经文引用')
        if '逐问要点' in ann: ps.append('逐问要点')
        elif ann: ps.append('要点与对应')
        if '常见误解' in ann: ps.append('常见误解')
        lbl='📎 '+' · '.join(ps)
    return f'<details class="qa-meta"><summary>{lbl}</summary><div class="qm-body">{r}{ann}</div></details>'
def legend():
    return '<div class="legend">'+''.join(f'<span class="tag t-{k}">{v[1]} {v[0]}</span>' for k,v in CATS.items())+'</div>'
# ---------- note-marking system ----------
TERMS=['行为之约','恩典之约','救赎之约','生命之约','有效呼召','有效恩召','称义','成圣','收养','归算','预定','拣选','越过','护理','普遍恩典','规范原则','安息日','主日','主动顺服','被动顺服','中保','圣礼','三一','位格','正典','以经解经','全然败坏','原罪','本罪','坚忍','确据','道德律','礼仪律','司法律','基督徒自由','有形教会','无形教会','与基督联合','蒙恩之道','三职','降卑','升高','重生','悔改','信心','律法三用','属灵临在','化质说','天国的钥匙','预表','圣约','次因','形像','十诫','主祷文','救赎历史']
TERMS.sort(key=len,reverse=True)
BOOKS='创出利民申书士得撒王代拉尼斯伯诗箴传歌赛耶哀结但何珥摩俄拿弥鸿哈番该亚玛太可路约徒罗林加弗腓西帖提多门来雅彼犹启'
BIB=re.compile(r'(?<![\u4e00-\u9fff])((?:撒[上下]|王[上下]|代[上下]|林[前后]|帖[前后]|提[前后]|彼[前后]|约[壹贰叁一二三]|['+BOOKS+r'])\d+(?::\d+(?:[-–]\d+)?(?:,\d+)?)?(?:[-–]\d+)?(?:[；;，,]\s*\d+:\d+(?:[-–]\d+)?)*)(?=[^\d:]|$)')
REF=re.compile(r'((?:WCF|WLC|WSC|HC|BC|CD)\s?[0-9IV][0-9IV./–\-, ]*[0-9IV])')
PLACES=['耶路撒冷厅','西敏寺','日内瓦','爱丁堡','海德堡','费城','苏黎世','维登堡','都柏林','阿尔斯特','淡水','台南','普林斯顿','巴塞尔','德布勒森']
PERSONS=['加尔文','诺克斯','慈运理','布林格','乌尔西努','俄利维亚努','厄舍','德布利','卢瑟福','吉莱斯皮','亨德森','特威斯','马偕','马雅各','宾惠廉','克伦威尔','查理一世','腓德烈三世','马克米','路德']
DATERE=re.compile(r'(?<![\d:.\-–])((?:1[0-9]{3}|20[0-2][0-9])(?:[–-](?:1[0-9]{3}|20[0-2][0-9]))?年(?:\d{1,2}月(?:\d{1,2}日)?)?)')
PPRE=re.compile('(?:'+'|'.join(map(re.escape,sorted(PLACES+PERSONS,key=len,reverse=True)))+')(?!宗)')
CMP=re.compile(r'([^。；<>]*(?:侧重|不同|差异|区别|相比|而西敏|更突出|更强调|更系统|更个人)[^。；<>]*)')
NEG=['化质说','同质说','阿米念主义','阿米念派','抗辩派','反律主义','律法主义','重洗派','炼狱','弥撒献祭']
NEGRE=re.compile('|'.join(map(re.escape,sorted(NEG,key=len,reverse=True))))
DEFRE=re.compile(r'(<span class="c-term">[^<]+</span>)(就是|乃是|是指|即|是)([^。；！？<“”「」]{4,48})')
KEYRE=re.compile(r'((?:不是[^。；！？<“”，]{1,24}，?)?而是|所以)([^。；！？<“”]{2,36})')
def _balanced(x):
    return x.count('<span')==x.count('</span>') and x.count('<b>')==x.count('</b>') and x.count('<mark')==x.count('</mark>') and '<a ' not in x and '</a>' not in x
def _wrapq(s,o,c,cls,maxlen):
    out=[];i=0
    while True:
        a=s.find(o,i)
        if a<0: out.append(s[i:]);break
        b=s.find(c,a+1)
        if b<0 or b-a>maxlen: out.append(s[i:a+1]);i=a+1;continue
        seg=s[a:b+1]; pre=s[:a]
        if _balanced(seg) and pre.rfind('<')<=pre.rfind('>'): out.append(s[i:a]+f'<span class="{cls}">{seg}</span>')
        else: out.append(s[i:b+1])
        i=b+1
    return ''.join(out)
def _post(s,app=False):
    """v3.1 semantic marks: definitions (blue tint), key turns (double underline), rejected positions (red), quotes"""
    s=re.sub(r'<span class="c-term">('+NEGRE.pattern+r')</span>',r'<span class="c-neg">\1</span>',s)
    s=DEFRE.sub(lambda m:f'{m.group(1)}<span class="m-blue">{m.group(2)}{m.group(3)}</span>',s)
    parts=re.split(r'(<[^>]+>)',s); seen=set(); depth=0
    for i,p in enumerate(parts):
        if p.startswith('<'):
            if re.match(r'<(span|mark|b|a)\b',p): depth+=1
            elif re.match(r'</(span|mark|b|a)>',p): depth=max(0,depth-1)
            continue
        if depth: continue
        p=KEYRE.sub(lambda m:f'<span class="u-key">{m.group(1)}{m.group(2)}</span>',p)
        def ng(m):
            w=m.group(0)
            if w in seen: return w
            seen.add(w); return f'<span class="c-neg">{w}</span>'
        parts[i]=NEGRE.sub(ng,p)
    s=''.join(parts)
    s=_wrapq(s,'“','”','q-src',220); s=_wrapq(s,'「','」','q-sum',60)
    # v4.1: highlight genuine reasoning hinges in commentary plain segments
    _LRE=re.compile(r'因此|所以|因为|因着|以致|故此|借着|凭着|唯独|唯有|只有|并非|不是|而是|乃是|不仅|不但|而且|并且|然而|但是|首先|其次|最后|第一|第二|第三|一方面|另一方面')
    _p2=re.split(r'(<[^>]+>)',s); _d2=0
    for _i,_t in enumerate(_p2):
        if _t.startswith('<'):
            if re.match(r'<(span|mark|b|a|sup|code)\b',_t): _d2+=1
            elif re.match(r'</(span|mark|b|a|sup|code)>',_t): _d2=max(0,_d2-1)
        elif _d2==0 and _t:
            _p2[_i]=_LRE.sub(lambda m:f'<span class="mk-logic">{m.group(0)}</span>',_t)
    s=''.join(_p2)
    if app:
        m=re.match(r'((?:(?!<(?:p|ul|ol|li|br|div|table)\b)[^。！])*?[。！])',s,flags=re.S)
        if m and _balanced(m.group(1)) and 6<len(re.sub('<[^>]+>','',m.group(1)))<120:
            s=f'<span class="m-green">{m.group(1)}</span>'+s[m.end():]
    return s
def mk(s, cmp=False, app=False):
    """apply the documented marking system to commentary html (not to source texts)"""
    s=s.replace('<span class="hard">','<span class="u-err">').replace('<span class="key">','<span class="c-term">')
    out=[]; depth=0; used=set()
    for tok in re.split(r'(<[^>]+>)',s):
        if tok.startswith('<'):
            t=tok[1:].split()[0].rstrip('>') if len(tok)>2 else ''
            if t in ('a','mark','span','b','sup','summary','code'): depth+=1
            elif t in ('/a','/mark','/span','/b','/sup','/summary','/code'): depth=max(0,depth-1)
            out.append(tok); continue
        if depth==0 and tok:
            tok=BIB.sub(lambda m:f'<span class="u-bib">{m.group(1)}</span>' if re.search(r'\d',m.group(1)) and (':' in m.group(1) or len(m.group(1))<=6) else m.group(1),tok)
            tok=REF.sub(r'<span class="c-ref">\1</span>',tok)
            def term(m):
                w=m.group(0)
                if w in used: return w
                used.add(w); return f'<span class="c-term">{w}</span>'
            # only in plain segments (avoid inside newly inserted spans)
            parts=re.split(r'(<span class="(?:u-bib|c-ref)">.*?</span>)',tok)
            tok=''.join(p if p.startswith('<span') else re.sub('|'.join(map(re.escape,TERMS)),term,p) for p in parts)
            # v3.0: dates (every occurrence), places & persons (first occurrence per block)
            parts=re.split(r'(<[^>]+>[^<]*</span>)',tok)
            def pp(m):
                w=m.group(0)
                if w in used: return w
                used.add(w); return f'<span class="{"hl-place" if w in PLACES else "hl-person"}">{w}</span>'
            tok=''.join(p if p.startswith('<') else PPRE.sub(pp,DATERE.sub(r'<span class="hl-date">\1</span>',p)) for p in parts)
            if cmp:
                parts=re.split(r'(<[^>]+>)',tok)
                tok=''.join(p if p.startswith('<') else CMP.sub(lambda m:f'<span class="u-cmp">{m.group(1)}</span>' if len(m.group(1))>5 else m.group(1),p) for p in parts)
        out.append(tok)
    return _post(''.join(out),app)
BOOT='''<script>(function(){try{var d=document.documentElement,g=function(k){var v=localStorage.getItem('wsg_'+k);return v?JSON.parse(v):null};var m=g('mode')||'auto';var t=m==='auto'?(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):m;d.dataset.theme=t;d.dataset.palette=g('palette')||'aurora';var ms=g('msys')||(g('mark')==='off'?'off':'highlighter');d.dataset.msys=ms;d.dataset.mpal=g('mpal')||'fresh';var mo=g('mkoff');if(Array.isArray(mo))mo.forEach(function(c){d.setAttribute('data-mk-no-'+c,'1')});var mc=g('mkc');if(mc&&typeof mc==='object')Object.keys(mc).forEach(function(k){if(/^#[0-9a-f]{6}$/i.test(mc[k])){d.setAttribute('data-mk-c-'+k,'1');d.style.setProperty('--uc-'+k,mc[k])}});if(g('motion')==='off')d.classList.add('no-motion');var w=g('tocw');if(w>=220)d.style.setProperty('--toc-w',w+'px');var R=matchMedia('(prefers-reduced-motion: reduce)').matches,C=window.CSS&&CSS.supports;if(g('glass')!=='off'&&g('motion')!=='off'&&!R&&(navigator.deviceMemory||8)>=4&&(navigator.hardwareConcurrency||8)>=4&&C&&(CSS.supports('backdrop-filter','blur(2px)')||CSS.supports('-webkit-backdrop-filter','blur(2px)')))d.classList.add('glass');if(g('compact')==='on')d.classList.add('compact');}catch(e){}})();</script>'''
MAPCSS='\n<link rel="stylesheet" href="assets/css/maps.css?v='+VERSION+'">'
BIBLE_NOTE=('<b>圣经经文弹窗</b>：点按正文或括号中的经文出处（如“罗9:11”“罗8:28-30”）即可弹出对应经文，再次点击该出处或点击空白处/✕即可关闭。'
  '全站经文默认使用<b>《中文和合本修订版》（和合本 2010 / RCUV）</b>，© 2006, 2010 香港圣经公会；极少数未收录节次自动回退至 1919 年官话和合本（公有领域）。'
  '弹窗底部「上下文 ↗」可跳转阅读整章。')
def srcnotes(fn,body):
    """v3.4: pull every source / conversion / licensing note (marked data-srcnote) out of the body
    and gather them, de-duplicated, in one collapsible 「说明与来源」 section at the very bottom."""
    notes=[]
    def grab(m):
        t=m.group(2).strip()
        if t not in notes: notes.append(t)
        return ''
    body=re.sub(r'<(p|span) data-srcnote>(.*?)</\1>',grab,body,flags=re.S)
    common=('西敏三份文件中文正文：<a href="https://rtf-usa.com" target="_blank" rel="noopener">RTF-USA</a>《威斯敏斯特标准》简体中文新版（贾少彬 译，© 2024 RTF-USA，免费分发）。'
      '三大普世信经与三项联合信条原文：<a href="https://ccifellowship.org/books/book-of-praise" target="_blank" rel="noopener">ccifellowship.org</a>（中国改革宗教会《敬拜手册》），逐字照录。'
      '网页由本站脚本从上述来源转为 HTML（分段、脚注经文与排版为本站整理，文字未改）。')
    tail=['解读、图表、记忆法、地图与故事线为本站学习整理，仅供学习，不代表任何教会的官方解释；“ ”内为逐字原文，「 」内为术语或概括。','完整来源与致谢、版本记录见 <a href="sources.html">来源与致谢</a> 页。']
    cat_lg = ('<b>主题色标说明</b>：' + legend()) if ('class="tag t-' in body or 'bl-rev' in body) else ''
    items=notes+([cat_lg] if cat_lg else [])+[common]+([BIBLE_NOTE] if 'class="vr"' in body else [])+tail
    li=''.join(f'<li>{x}</li>' for x in items)
    return body+f'''<section class="srcnotes" id="notes" data-lv="1" data-toc="说明与来源"><details class="sn"><summary><span class="sn-t">📎 说明与来源</span><span class="sn-s">来源 · 译本 · 转换 · 许可（{len(items)} 条）</span></summary><ol class="sn-l">{li}</ol></details></section>'''
def mark_strip():
    return ('<div class="mark-strip" role="group" aria-label="十大全文标记体系">'
      '<div class="ms-row ms-sys">'
      '<span class="ms-lbl">🖍️ 十大标记</span>'
      '<button type="button" data-msys="highlighter" aria-pressed="true">🌸 晨露手账</button>'
      '<button type="button" data-msys="blueprint" aria-pressed="false">📐 逻辑蓝图</button>'
      '<button type="button" data-msys="editorial" aria-pressed="false">🏛️ 改革宗古籍</button>'
      '<button type="button" data-msys="neon" aria-pressed="false">💎 宝石高光</button>'
      '<button type="button" data-msys="minimal" aria-pressed="false">🌿 极简青瓷</button>'
      '<button type="button" data-msys="flashcard" aria-pressed="false">🧠 记忆闪卡</button>'
      '<button type="button" data-msys="morandi" aria-pressed="false">🎨 莫兰迪水彩</button>'
      '<button type="button" data-msys="speedread" aria-pressed="false">⚡ 速读金标</button>'
      '<button type="button" data-msys="glass" aria-pressed="false">🌊 海洋琉璃</button>'
      '<button type="button" data-msys="vermilion" aria-pressed="false">🖋️ 朱批眉注</button>'
      '<button type="button" data-msys="off" aria-pressed="false">⬜ 纯净无标</button>'
      '<button type="button" class="ms-cloze" data-opt="cloze" aria-pressed="false">🙈 遮挡自测</button>'
      '</div>'
      '<div class="ms-row ms-pal" role="group" aria-label="标记配色方案">'
      '<span class="ms-lbl">🎨 标色</span>'
      '<button type="button" data-mpal="fresh" aria-pressed="true"><i class="mp-dots" style="--d1:#fef08a;--d2:#38bdf8;--d3:#10b981;--d4:#fb7185"></i>清新马卡龙</button>'
      '<button type="button" data-mpal="botanical" aria-pressed="false"><i class="mp-dots" style="--d1:#fde68a;--d2:#14b8a6;--d3:#22c55e;--d4:#f97316"></i>森系水彩</button>'
      '<button type="button" data-mpal="jewel" aria-pressed="false"><i class="mp-dots" style="--d1:#fcd34d;--d2:#2563eb;--d3:#059669;--d4:#db2777"></i>宝石手账</button>'
      '<button type="button" data-mpal="ink" aria-pressed="false"><i class="mp-dots" style="--d1:#f3e5ab;--d2:#1e3a5f;--d3:#166534;--d4:#991b1b"></i>学术墨韵</button>'
      '<span class="ms-fc-tip">💡 记忆闪卡模式下，点击任意高亮卡片可单独遮挡/揭晓 · 右上角 🎨 支持自定义各层颜色</span>'
      '</div>'
      '</div>')
def page(fn,title,body,head='',js='',desc='',bottom=''):
    from toc import outline
    if fn not in ('creeds.html','wsc.html'):
        from markup import mark_page_prose
        body=mark_page_prose(body)
    import verses; body=verses.link(fn,body)
    body=srcnotes(fn,body)
    body,tocdata=outline(fn,body)
    nav_parts=[]
    for gn,gic,gt,items in NAV_GROUPS:
        gon=any(u==fn for _,u,_,_,_ in items)
        links=''.join(f'<a href="{u}" class="{"on" if u==fn else ""}"><span class="pn">{pn}</span><span class="pi2">{ic}</span><span class="pt2"><b>{t}</b><small>{sub}</small></span></a>' for pn,u,ic,t,sub in items)
        nav_parts.append(f'<div class="ng{" on" if gon else ""}"><button type="button" class="ngb" aria-haspopup="true" aria-expanded="false"><span class="gn">{gn}</span><span class="gi">{gic}</span><span class="gt">{gt}</span><i>▾</i></button><div class="ndd" role="menu"><b class="ndh">{gn} {gt}</b>{links}</div></div>')
    nav=''.join(nav_parts)
    sw=''.join(f'<button class="sw" data-pal="{k}" title="{n}" aria-label="配色：{n}" style="--s1:{a};--s2:{b};--s3:{c};--l:{PBASE[k][0]};--d:{PBASE[k][1]}"><span class="pv" aria-hidden="true"><i class="pv-l"><em></em><u></u><u></u></i><i class="pv-d"><em></em><u></u><u></u></i></span><span class="nm">{n}</span></button>' for k,n,a,b,c in PALETTES)
    from content_v2 import LEGEND, CALLOUTS
    lg=''.join((f'<li class="lgh">{b}</li>' if a is None else f'<li><span class="lgx">{a}</span><span>{b}</span></li>') for a,b in LEGEND)
    lc=''.join(f'<li><span class="lgc {k}">{i}</span><span>{n}</span></li>' for k,i,n in CALLOUTS)
    try:
        from content_v37 import GLOSSARY
        gjs='<script type="application/json" id="glossData">'+json.dumps({t:d for t,d in GLOSSARY},ensure_ascii=False)+'</script>'
    except Exception:
        gjs=''
    js=(js or '')+gjs
    return f'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light" data-palette="aurora" data-msys="highlighter" data-mpal="fresh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)} | {SITE_TITLE}</title>
<meta name="description" content="{esc(desc or '《威斯敏斯特信仰告白》《大要理问答》《小要理问答》全文与深度解读：历史时间线、故事线、地图、圣经神学、圣约神学、欧陆改革宗与长老会正统视角、背诵与记忆训练。')}">
<meta name="theme-color" content="#4f46e5">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>📘</text></svg>">
{BOOT}
<link rel="stylesheet" href="assets/css/style.css?v={VERSION}">{MAPCSS if ('class="mapbox"' in body or 'cfchart' in body) else ''}
{head}
<script src="assets/js/app.js?v={VERSION}" defer></script>
<script type="speculationrules">{{"prerender":[{{"source":"document","where":{{"and":[{{"selector_matches":"a[href*='.html']:not([href^=http])"}},{{"not":{{"selector_matches":"[target=_blank]"}}}}]}},"eagerness":"conservative"}}],"prefetch":[{{"source":"document","where":{{"and":[{{"selector_matches":".topnav a, .navcard, .fab a, .cta a, .mapnav a, .pgnav a"}},{{"not":{{"selector_matches":"[target=_blank]"}}}}]}},"eagerness":"moderate"}}]}}</script>
</head>
<body>
<div class="backdrop" aria-hidden="true"><i></i><i></i><i></i></div>
<header class="topbar">
  <button class="iconbtn" id="tocBtn" title="显示/隐藏目录" aria-label="目录">☰</button>
  <nav class="topnav">{nav}</nav>
  <button class="iconbtn" id="themeBtn" title="主题与标注系统" aria-label="主题与标注系统">🎨</button>
</header>
<div class="progress"><i></i></div>
<div class="scrim"></div>
<div class="pop" id="themePanel" role="dialog" aria-label="主题与标注系统">
  <h4>🎨 配色主题</h4><div class="swatches">{sw}</div>
  <h4>🌗 明暗</h4><div class="seg" id="modeSeg"><button data-mode="light">☀️ 浅色</button><button data-mode="dark">🌙 深色</button><button data-mode="auto">🖥️ 跟随系统</button></div>
  <h4>⚙️ 体验</h4><div class="seg" id="optSeg"><button data-opt="motion">✨ 动画效果</button><button data-opt="glass">🧊 毛玻璃</button><button data-opt="compact">📐 紧凑边距</button></div>
  <p class="muted small" style="margin-top:4px">「紧凑边距」仅在手机宽度（≤420px）把外边距收到约 6–8px；默认关闭。</p>
  <h4>🖍️ 十大全文标记体系（风格迥异 · 一键切换/关闭）</h4>
  <div class="seg seg-sys" id="markSeg"><button type="button" data-msys="highlighter">🌸 晨露手账</button><button type="button" data-msys="blueprint">📐 逻辑蓝图</button><button type="button" data-msys="editorial">🏛️ 改革宗古籍</button><button type="button" data-msys="neon">💎 宝石高光</button><button type="button" data-msys="minimal">🌿 极简青瓷</button><button type="button" data-msys="flashcard">🧠 记忆闪卡</button><button type="button" data-msys="morandi">🎨 莫兰迪水彩</button><button type="button" data-msys="speedread">⚡ 速读金标</button><button type="button" data-msys="glass">🌊 海洋琉璃</button><button type="button" data-msys="vermilion">🖋️ 朱批眉注</button><button type="button" data-msys="off">⬜ 纯净无标</button></div>
  <h4>🌈 标记配色方案（4 套预设 + 实时自定义取色）</h4>
  <div class="seg" id="mpalSeg"><button type="button" data-mpal="fresh"><i class="mp-dots" style="--d1:#fef08a;--d2:#38bdf8;--d3:#10b981;--d4:#fb7185"></i>清新马卡龙</button><button type="button" data-mpal="botanical"><i class="mp-dots" style="--d1:#fde68a;--d2:#14b8a6;--d3:#22c55e;--d4:#f97316"></i>森系水彩</button><button type="button" data-mpal="jewel"><i class="mp-dots" style="--d1:#fcd34d;--d2:#2563eb;--d3:#059669;--d4:#db2777"></i>宝石手账</button><button type="button" data-mpal="ink"><i class="mp-dots" style="--d1:#f3e5ab;--d2:#1e3a5f;--d3:#166534;--d4:#991b1b"></i>学术墨韵</button></div>
  <div class="mk-pickers" id="mkPickers">
    <label><span>核心金句</span><input type="color" data-mkcolor="thesis" value="#b45309" aria-label="核心金句自定义颜色"></label>
    <label><span>神圣主体</span><input type="color" data-mkcolor="divine" value="#92400e" aria-label="神圣主体自定义颜色"></label>
    <label><span>神学概念</span><input type="color" data-mkcolor="term" value="#0369a1" aria-label="神学概念自定义颜色"></label>
    <label><span>逻辑枢纽</span><input type="color" data-mkcolor="logic" value="#7c3aed" aria-label="逻辑枢纽自定义颜色"></label>
    <label><span>本分要求</span><input type="color" data-mkcolor="duty" value="#047857" aria-label="本分要求自定义颜色"></label>
    <label><span>禁止警示</span><input type="color" data-mkcolor="warn" value="#be123c" aria-label="禁止警示自定义颜色"></label>
    <button type="button" class="mk-reset" id="mkColorReset">↺ 恢复默认配色</button>
  </div>
  <h4>🎛️ 7 层独立开关（点击隐藏/显示某类标记）</h4>
  <div class="mk-cats" id="mkCatToggles">
    <button type="button" data-mkcat="thesis" aria-pressed="true"><span class="mk-thesis">核心金句</span></button>
    <button type="button" data-mkcat="divine" aria-pressed="true"><span class="mk-divine">神圣主体</span></button>
    <button type="button" data-mkcat="term" aria-pressed="true"><span class="mk-term">神学概念</span></button>
    <button type="button" data-mkcat="logic" aria-pressed="true"><span class="mk-logic">逻辑枢纽</span></button>
    <button type="button" data-mkcat="enum" aria-pressed="true"><span class="mk-enum">结构分点</span></button>
    <button type="button" data-mkcat="duty" aria-pressed="true"><span class="mk-duty">本分要求</span></button>
    <button type="button" data-mkcat="warn" aria-pressed="true"><span class="mk-warn">禁止警示</span></button>
  </div>
  <div class="lgmodes" style="margin-top:8px"><button type="button" data-opt="cloze">🙈 遮挡自测<small>遮挡核心金句与教义锚点，点一下揭晓；「记忆闪卡」下点高亮卡片可单独遮挡</small></button></div>
  <details class="tp-leg">
    <summary>🖊 标注系统（全站统一 · 7层欧陆改革宗精标图例）</summary>
    <div class="tp-leg-body">
      <ul class="lglist">
        <li class="lgh">WS 正文与全站 6 层语义标记（字号 · 底纹 · 字体色 · 波浪/虚线/点线 · 胶囊）</li>
        <li><span class="lgx"><span class="mk-thesis">核心本质金句</span></span><span>放大字号 + 荧光水彩底纹，直指每问/每节神学本质</span></li>
        <li><span class="lgx"><span class="mk-divine">三一神圣主体</span></span><span>尊贵琥珀/圣金凸显圣父、圣子、圣灵、中保与救赎主，确立以神为中心的阅读视角</span></li>
        <li><span class="lgx"><span class="mk-term">神学核心概念</span></span><span>柔和色块徽章，锁定关键教义锚点（称义、恩典之约、三职等）</span></li>
        <li><span class="lgx"><span class="mk-logic">逻辑枢纽</span></span><span>彩色虚线下划线，一眼看清因果、转折与唯独限定</span></li>
        <li><span class="lgx"><span class="mk-enum">结构分点</span></span><span>精巧圆角胶囊，标明一二三并列与先知/祭司/君王架构</span></li>
        <li><span class="lgx"><span class="mk-duty">信徒本分要求</span></span><span>清新翡翠波浪下划线，突出诫命要求与信仰回应</span></li>
        <li><span class="lgx"><span class="mk-warn">禁止与警示</span></span><span>柔粉底纹 + 点状底线，与「本分要求」形成鲜明正反对立</span></li>
        {lg}
      </ul>
      <h4>🧠 用标注记忆：三遍法</h4><ol class="lgsteps"><li><b>读</b>：先只看<mark>黄色荧光</mark>与<span class="u-key">双下划线</span>，抓结论与论证。</li><li><b>理</b>：切到「🧭 逻辑骨架」或「🧠 背诵抓手」，顺着因果连接词与神学锚点 30 秒复述结构；需纯粹阅读可随时切「⬜ 纯净无标」。</li><li><b>背</b>：开「🙈 遮挡背诵」，先说出空格内容，再点开核对。</li></ol>
      <h4>🧩 提示框</h4><ul class="lglist two">{lc}</ul>
    </div>
  </details>
  <p class="muted small" style="margin-top:8px">设置保存在本机浏览器。全站使用浏览器原生滚动（手机、触控板最顺滑）；毛玻璃只用于导航按钮、目录标题和面板等小元素，低配设备或「减少动态效果」时自动关闭。</p>
</div>
<div class="layout">
  <aside class="toc" aria-label="目录">
    <div class="toc-hd"><h4>📑 本页目录</h4><button type="button" class="tc-x" id="tocClose" title="隐藏目录" aria-label="隐藏目录">✕</button></div>
    <div class="toclv" role="group" aria-label="目录展开层级"><span>展开到</span><button type="button" data-lv="1" aria-pressed="false">1级</button><button type="button" data-lv="2" aria-pressed="false">2级</button><button type="button" data-lv="3" aria-pressed="false">3级</button><button type="button" data-lv="9" aria-pressed="false">全部</button></div>
    <input id="tocFilter" type="search" placeholder="🔍 筛选目录…" aria-label="筛选目录">
    <ol id="tocList" class="tree"></ol>
    <script type="application/json" id="tocData">{tocdata}</script>
  </aside>
  <main><div class="wrap">
{body}
{f'<section class="page-bottom-meta">{bottom}</section>' if bottom else ''}
<footer class="foot">
  <div class="foot-brand"><a class="brand" href="index.html"><span class="logo">📘</span><span class="t"><b>威斯敏斯特标准</b><small>GROKstudy {VERSION}</small></span></a></div>
  <div><b>西敏标准 · 深度学习站</b>（威斯敏斯特标准-{DATE.replace('-','')}-{VERSION}-GROKstudy）</div>
  <div class="muted">版本 {VERSION} · 更新于 {DATE}（美国太平洋时间） · <a href="sources.html">来源与致谢</a> · <a href="https://github.com/07-Je-Grok-Love-Personal-20260928/Westminster-Standards-GROKstudy" target="_blank" rel="noopener">源码</a></div>
</footer>
  </div></main>
</div>
<nav class="fab" aria-label="快捷导航">
  <div class="fab-items" id="fabItems">
    <a href="index.html" class="fab-b" title="首页" aria-label="首页"><span aria-hidden="true">🏠</span></a>
    <button type="button" class="fab-b" data-act="toc" title="本页目录" aria-label="本页目录"><span aria-hidden="true">☰</span></button>
    <button type="button" class="fab-b" data-act="back" title="后退" aria-label="后退"><span aria-hidden="true">←</span></button>
    <button type="button" class="fab-b" data-act="fwd" title="前进" aria-label="前进"><span aria-hidden="true">→</span></button>
    <button type="button" class="fab-b" data-act="top" title="回到顶部" aria-label="回到顶部"><span aria-hidden="true">↑</span></button>
    <button type="button" class="fab-b" data-act="bottom" title="到页面底部" aria-label="到页面底部"><span aria-hidden="true">↓</span></button>
  </div>
  <button type="button" class="fab-main" aria-expanded="false" aria-controls="fabItems" title="快捷导航" aria-label="快捷导航（阅读进度）"><svg viewBox="0 0 44 44" aria-hidden="true"><circle class="fr0" cx="22" cy="22" r="19"/><circle class="fr1" cx="22" cy="22" r="19" pathLength="100"/></svg><span class="fab-ic" aria-hidden="true">••</span></button>
</nav>
{js}
</body></html>'''
MERMAID_JS=''   # mermaid is lazy-loaded by app.js when a diagram scrolls near the viewport
def _chars(h):
    t=re.sub(r'<template>.*?</template>','',h,flags=re.S)
    t=re.sub(r'<details(?![^>]*\bopen\b)[^>]*>\s*<summary>(.*?)</summary>.*?</details>',r'\1\n',t,flags=re.S)
    return len(re.sub(r'<[^>]+>','',t))
def _blocks(h):
    return len(re.findall(r'<(?:p|li|h3|h4|summary|tr|div class="(?:qa|callout|card|refs|tabs|tbar))\b',h))
def lzb(h,f=1.0,pre=0):
    """v3.1 lazily hydrated block: content waits in a <template> (no DOM/style cost) until it nears the viewport.
    Size estimate is width-aware via CSS (--n chars x --pc px per char + --b px of block chrome)."""
    return f'<div class="lz" style="--n:{int(_chars(h)*f)};--b:{_blocks(h)*26+pre}px"><template>{h}</template></div>'
def lzd(summary,body,attrs=''):
    """closed <details> whose body is hydrated on first open"""
    return f'<details class="lzd"{(" "+attrs) if attrs else ""}><summary>{summary}</summary><template>{body}</template></details>'
def h2(t,icon,id=None,toc=None):
    return f'<h2 class="h rv"{f" id={chr(34)}{id}{chr(34)}" if id else ""}{f" data-toc={chr(34)}{esc(toc)}{chr(34)}" if toc else ""}><span class="ic">{icon}</span><span>{t}</span></h2>'
def part(title,icon,id,sub=''):
    """v3.3: level-1 outline band (numbered 一、二… by toc.outline)"""
    return f'<div class="part rv" id="{id}" data-lv="1" data-toc="{esc(icon+' '+title)}"><span class="pi">{icon}</span><span class="pt">{title}</span>{f'<span class="ps">{sub}</span>' if sub else ''}</div>'
def h3(t,id=None,toc=None):
    return f'<h3 class="h"{f" id={chr(34)}{id}{chr(34)}" if id else ""}{f" data-toc={chr(34)}{esc(toc)}{chr(34)}" if toc else ""}>{t}</h3>'
def callout(kind,label,content,raw=False):
    return f'<div class="callout {kind}"><b class="lbl">{label}</b>{content if raw else mk(content, cmp=kind in ("eu-pt","pr-pt"), app=kind=="app-pt")}</div>'
def tabs(items,uid):
    """items: list of (kind,label,html) -> accessible tab panel (CSS-only fallback shows all)"""
    btns=''.join(f'<button role="tab" class="tb {k}{" on" if i==0 else ""}" aria-selected="{"true" if i==0 else "false"}" data-i="{i}">{l}</button>' for i,(k,l,h) in enumerate(items))
    pans=''.join(f'<div role="tabpanel" class="tp callout {k}{" on" if i==0 else ""}" data-i="{i}"><b class="lbl">{l}</b>{h}</div>' for i,(k,l,h) in enumerate(items))
    return f'<div class="tabs" id="{uid}"><div class="tbar" role="tablist">{btns}</div>{pans}</div>'
def bars(rows,unit='',maxv=None,cls=''):
    """rows: (label,value,color,href) -> animated CSS bar chart (real data)"""
    mx=maxv or max(v for _,v,_,_ in rows)
    return '<div class="bars '+cls+'">'+''.join(f'<a class="bar" {f"href={chr(34)}{h}{chr(34)}" if h else ""} style="--w:{v/mx:.4f};--c:{c}"><span class="bl">{l}</span><span class="bt"><i></i></span><span class="bv">{v}{unit}</span></a>' for l,v,c,h in rows)+'</div>'
def donut(parts,center,sub=''):
    """parts: (label,value,color) -> conic-gradient donut with legend"""
    tot=sum(v for _,v,_ in parts); acc=0; segs=[]
    for l,v,c in parts:
        segs.append(f'{c} {acc/tot*360:.1f}deg {(acc+v)/tot*360:.1f}deg'); acc+=v
    lg=''.join(f'<li><i style="background:{c}"></i>{l}<b>{v}</b></li>' for l,v,c in parts)
    return f'<div class="donut rv"><div class="ring" style="background:conic-gradient({",".join(segs)})"><div class="hole"><b>{center}</b><small>{sub}</small></div></div><ul>{lg}</ul></div>'
