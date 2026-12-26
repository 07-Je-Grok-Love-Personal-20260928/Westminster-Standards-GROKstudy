# -*- coding: utf-8 -*-
"""v3.4 scripture reference parser + linker.
Finds Chinese Bible references in rendered HTML text and wraps them in
<span class="vr" data-v="ROM.8.28-30">…</span> (clickable popover trigger)."""
import re
BOOKS=[ # code, full names..., abbreviations...
('GEN','创世记','创','创世纪'),('EXO','出埃及记','出'),('LEV','利未记','利'),('NUM','民数记','民'),('DEU','申命记','申'),
('JOS','约书亚记','书'),('JDG','士师记','士'),('RUT','路得记','得'),('1SA','撒母耳记上','撒上'),('2SA','撒母耳记下','撒下'),
('1KI','列王纪上','王上','列王记上'),('2KI','列王纪下','王下','列王记下'),('1CH','历代志上','代上'),('2CH','历代志下','代下'),
('EZR','以斯拉记','拉'),('NEH','尼希米记','尼'),('EST','以斯帖记','斯'),('JOB','约伯记','伯'),('PSA','诗篇','诗'),
('PRO','箴言','箴'),('ECC','传道书','传'),('SNG','雅歌','歌'),('ISA','以赛亚书','赛'),('JER','耶利米书','耶'),
('LAM','耶利米哀歌','哀'),('EZK','以西结书','结'),('DAN','但以理书','但'),('HOS','何西阿书','何'),('JOL','约珥书','珥'),
('AMO','阿摩司书','摩'),('OBA','俄巴底亚书','俄'),('JON','约拿书','拿'),('MIC','弥迦书','弥'),('NAM','那鸿书','鸿'),
('HAB','哈巴谷书','哈'),('ZEP','西番雅书','番'),('HAG','哈该书','该'),('ZEC','撒迦利亚书','亚'),('MAL','玛拉基书','玛'),
('MAT','马太福音','太'),('MRK','马可福音','可'),('LUK','路加福音','路'),('JHN','约翰福音','约'),('ACT','使徒行传','徒'),
('ROM','罗马书','罗'),('1CO','哥林多前书','林前'),('2CO','哥林多后书','林后'),('GAL','加拉太书','加'),('EPH','以弗所书','弗'),
('PHP','腓立比书','腓'),('COL','歌罗西书','西'),('1TH','帖撒罗尼迦前书','帖前','提撒罗尼迦前书'),('2TH','帖撒罗尼迦后书','帖后','提撒罗尼迦后书'),
('1TI','提摩太前书','提前'),('2TI','提摩太后书','提后'),('TIT','提多书','多'),('PHM','腓利门书','门'),('HEB','希伯来书','来'),
('JAS','雅各书','雅'),('1PE','彼得前书','彼前'),('2PE','彼得后书','彼后'),('1JN','约翰一书','约一','约壹','约翰壹书'),
('2JN','约翰二书','约二','约贰','约翰贰书'),('3JN','约翰三书','约三','约叁','约翰叁书'),('JUD','犹大书','犹'),('REV','启示录','启'),
]
NAME={}
CN={}  # code -> short display name
for b in BOOKS:
    for n in b[1:]: NAME[n]=b[0]
    CN[b[0]]=b[1]
_names=sorted(NAME,key=len,reverse=True)
BK='(?:'+'|'.join(map(re.escape,_names))+')'
D=r'\d{1,3}'
VS=rf'{D}[a-c]?(?:\s*[-–—~～]\s*{D}(?:[:：]{D})?[a-c]?)?'         # verse or verse range (maybe cross-chapter)
CV=rf'{D}\s*[:：]\s*{VS}(?:\s*[,，、]\s*{VS}(?![:：\d]))*'         # ch:v[,v]
# a group: BOOK CV ( ; [BOOK] CV )*
ONE=re.compile(rf'(?<![\u4e00-\u9fff])?({BK})\s*({CV})')
CONT=re.compile(rf'(\s*[;；]\s*)(?:({BK})\s*)?({CV})')

def _norm_cv(cv):
    cv=re.sub(r'\s+','',cv).replace('：',':').replace('，',',').replace('、',',')
    cv=re.sub(r'[–—~～]','-',cv)
    return re.sub(r'(?<=\d)[a-c]','',cv)

def expand(code,cv):
    """'8:28-30,32' -> list of (code,ch,v). Cross-chapter ranges expand with the verse counts."""
    out=[]
    ch,rest=cv.split(':',1)
    ch=int(ch)
    for part in rest.split(','):
        if '-' in part:
            a,b=part.split('-',1)
            a=int(a)
            if ':' in b:
                c2,v2=map(int,b.split(':'))
                out.append((code,ch,a,c2,v2))
            else:
                out.append((code,ch,a,ch,int(b)))
        else:
            out.append((code,ch,int(part),ch,int(part)))
    return out

def key(code,cv): return code+'.'+_norm_cv(cv).replace(':','.',1)

# keep the bad-lookbehind workaround simple: match greedily and filter context manually
ONE=re.compile(rf'({BK})\s*({CV})')

def find_refs(text):
    """yield (start,end,[(code,cvnorm,start,end)]) for each linked chunk in plain text."""
    res=[]
    pos=0
    while True:
        m=ONE.search(text,pos)
        if not m: break
        s,e=m.span()
        name=m.group(1)
        # reject if preceded by a CJK char that would make the book name part of a word,
        # only for 1-char abbreviations (e.g. '大卫约3:1' unlikely; '第' etc.)
        prev=text[s-1] if s>0 else ''
        if len(name)==1 and prev and '\u4e00'<=prev<='\u9fff' and prev not in '（(见参看如引：:，,；;、和与及或又并即从到照在以由经读背据按对同于自至含]】》〉':
            pos=s+1; continue
        if prev.isdigit(): pos=e; continue
        code=NAME[name]
        items=[(s,e,code,_norm_cv(m.group(2)))]
        cur=e
        while True:
            c=CONT.match(text,cur)
            if not c: break
            if c.group(2): code=NAME[c.group(2)]
            items.append((c.start(3) if not c.group(2) else c.start(2),c.end(),code,_norm_cv(c.group(3))))
            cur=c.end()
        res.append(items)
        pos=cur
    return res

def verses_of(code,cvn,vcount):
    """list of 'CODE.ch.v' ids; vcount(code,ch)->int verses in chapter"""
    ids=[]
    for code_,c1,v1,c2,v2 in expand(code,cvn):
        c,v=c1,v1
        guard=0
        while (c,v)<=(c2,v2) and guard<400:
            ids.append(f'{code_}.{c}.{v}')
            v+=1; guard+=1
            if v>vcount(code_,c): c+=1; v=1
    return ids

_TAGS=re.compile(r'(<[^>]+>)')
SKIP_OPEN=re.compile(r'<(script|style|svg|a|h1|title|textarea|button|code|pre|summary|select|option)\b',re.I)
def link_html(body,on_ref):
    """wrap refs in text nodes. on_ref(code,cvn)->data key or None (unresolved -> left plain)."""
    parts=_TAGS.split(body)
    out=[];stack=[]
    for p in parts:
        if not p: continue
        if p[0]=='<':
            m=re.match(r'<(/?)([a-zA-Z0-9]+)',p)
            if m:
                tag=m.group(2).lower()
                if m.group(1):
                    if stack and stack[-1]==tag: stack.pop()
                elif SKIP_OPEN.match(p) and not p.endswith('/>'):
                    stack.append(tag)
                elif 'class="vr"' in p or "data-novr" in p:
                    stack.append(tag)
            out.append(p); continue
        if stack or not re.search(r'\d\s*[:：]\s*\d',p):
            out.append(p); continue
        groups=find_refs(p)
        if not groups: out.append(p); continue
        last=0;buf=[]
        for items in groups:
            for (s,e,code,cvn) in items:
                k=on_ref(code,cvn)
                if not k: continue
                buf.append(p[last:s])
                buf.append(f'<span class="vr" role="button" tabindex="0" data-v="{k}">{p[s:e]}</span>')
                last=e
        buf.append(p[last:])
        out.append(''.join(buf))
    return ''.join(out)
