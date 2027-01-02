# -*- coding: utf-8 -*-
"""v4.3: Continental Reformed Scholar-Curated 7-Layer Semantic Visual Marking Engine
for Westminster Standards (WSC 107, WLC 196, WCF 172, WS overview, Recite, Memory & all pages).

Layers (all 100% character-preserving, tag-safe, non-nested, and non-dimming):
  1. .mk-thesis : Core theological essence / doctrinal punchline (curated for all 107 WSC,
                  85 landmark WLC, 41 landmark WCF + Reformed-scholastic clause curator for remaining)
  2. .mk-divine : Trinitarian & Christological divine subjects (三位一体/天父/主耶稣基督/圣灵/中保/救赎主)
  3. .mk-enum   : Structural enumerations & parallel triads/pairs (一、二、三、/ 先知·祭司·君王 / 降卑·高升)
  4. .mk-warn   : Prohibitions, sin, curse, judgment & doctrinal boundaries (禁止/不可/罪/偶像/咒诅/异端)
  5. .mk-duty   : Believer's covenant duty, commands & active responses (要求/顺服/敬拜/信靠/悔改/祈求)
  6. .mk-term   : Core Reformed, Covenant, Ordo Salutis & Historical doctrinal anchors
  7. .mk-logic  : Genuine reasoning & contrast hinges ONLY (因为/所以/唯独/不是…而是 — NEVER bare 就是!)
  + .mk-qword   : Question-intent focus words in .q .qt (是什么/要求什么/禁止什么/如何/是谁)

Responds to 10 dramatically distinct Marking Systems + OFF:
  highlighter | blueprint | editorial | neon | minimal | flashcard | morandi | speedread | glass | vermilion | off
"""
import re
from ws_curated_marks import WSC_THESIS, WLC_THESIS, WCF_THESIS

# Layer 2: Trinitarian & Christological Divine Subjects
WS_DIVINE = sorted(set([
    '圣父、圣子和圣灵', '圣父、圣子、圣灵', '父、子、圣灵', '三位一体的神', '三位一体',
    '主耶稣基督', '耶稣基督', '救主基督', '中保基督', '唯一中保', '神永恒的儿子', '神的独生子', '神的儿子',
    '永生的真神', '又真又活的神', '独一的真神', '唯一真神', '创造主', '救赎主',
    '圣父', '圣子', '圣灵', '父神', '子神', '圣灵神', '天父', '神的灵', '基督的灵', '中保',
]), key=len, reverse=True)

# Layer 3: Structural enumerations & parallel doctrinal triads/pairs
WS_ENUM_PLAIN = sorted(set([
    '一、','二、','三、','四、','五、','六、','七、','八、','九、','十、',
    '1.','2.','3.','4.','5.',
    '一方面','另一方面','首先','其次','最后','其一','其二','其三',
    '先知','祭司','君王',
    '长辈','晚辈','平辈',
    '降卑','高升','升高',
    '内在方面','外在方面','前四条诫命','后六条诫命','序言','结束语',
]), key=len, reverse=True)

_RE_ENUM = re.compile(
    '(?:' + '|'.join(map(re.escape, WS_ENUM_PLAIN)) + ')'
    + r'|(?:第一|第二|第三|第四|第五|第六|第七|第八|第九|第十)(?!条|项|约|天|次|章|问|节|卷|版)'
)

# Layer 4: Prohibitions, sin, curse, judgment, doctrinal boundaries
WS_WARN = sorted(set([
    '禁止','不可','否认真神','敬拜别神','拜偶像','雕刻偶像','偶像','假神','多神崇拜','无神论',
    '妄称','亵渎','滥用','违背','不遵守','过犯','堕落','罪责','原罪','本罪','败坏',
    '愤怒','忿怒','诅咒','咒诅','死亡','地狱','永刑','惩罚','追讨','异端','谬误','错误','误区','常见误解',
    '撒旦','撒但','魔鬼','试探','凶恶','忌邪','不义','不公正','不贞洁','奴役','辖制','捆绑',
    '杀人','奸淫','偷盗','假见证','贪恋','嫉妒','心存不满','冲突','分裂','迫害','内战',
    '化质说','同质说','阿米念主义','阿米念派','抗辩派','反律主义','律法主义','重洗派','炼狱','弥撒献祭','迷信','背道',
    '罗马天主教','教皇','伊拉斯都主义','独立派',
]), key=len, reverse=True)

# Layer 5: Believer's covenant duty, commands & active responses
WS_DUTY = sorted(set([
    '要求我们','要求人','要求','吩咐','应当','必须','当尽',
    '分别为圣','归荣耀给神','荣耀神','以神为乐','因祂而喜乐','喜乐',
    '敬拜','崇拜','顺服','顺从','遵守','信靠','相信','祈求','祷告','宽恕','省察',
    '悔改','离弃','归向','治死','爱主','爱人如己','孝敬','保护','保守','维护','知足',
    '见证','赞美','感恩','感谢','听从','领受','宣认','持守','坚守','背诵','复习','默想',
]), key=len, reverse=True)

# Layer 6: Core Reformed, Covenant, Ordo Salutis & Historical doctrinal anchors
WS_TERMS = sorted(set([
    '圣经','旧约','新约','神的话语','神的话','神圣权威','默示','自然之光','特殊启示','普遍启示',
    '神是个灵','三个位格','同质','同等','神人二性','两个相异的本性','一个位格',
    '预旨','神的旨意','创造','护理','神的形像','自由意志','善恶树','生命树','禁果',
    '行为之约','生命之约','恩典之约','救赎之约','圣约','立约','新约的益处','亚当','第二个亚当',
    '有效的呼召','有效呼召','与基督联合','称义','归算','收养成为神的儿子','儿子的名分','成圣','悔改得生','得救的信心','称义的信心',
    '圣徒的坚忍','坚忍','确据','确信','良心的平安','良心得平安','蒙恩得救','救恩','救赎','救赎历史',
    '道德律','十诫','礼仪律','司法律','律法三分法','律法三用','神的律法','律法','福音',
    '基督徒自由','良心自由','规范性敬拜原则','规范性原则','规范原则','基督教的安息日','圣安息日','安息日','主日',
    '有形教会','无形教会','教会','圣徒相通','天国的钥匙','教会惩戒','长老制','长老会',
    '外在的蒙恩管道','蒙恩管道','施恩管道','蒙恩之道','圣言','圣道','圣礼','洗礼','圣餐','主祷文','恩赐','呼召',
    '十字架','宝血','挽回祭','代赎','代求','复活','升天','末日','审判','永生','神的国','恩典的国度','荣耀的国度',
    '预定','拣选','选民','恩典','公义','圣洁','怜悯','慈爱','信实','主权','智慧','权能',
    '威斯敏斯特标准','威斯敏斯特会议','西敏会议','威斯敏斯特信仰告白','西敏信仰告白','大要理问答','小要理问答',
    '三项联合信条','三大普世信经','欧陆改革宗','改革宗','宗教改革','改教','清教徒','加尔文','诺克斯',
    '海德堡要理问答','比利时信条','多特信经','使徒信经','尼西亚信经','亚他那修信经',
    '西敏寺','耶路撒冷厅','苏格兰','英格兰','国会','庄严盟约',
]), key=len, reverse=True)

# Layer 7: Genuine reasoning & contrast hinges ONLY (never bare 就是/是, never 成为了 -> 为了!)
WS_LOGIC = sorted(set([
    '总而言之','换言之','之所以','不仅','不但','而且','并且','然而','但是','否则','尽管','免得',
    '因为','所以','因此','因着','以致','故此','从而','借着','藉着','通过','凭着','由此可见',
    '唯独','唯有','单单','只有','唯一','并非','不是','而是','乃是','反而','却','或者','无论','直到永远',
    '既','又','正如','如同','相反','相比之下','意味着','可见',
]), key=len, reverse=True)

# Question-intent focus words (in .q .qt)
WS_QWORD = sorted(set([
    '是什么','要求什么','禁止什么','教导了什么','教导什么','吩咐什么','恳求什么',
    '吩咐人要做什么事','禁止人做什么事','做什么事','有何益处','有何区别','有哪些',
    '有几位','有几个','在什么地方','带来什么','什么准则','什么样的','什么罪','什么意思',
    '为何','为什么','如何','怎样','是否','是谁',
]), key=len, reverse=True)

_RE_DIVINE = re.compile('|'.join((r'(?<!审判)中保(?!存|护|守|留|障|持|证)' if w == '中保' else re.escape(w)) for w in WS_DIVINE))
_RE_WARN   = re.compile('|'.join(map(re.escape, WS_WARN)))
_RE_DUTY   = re.compile('|'.join(map(re.escape, WS_DUTY)))
_RE_TERM   = re.compile('|'.join(map(re.escape, WS_TERMS)))
_RE_LOGIC  = re.compile(r'(?<!成)为了|' + '|'.join((r'既(?!往|定)' if w == '既' else r'(?<!退)却(?!步)' if w == '却' else re.escape(w)) for w in WS_LOGIC))
_RE_QWORD  = re.compile('|'.join(map(re.escape, WS_QWORD)))

_BAD_START = re.compile(
    r'^(?:的|了|着|和|与|及|并|而|或|从|向|对|于|就|都|也|还|又|才|再|在[这那该其过不]|'
    r'以及|并且|而且|但是|然而|因此|所以|虽然|如果|因为|就是|乃是|是指|关于|有关|对于|'
    r'通过|借着|藉着|按照|根据|以便|为了|从而|以致|故此|由此)'
)
_STEM_PAT = re.compile(
    r'(?:这样执行|如此高升|这样降卑|的创造之工|的护理之工|包括：|有以下|总纲是|主要教导了|告诉我们|由三部分组成|的结束语|的序言)'
)
_BOILERPLATE = (
    '人生的首要目的', '祂的预旨', '通常所说的', '以下几点', '如下所示',
    '点击展开', '点击查看', '点击跳转', '左右滑动',
)
_DOCT_HIGH = (
    '荣耀神','因祂而喜乐','唯一准则','神是个灵','三位一体','三个位格','同质','本质上相同',
    '预定','拣选','创造','护理','生命之约','行为之约','恩典之约','堕落','原罪','咒诅','死在罪中',
    '中保','耶稣基督','神人二性','一个位格','先知','祭司','君王','一次献','代求','复活','升天','审判世界',
    '有效呼召','有效的呼召','与基督联合','称义','算他们为义','归算','收养','儿女','成圣','悔改得生',
    '得救的信心','唯独','坚忍','确据','道德律','十诫','爱主','爱人如己','敬拜','安息日','良心自由',
    '基督徒自由','无形教会','有形教会','圣徒相通','蒙恩管道','施恩管道','圣礼','洗礼','圣餐','祷告','永生','地狱',
    '圣经','福音','信心','教会','罪','神','基督','圣灵','律法','圣约','恩典','救赎','会议','要理','告白','改革宗',
)
_DOCT_VERBS = re.compile(r'(?:赦免|归算|更新|拯救|启示|管理|保护|顺服|敬拜|爱|禁止|不可|要求|印证|表明|联合|代求|审判|复活|赐给|赐予|立约|订立|成全|满足|脱离|保守)')

_TAG_SPLIT = re.compile(r'(<[^>]+>)')
_OPEN_PROTECT = re.compile(r'<(span|mark|b|strong|a|sup|code|i|em)\b', re.I)
_CLOSE_PROTECT = re.compile(r'</(span|mark|b|strong|a|sup|code|i|em)>', re.I)
_CJK_RE = re.compile(r'[一-鿿]')


def _cjk_len(s):
    return len(_CJK_RE.findall(re.sub(r'<[^>]+>', '', s)))


def _unbalanced(s):
    return (
        s.count('“') != s.count('”') or
        s.count('「') != s.count('」') or
        s.count('（') != s.count('）') or
        s.count('(') != s.count(')') or
        s.count('《') != s.count('》')
    )


def _apply_plain(html_str, fn):
    """Apply fn(text) ONLY to top-level plain text segments (depth == 0 outside tags)."""
    parts = _TAG_SPLIT.split(html_str)
    depth = 0
    for i, p in enumerate(parts):
        if not p:
            continue
        if p[0] == '<':
            if p.startswith('</'):
                if _CLOSE_PROTECT.match(p):
                    depth = max(0, depth - 1)
            elif not p.endswith('/>') and _OPEN_PROTECT.match(p):
                depth += 1
        elif depth == 0:
            parts[i] = fn(p)
    return ''.join(parts)


def _apply_curated_phrases(html_str, phrases):
    """Wrap exact curated phrases in <span class="mk-thesis">...</span> even if an inline
    <sup class="fn">...</sup> sits inside the phrase, preserving 100% of tags and characters."""
    s = html_str
    for phrase in phrases:
        if not phrase:
            continue
        done = [False]
        def wrap_plain(txt):
            if done[0] or phrase not in txt:
                return txt
            done[0] = True
            return txt.replace(phrase, f'<span class="mk-thesis">{phrase}</span>', 1)
        s = _apply_plain(s, wrap_plain)
        if done[0]:
            continue
        pat = r'(?:<sup\b[^>]*>.*?</sup>)?'.join(re.escape(ch) for ch in phrase)
        m = re.search(pat, s)
        if m:
            matched = m.group(0)
            if '<span' not in matched and '</span>' not in matched:
                s = s[:m.start()] + f'<span class="mk-thesis">{matched}</span>' + s[m.end():]
    return s


def _smart_extract_thesis(html_str, max_pick=2):
    """Continental Reformed scholastic clause extractor for non-curated WLC/WCF/prose blocks.
    Extracts complete, balanced, doctrinally dense clauses — never dangling fragments or stems."""
    # Extract plain text without sup tags for scoring, while matching back via _apply_curated_phrases
    plain = re.sub(r'<sup\b[^>]*>.*?</sup>', '', html_str)
    plain = re.sub(r'<[^>]+>', ' ', plain)
    plain = re.sub(r'\s+', ' ', plain).strip()
    body = re.sub(r'^[一二三四五六七八九十]+、', '', plain)
    raw_sents = [x.strip() for x in re.split(r'[。！？；]', body) if x.strip()]
    cands = []

    for si, sent in enumerate(raw_sents):
        segs = [x.strip() for x in sent.split('，') if x.strip()]
        pool = [sent]
        for i, seg in enumerate(segs):
            pool.append(seg)
            if i + 1 < len(segs):
                pool.append(seg + '，' + segs[i + 1])
        for p0 in list(pool):
            m = re.match(r'^(?:[一二三四五六七八九十\d]+[、.．]|[^，。；！？]{1,18}[：:])\s*(.+)$', p0)
            if m and m.group(1):
                pool.append(m.group(1).strip())

        for cand in pool:
            cand = cand.strip('，、；：: ')
            if len(cand) < 6 or _unbalanced(cand):
                continue
            if _BAD_START.search(cand) or _STEM_PAT.search(cand):
                continue
            if any(bp in cand for bp in _BOILERPLATE):
                continue
            if cand[-1] in ('的', '了', '着', '和', '与', '及'):
                continue
            cjk = len(_CJK_RE.findall(cand))
            if cjk < 6 or cjk > 32:
                continue

            score = 26 - abs(cjk - 16)
            if si == 0:
                score += 6
            elif si == 1:
                score += 3
            hits = sum(1 for k in _DOCT_HIGH if k in cand)
            score += hits * 7 if hits else -5
            if _DOCT_VERBS.search(cand):
                score += 5
            cands.append((score, cand))

    cands.sort(key=lambda x: x[0], reverse=True)
    picked = []
    for _, phrase in cands:
        if any(phrase in p or p in phrase for p in picked):
            continue
        picked.append(phrase)
        if len(picked) >= max_pick:
            break
    if not picked:
        return html_str
    return _apply_curated_phrases(html_str, picked)


def mark_ws(html_str, kind='ans', doc=None, q=None):
    """Apply Continental Reformed scholar-curated 7-layer semantic visual markup (100% char-preserving)."""
    if not html_str or not html_str.strip():
        return html_str

    if kind == 'ques':
        s = _apply_plain(html_str, lambda t: _RE_QWORD.sub(lambda m: f'<span class="mk-qword">{m.group(0)}</span>', t))
        seen_qt = set()
        def do_qterm(t):
            def rep(m):
                w = m.group(0)
                if w in seen_qt or len(seen_qt) >= 2:
                    return w
                seen_qt.add(w)
                return f'<span class="mk-term">{w}</span>'
            return _RE_TERM.sub(rep, t)
        return _apply_plain(s, do_qterm)

    s = html_str

    # 1. Core Thesis (.mk-thesis) — hand-curated first (107 WSC, 85 WLC, 41 WCF), then Reformed clause curator
    curated = None
    if doc == 'wsc' and q is not None and int(q) in WSC_THESIS:
        curated = WSC_THESIS[int(q)]
    elif doc == 'wlc' and q is not None and int(q) in WLC_THESIS:
        curated = WLC_THESIS[int(q)]
    elif doc == 'wcf' and q is not None and str(q) in WCF_THESIS:
        curated = WCF_THESIS[str(q)]

    if curated:
        s = _apply_curated_phrases(s, curated)
    elif _cjk_len(s) >= 12:
        s = _smart_extract_thesis(s, max_pick=2 if kind in ('ans', 'wcf') else 1)

    # Guarantee every substantive WS/prose block gets a clean .mk-thesis if still absent
    if 'mk-thesis' not in s and _cjk_len(s) >= 8:
        s = _smart_extract_thesis(s, max_pick=1)
    if 'mk-thesis' not in s and kind == 'prose':
        # Tag-safe plain-segment fallback for commentary/storyboard items with inline hl-place/hl-person/code spans
        done_fb = [False]
        def wrap_seg(txt):
            if done_fb[0]:
                return txt
            for cm in re.finditer(r'[^，。；！？：:\n]{4,28}', txt):
                cand = cm.group(0).strip('，、；：:（）() ')
                if len(_CJK_RE.findall(cand)) >= 4 and not any(bp in cand for bp in _BOILERPLATE):
                    idx = txt.find(cand, cm.start())
                    if idx >= 0:
                        done_fb[0] = True
                        return txt[:idx] + f'<span class="mk-thesis">{cand}</span>' + txt[idx + len(cand):]
            return txt
        s = _apply_plain(s, wrap_seg)

    # 2. Trinitarian & Christological Divine Subjects (.mk-divine) — up to 4 distinct per block
    seen_dv = set()
    def do_divine(txt):
        def rep(m):
            w = m.group(0)
            if w in seen_dv or len(seen_dv) >= 4:
                return w
            seen_dv.add(w)
            return f'<span class="mk-divine">{w}</span>'
        return _RE_DIVINE.sub(rep, txt)
    s = _apply_plain(s, do_divine)

    # 3. Structural Enumerations & Triads (.mk-enum)
    s = _apply_plain(s, lambda t: _RE_ENUM.sub(lambda m: f'<span class="mk-enum">{m.group(0)}</span>', t))

    # 4. Prohibitions, Sin & Boundaries (.mk-warn) — up to 4 distinct per block
    seen_w = set()
    def do_warn(txt):
        def rep(m):
            w = m.group(0)
            if w in seen_w or len(seen_w) >= 4:
                return w
            seen_w.add(w)
            return f'<span class="mk-warn">{w}</span>'
        return _RE_WARN.sub(rep, txt)
    s = _apply_plain(s, do_warn)

    # 5. Covenant Duty & Active Responses (.mk-duty) — up to 4 distinct per block
    seen_d = set()
    def do_duty(txt):
        def rep(m):
            w = m.group(0)
            if w in seen_d or len(seen_d) >= 4:
                return w
            seen_d.add(w)
            return f'<span class="mk-duty">{w}</span>'
        return _RE_DUTY.sub(rep, txt)
    s = _apply_plain(s, do_duty)

    # 6. Core Doctrinal Anchors (.mk-term) — up to 6 distinct for WS, 4 for prose
    seen_t = set()
    max_t = 6 if kind in ('ans', 'wcf') else 4
    def do_term(txt):
        def rep(m):
            w = m.group(0)
            if w in seen_t or len(seen_t) >= max_t:
                return w
            seen_t.add(w)
            return f'<span class="mk-term">{w}</span>'
        return _RE_TERM.sub(rep, txt)
    s = _apply_plain(s, do_term)

    # 7. Genuine Reasoning & Contrast Hinges (.mk-logic)
    s = _apply_plain(s, lambda t: _RE_LOGIC.sub(lambda m: f'<span class="mk-logic">{m.group(0)}</span>', t))

    return s


# Protect verbatim quotes, scripts, SVGs, footers, source notes, collapsed qa-meta from prose marking
_PROTECT_BLOCKS = [
    re.compile(r'<script\b[^>]*>.*?</script>', re.S | re.I),
    re.compile(r'<style\b[^>]*>.*?</style>', re.S | re.I),
    re.compile(r'<svg\b[^>]*>.*?</svg>', re.S | re.I),
    re.compile(r'<section\b[^>]*class="[^"]*srcnotes[^"]*"[^>]*>.*?</section>', re.S | re.I),
    re.compile(r'<details\b[^>]*class="[^"]*(?:src-fold|qa-meta)[^"]*"[^>]*>.*?</details>', re.S | re.I),
    re.compile(r'<div\b[^>]*class="[^"]*(?:dbody|qbox|mark-strip|bottom-info|foot)[^"]*"[^>]*>.*?</div>', re.S | re.I),
    re.compile(r'<blockquote\b[^>]*>.*?</blockquote>', re.S | re.I),
    re.compile(r'<footer\b[^>]*>.*?</footer>', re.S | re.I),
]

_PROSE_EL = re.compile(r'(<(?:p|li)\b[^>]*>)(.*?)(</(?:p|li)>)', re.S | re.I)
_INNER_SPAN = re.compile(r'(<span\s+class="(?:st-t|muted)"[^>]*>)(.*?)(</span>)', re.S | re.I)
_SKIP_CLS = re.compile(r'class="[^"]*(?:muted|srcln|mm-note|foot|bottom-info|srcnotes|sn-|icm-|toc-)[^"]*"', re.I)


def mark_page_prose(body):
    """Enrich virtually EVERY substantive <p> and <li> commentary block across pages with
    unified 7-layer semantic marks, including storyboard/map <span class="st-t|muted"> prose inside <li>,
    while strictly protecting verbatim creeds/confessions, scripts/SVGs, source notes, and controls."""
    saved = []
    def stash(m):
        saved.append(m.group(0))
        return f'@@MK_PROTECT_{len(saved) - 1}@@'

    s = body
    for rx in _PROTECT_BLOCKS:
        s = rx.sub(stash, s)

    def rep(m):
        op, inner, cl = m.group(1), m.group(2), m.group(3)
        if 'data-srcnote' in op or _SKIP_CLS.search(op):
            return m.group(0)
        if any(tok in inner for tok in ('<script', '<svg', '<input', '<button', '<select', '<textarea', '@@MK_PROTECT_')):
            return m.group(0)
        if 'mk-thesis' in inner or ('mk-term' in inner and 'mk-logic' in inner):
            return m.group(0)
        if _cjk_len(inner) < 12:
            return m.group(0)
        # If <li> wraps its prose inside <span class="st-t"> or <span class="muted"> (history/atlas storyboard & pins)
        if op.lower().startswith('<li') and _INNER_SPAN.search(inner):
            def mark_span(sm):
                sop, sin, scl = sm.group(1), sm.group(2), sm.group(3)
                if 'mk-' in sin or _cjk_len(sin) < 6:
                    return sm.group(0)
                return sop + mark_ws(sin, 'prose') + scl
            inner2 = _INNER_SPAN.sub(mark_span, inner)
            if 'mk-' in inner2:
                return op + inner2 + cl
        return op + mark_ws(inner, 'prose') + cl

    s = _PROSE_EL.sub(rep, s)

    for i in range(len(saved) - 1, -1, -1):
        s = s.replace(f'@@MK_PROTECT_{i}@@', saved[i])
    return s
