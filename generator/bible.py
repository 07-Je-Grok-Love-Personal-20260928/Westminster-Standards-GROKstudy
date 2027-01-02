# -*- coding: utf-8 -*-
"""v5.0 scripture reference parser + linker.
Supports single-verse, multi-verse, cross-chapter verse ranges, single-chapter books (e.g. 犹4, 犹大书24-25),
single-chapter refs (e.g. 创3, 以赛亚书53, 罗马书第1章), and multi-chapter refs (e.g. 创1-3, 罗1-8, 希伯来书 8-10 章).
Wraps them in <span class="vr" role="button" tabindex="0" data-v="...">...</span>."""
import re

BOOKS = [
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

MAX_CH = {
    'GEN':50,'EXO':40,'LEV':27,'NUM':36,'DEU':34,'JOS':24,'JDG':21,'RUT':4,'1SA':31,'2SA':24,
    '1KI':22,'2KI':25,'1CH':29,'2CH':36,'EZR':10,'NEH':13,'EST':10,'JOB':42,'PSA':150,'PRO':31,
    'ECC':12,'SNG':8,'ISA':66,'JER':52,'LAM':5,'EZK':48,'DAN':12,'HOS':14,'JOL':3,'AMO':9,
    'OBA':1,'JON':4,'MIC':7,'NAM':3,'HAB':3,'ZEP':3,'HAG':2,'ZEC':14,'MAL':4,
    'MAT':28,'MRK':16,'LUK':24,'JHN':21,'ACT':28,'ROM':16,'1CO':16,'2CO':13,'GAL':6,'EPH':6,
    'PHP':4,'COL':4,'1TH':5,'2TH':3,'1TI':6,'2TI':4,'TIT':3,'PHM':1,'HEB':13,'JAS':5,
    '1PE':5,'2PE':3,'1JN':5,'2JN':1,'3JN':1,'JUD':1,'REV':22,
}
SINGLE_CH = {'OBA', 'PHM', '2JN', '3JN', 'JUD'}

NAME = {}
CN = {}
for b in BOOKS:
    for n in b[1:]:
        NAME[n] = b[0]
    CN[b[0]] = b[1]

_names = sorted(NAME, key=len, reverse=True)
BK = '(?:' + '|'.join(map(re.escape, _names)) + ')'
D = r'\d{1,3}'
VS = rf'{D}[a-c]?(?:\s*[-–—~～]\s*{D}(?:[:：]{D})?[a-c]?)?'
CV = rf'{D}\s*[:：]\s*{VS}(?:\s*[,，、]\s*{VS}(?![:：\d]))*'
# Chapter-only or multi-chapter: e.g. 第1章, 1-3章, 3, 1–2, 8-10 章
CH_ONLY = rf'(?:第\s*)?{D}(?:\s*[-–—~～]\s*{D})?(?:\s*章)?(?![:：\d])'
SPEC = rf'(?:{CV}|{CH_ONLY})'

ONE = re.compile(rf'({BK})\s*({SPEC})')
CONT = re.compile(rf'(\s*[;；]\s*)(?:({BK})\s*)?({SPEC})')

_BAD_NEXT_1CHAR = re.compile(r'^\s*(?:px|em|rem|%|年|月|日|天|时|分|秒|人|位|名|个|条|问|节|页|处|字|行|段|万|千|百|亿|公里|米|里|倍|种|类|次|本|卷|篇|幅|张|套|组|项|步|层|级|版)')
_BAD_PREV_YUE = re.compile(r'(?:收到|大约|大|共|有|为|历时|距今|长达|高达|宽|厚|重|占|达|近|仅|余|多|少|前|后|在|公元|主前|主后|相隔|持续|覆盖|耗时|需|每|总计|合计|平均|超过|不足|少于|多于|将近|大概|左右)\s*$')
_ALLOWED_PREV = set('（(见参看如引：:，,；;、和与及或又并即从到照在以由经读背据按对同于自至含]】》〉 \t\n「『"\'·—–-')

def _norm_spec(code, raw):
    s = raw.strip()
    has_ch_word = ('章' in s) or ('第' in s)
    s = s.replace('第', '').replace('章', '')
    s = re.sub(r'\s+', '', s).replace('：', ':').replace('，', ',').replace('、', ',')
    s = re.sub(r'[–—~～]', '-', s)
    s = re.sub(r'(?<=\d)[a-c]', '', s)
    # Single-chapter books without ':' and without explicit '章' -> treat as verses of chapter 1 (e.g. 犹4 -> 1:4, 犹20-21 -> 1:20-21)
    if code in SINGLE_CH and ':' not in s and not has_ch_word:
        return '1:' + s
    return s

def is_chapter_ref(cvn):
    return ':' not in cvn

def _valid_spec(code, cvn):
    maxc = MAX_CH.get(code, 0)
    if not maxc:
        return False
    if ':' in cvn:
        try:
            ch = int(cvn.split(':', 1)[0])
        except ValueError:
            return False
        return 1 <= ch <= maxc
    # chapter-only or multi-chapter: '3' or '1-3'
    parts = cvn.split('-')
    try:
        if len(parts) == 1:
            c1 = int(parts[0])
            return 1 <= c1 <= maxc
        elif len(parts) == 2:
            c1, c2 = int(parts[0]), int(parts[1])
            return 1 <= c1 <= c2 <= maxc and (c2 - c1) <= 15
    except ValueError:
        return False
    return False

def expand(code, cv):
    """'8:28-30,32' -> list of (code,c1,v1,c2,v2). Chapter-only handled separately via chapters_of()."""
    out = []
    ch, rest = cv.split(':', 1)
    ch = int(ch)
    for part in rest.split(','):
        if '-' in part:
            a, b = part.split('-', 1)
            a = int(a)
            if ':' in b:
                c2, v2 = map(int, b.split(':'))
                out.append((code, ch, a, c2, v2))
            else:
                out.append((code, ch, a, ch, int(b)))
        else:
            out.append((code, ch, int(part), ch, int(part)))
    return out

def chapters_of(cvn):
    """For chapter-only or multi-chapter cvn ('3' or '1-3'), return list of chapter ints."""
    if '-' in cvn:
        a, b = map(int, cvn.split('-', 1))
        return list(range(a, b + 1))
    return [int(cvn)]

def key(code, cv):
    cvn = _norm_spec(code, cv) if ('第' in cv or '章' in cv or '：' in cv or ' ' in cv) else cv
    return code + '.' + cvn.replace(':', '.', 1)

def find_refs(text):
    """Return list of groups, each a list of (start, end, code, cvnorm)."""
    res = []
    pos = 0
    while True:
        m = ONE.search(text, pos)
        if not m:
            break
        s, e = m.span()
        name = m.group(1)
        raw_spec = m.group(2)
        prev = text[s - 1] if s > 0 else ''
        after = text[e:e + 12]

        # Guard 1: preceding digit or CJK word boundary for 1-char book abbreviations
        if prev.isdigit():
            pos = e
            continue
        if len(name) == 1 and prev and '\u4e00' <= prev <= '\u9fff' and prev not in _ALLOWED_PREV:
            pos = s + 1
            continue

        code = NAME[name]
        cvn = _norm_spec(code, raw_spec)
        is_ch = is_chapter_ref(cvn)

        # Guard 2: '约' without ':' is frequently Chinese "approximately" (约 6-8px, 约270年, 约400)
        if name == '约' and is_ch:
            if _BAD_NEXT_1CHAR.match(after) or _BAD_PREV_YUE.search(text[max(0, s - 8):s]):
                pos = s + 1
                continue
            # Also require explicit '章' or scripture-list punctuation for bare '约 + num'
            has_ch_word = ('章' in raw_spec) or ('第' in raw_spec)
            if not has_ch_word and prev not in '（(；;、，,':
                pos = s + 1
                continue

        # Guard 3: any 1-char book name without ':' followed by unit words (年/px/%/人/个/条...)
        if len(name) == 1 and is_ch and _BAD_NEXT_1CHAR.match(after):
            pos = s + 1
            continue

        # Guard 4: validate chapter bounds
        if not _valid_spec(code, cvn):
            pos = s + 1
            continue

        items = [(s, e, code, cvn)]
        cur = e
        while True:
            c = CONT.match(text, cur)
            if not c:
                break
            nbk = c.group(2)
            nspec = c.group(3)
            ncode = NAME[nbk] if nbk else code
            ncvn = _norm_spec(ncode, nspec)
            if not _valid_spec(ncode, ncvn):
                break
            if nbk == '约' and is_chapter_ref(ncvn) and _BAD_NEXT_1CHAR.match(text[c.end():c.end() + 12]):
                break
            code = ncode
            st = c.start(2) if nbk else c.start(3)
            items.append((st, c.end(), code, ncvn))
            cur = c.end()
        res.append(items)
        pos = cur
    return res

def verses_of(code, cvn, vcount):
    """Return list of 'CODE.ch.v' ids for verse refs (with ':')."""
    ids = []
    for code_, c1, v1, c2, v2 in expand(code, cvn):
        c, v = c1, v1
        guard = 0
        while (c, v) <= (c2, v2) and guard < 400:
            ids.append(f'{code_}.{c}.{v}')
            v += 1
            guard += 1
            if v > vcount(code_, c):
                c += 1
                v = 1
    return ids

_TAGS = re.compile(r'(<[^>]+>)')
SKIP_OPEN = re.compile(r'<(script|style|svg|a|h1|title|textarea|button|code|pre|summary|select|option)\b', re.I)

def link_html(body, on_ref):
    """Wrap refs in text nodes. on_ref(code, cvn) -> data key or None."""
    parts = _TAGS.split(body)
    out = []
    stack = []
    for p in parts:
        if not p:
            continue
        if p[0] == '<':
            m = re.match(r'<(/?)([a-zA-Z0-9]+)', p)
            if m:
                tag = m.group(2).lower()
                if m.group(1):
                    if stack and stack[-1] == tag:
                        stack.pop()
                elif SKIP_OPEN.match(p) and not p.endswith('/>'):
                    stack.append(tag)
                elif 'class="vr"' in p or 'data-novr' in p:
                    stack.append(tag)
            out.append(p)
            continue
        if stack or not re.search(r'\d', p):
            out.append(p)
            continue
        groups = find_refs(p)
        if not groups:
            out.append(p)
            continue
        last = 0
        buf = []
        for items in groups:
            for (s, e, code, cvn) in items:
                k = on_ref(code, cvn)
                if not k:
                    continue
                buf.append(p[last:s])
                buf.append(f'<span class="vr" role="button" tabindex="0" data-v="{k}">{p[s:e]}</span>')
                last = e
        buf.append(p[last:])
        out.append(''.join(buf))
    return ''.join(out)
