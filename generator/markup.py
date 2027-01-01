# -*- coding: utf-8 -*-
"""v4.2: Curated, Near-100% Coverage 6-Layer Semantic Visual Marking Engine
for Westminster Standards (WSC, WLC, WCF, WS overview, Recite, Memory & all topic/study pages).

Layers (all 100% character-preserving, tag-safe, non-nested, and non-dimming):
  1. .mk-thesis : Core theological essence / doctrinal punchline (curated for all 107 WSC
                  & landmark WLC, smart predicate/clause extractor for WLC/WCF & all prose)
  2. .mk-enum   : Structural enumerations & parallel triads (一、二、三、/ 先知·祭司·君王 / 长辈·晚辈·平辈)
  3. .mk-warn   : Prohibitions, sin, curse, judgment & doctrinal boundaries (禁止/不可/罪/偶像/咒诅)
  4. .mk-duty   : Believer's covenant duty, commands & responses (要求/顺服/敬拜/信靠/悔改/祈求)
  5. .mk-term   : Core Reformed, Trinitarian, Covenant & Historical doctrinal anchors
  6. .mk-logic  : Genuine reasoning & contrast hinges ONLY (因为/所以/唯独/不是…而是 — NEVER bare 就是!)
  7. .mk-qword  : Question-intent focus words in .q .qt (是什么/要求什么/禁止什么/如何/是谁)

Responds to 6 dramatically distinct Marking Systems + OFF:
  - html[data-msys="highlighter"|"blueprint"|"editorial"|"neon"|"minimal"|"flashcard"|"off"]
  - html[data-mpal="fresh"|"botanical"|"jewel"|"ink"]
  - html[data-mk-no-thesis|term|logic|enum|duty|warn]
  - html.cloze
"""
import re
from ws_curated_marks import WSC_THESIS, WLC_THESIS

# Layer 2: Structural enumerations & parallel doctrinal triads/pairs
WS_ENUM_PLAIN = sorted(set([
    '一、','二、','三、','四、','五、','六、','七、','八、','九、','十、',
    '1.','2.','3.','4.','5.',
    '一方面','另一方面','首先','其次','最后','其一','其二','其三',
    '先知','祭司','君王',
    '长辈','晚辈','平辈',
    '降卑','高升','升高',
]), key=len, reverse=True)

_RE_ENUM = re.compile(
    '(?:' + '|'.join(map(re.escape, WS_ENUM_PLAIN)) + ')'
    + r'|(?:第一|第二|第三|第四|第五|第六|第七|第八|第九|第十)(?!条|项|约|天|次|章|问|节|卷|版)'
)

# Layer 3: Prohibitions, sin, curse, judgment, doctrinal boundaries
WS_WARN = sorted(set([
    '禁止','不可','否认真神','敬拜别神','拜偶像','雕刻偶像','偶像','假神','多神崇拜','无神论',
    '妄称','亵渎','滥用','违背','不遵守','过犯','堕落','罪责','原罪','本罪','败坏',
    '愤怒','忿怒','诅咒','咒诅','死亡','地狱','永刑','惩罚','追讨','异端','谬误','错误','误区','常见误解',
    '撒旦','魔鬼','试探','凶恶','忌邪','不义','不公正','不贞洁','奴役','辖制','捆绑',
    '杀人','奸淫','偷盗','假见证','贪恋','嫉妒','心存不满','冲突','分裂','迫害','内战',
    '化质说','同质说','阿米念主义','阿米念派','抗辩派','反律主义','律法主义','重洗派','炼狱','弥撒献祭','迷信','背道',
    '罗马天主教','教皇','伊拉斯都主义','独立派',
]), key=len, reverse=True)

# Layer 4: Believer's covenant duty, commands & active responses
WS_DUTY = sorted(set([
    '要求我们','要求人','要求','吩咐','应当','必须','当尽',
    '分别为圣','归荣耀给神','荣耀神','以神为乐','因祂而喜乐','喜乐',
    '敬拜','崇拜','顺服','顺从','遵守','信靠','相信','祈求','祷告','宽恕','省察',
    '悔改','离弃','归向','治死','爱主','爱人如己','孝敬','保护','保守','维护','知足',
    '赞美','感谢','感恩','勤勉','实践','接受','领受','宣认','仰望','依靠','守约',
    '传讲','讲道','教导','牧养','背诵','默想','查考','研读','记忆','复习','应用',
]), key=len, reverse=True)

# Layer 5: Core Reformed / Trinitarian / Covenant / Historical anchors
WS_TERMS = sorted(set([
    '旧约和新约圣经','旧新约圣经','新、旧约《圣经》','《圣经》','圣经','神的话语','神的话','和合本修订版',
    '自然之光','本性之光','特殊启示','普遍启示','正典','以经解经','唯独圣经',
    '三位一体','三个位格','同一本体','主耶稣基督','耶稣基督','基督','圣父','圣子','圣灵','父神','天父',
    '救赎主','中保','第二个亚当','神人二性','道成肉身','童贞女马利亚',
    '神的预旨','永恒的预旨','预旨','创造之工','护理之工','神的形像','神的形象',
    '生命之约','行为之约','恩典之约','救赎之约','圣约神学','救赎历史','盟约','新约','圣约',
    '有效的呼召','有效恩召','有效呼召','重生','与基督联合','称义','收养','成圣','归算',
    '主动顺服','被动顺服','得救的信心','信心','善行','圣徒坚忍','持守到底','救恩的确据',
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

# Layer 6: Genuine reasoning & contrast hinges ONLY (never bare 就是/是, never 成为了 -> 为了!)
WS_LOGIC = sorted(set([
    '总而言之','换言之','之所以','不仅','不但','而且','并且','然而','但是','否则','尽管','免得',
    '因为','所以','因此','因着','以致','故此','从而','借着','藉着','通过','凭着','由此可见',
    '唯独','唯有','单单','只有','唯一','并非','不是','而是','乃是','反而','却','或者','无论','直到永远',
    '既','又','正如','如同','相反','相比之下','意味着','可见',
]), key=len, reverse=True)

# Layer 7: Question-intent focus words (in .q .qt)
WS_QWORD = sorted(set([
    '是什么','要求什么','禁止什么','教导了什么','教导什么','吩咐什么','恳求什么',
    '吩咐人要做什么事','禁止人做什么事','做什么事','有何益处','有何区别','有哪些',
    '有几位','有几个','在什么地方','带来什么','什么准则','什么样的','什么罪','什么意思',
    '为何','为什么','如何','怎样','是否','是谁',
]), key=len, reverse=True)

_RE_WARN  = re.compile('|'.join(map(re.escape, WS_WARN)))
_RE_DUTY  = re.compile('|'.join(map(re.escape, WS_DUTY)))
_RE_TERM  = re.compile('|'.join(map(re.escape, WS_TERMS)))
_RE_LOGIC = re.compile(r'(?<!成)为了|' + '|'.join(map(re.escape, WS_LOGIC)))
_RE_QWORD = re.compile('|'.join(map(re.escape, WS_QWORD)))

# Smart predicate-after-copula detector for non-curated WLC / WCF / prose blocks
_RE_WLC_PRED = re.compile(
    r'(?:要求我们[：:]?|禁止[：:]?|教导我们[：:]?|总纲是[：:]?|在于[：:]?|就是[：:]|乃是|是指|单单为了|唯有凭|只能由|必须由)([^。；！？<>]{6,32})'
)
_RE_WCF_THESIS = re.compile(
    r'(?:因此|然而|但|唯独|单单|乃是|白白地|神定意|在于|核心是|本质是|意味着|表明|指出|强调|旨在)([^。；！？<>]{6,30})'
)
_RE_PROSE_COLON = re.compile(
    r'(?:[：:]|——|是指|在于|核心是|本质是|重点是|特点是|关键在|旨在|用于|用来|可以|帮助)([^，。；！？<>]{6,28})'
)

_BOILERPLATE = (
    '人生的首要目的', '祂的预旨', '通常所说的', '以下几点', '如下所示',
    '点击展开', '点击查看', '点击跳转', '左右滑动',
)

_TAG_SPLIT = re.compile(r'(<[^>]+>)')
_OPEN_PROTECT = re.compile(r'<(span|mark|b|strong|a|sup|code|i|em)\b', re.I)
_CLOSE_PROTECT = re.compile(r'</(span|mark|b|strong|a|sup|code|i|em)>', re.I)
_CJK_RE = re.compile(r'[\u4e00-\u9fff]')


def _cjk_len(s):
    return len(_CJK_RE.findall(re.sub(r'<[^>]+>', '', s)))


def _apply_plain(html_str, fn):
    """Apply fn(plain_text) ONLY to text segments outside any protected inline HTML tag."""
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


def _fallback_clause_thesis(html_str):
    """For substantive blocks (>= 14 CJK chars) that still lack a .mk-thesis after curated
    and predicate extraction, pick one clean, complete core clause (6-28 chars) in plain text
    so every substantive paragraph has a clear, tasteful visual anchor."""
    done = [False]
    def try_cue(txt):
        if done[0]:
            return txt
        m = _RE_PROSE_COLON.search(txt)
        if m:
            pred = m.group(1).strip('，、；： ')
            if 6 <= len(_CJK_RE.findall(pred)) <= 26 and not any(bp in pred for bp in _BOILERPLATE):
                idx = txt.find(pred, m.start(1))
                if idx >= 0:
                    done[0] = True
                    return txt[:idx] + f'<span class="mk-thesis">{pred}</span>' + txt[idx + len(pred):]
        return txt
    s = _apply_plain(html_str, try_cue)
    if done[0]:
        return s

    best = [None]
    parts = _TAG_SPLIT.split(html_str)
    depth = 0
    for idx, p in enumerate(parts):
        if not p:
            continue
        if p[0] == '<':
            if p.startswith('</'):
                if _CLOSE_PROTECT.match(p):
                    depth = max(0, depth - 1)
            elif not p.endswith('/>') and _OPEN_PROTECT.match(p):
                depth += 1
        elif depth == 0:
            for cm in re.finditer(r'[^，。；！？：:\n]{6,32}', p):
                cand = cm.group(0).strip()
                cl = len(_CJK_RE.findall(cand))
                if cl < 6 or cl > 26:
                    continue
                if any(bp in cand for bp in _BOILERPLATE):
                    continue
                score = 30 - abs(cl - 14)
                if any(k in cand for k in ('神','基督','圣经','圣约','律法','恩典','福音','教会','敬拜','信心','救赎','会议','要理','告白','背诵','记忆','历史','地图','结构')):
                    score += 8
                if best[0] is None or score > best[0][0]:
                    s_off = p.find(cand, cm.start())
                    best[0] = (score, idx, s_off, s_off + len(cand), cand)
    if best[0] is not None:
        _, idx, st, en, cand = best[0]
        parts[idx] = parts[idx][:st] + f'<span class="mk-thesis">{cand}</span>' + parts[idx][en:]
        return ''.join(parts)
    return html_str


def mark_ws(html_str, kind='ans', doc=None, q=None):
    """Apply curated 6-layer semantic visual markup to WS texts & prose (100% char-preserving)."""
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

    # 1. Core Thesis (.mk-thesis) — curated first, then smart predicate extractor
    curated = None
    if doc == 'wsc' and q in WSC_THESIS:
        curated = WSC_THESIS[q]
    elif doc == 'wlc' and q in WLC_THESIS:
        curated = WLC_THESIS[q]

    if curated:
        s = _apply_curated_phrases(s, curated)
    else:
        th_n = [0]
        pat = _RE_WLC_PRED if kind == 'ans' else _RE_WCF_THESIS
        max_th = 2 if kind == 'ans' else 1
        def do_thesis(txt):
            def rep(m):
                if th_n[0] >= max_th:
                    return m.group(0)
                pred = m.group(1)
                if len(_CJK_RE.findall(pred)) < 5 or any(bp in pred for bp in _BOILERPLATE):
                    return m.group(0)
                lead = m.group(0)[:len(m.group(0)) - len(pred)]
                th_n[0] += 1
                return f'{lead}<span class="mk-thesis">{pred}</span>'
            return pat.sub(rep, txt)
        s = _apply_plain(s, do_thesis)

    # 1b. Ensure every substantive block (>= 14 CJK chars) gets a tasteful core thesis anchor
    if 'mk-thesis' not in s and _cjk_len(s) >= 14:
        s = _fallback_clause_thesis(s)

    # 2. Structural Enumerations & Triads (.mk-enum)
    s = _apply_plain(s, lambda t: _RE_ENUM.sub(lambda m: f'<span class="mk-enum">{m.group(0)}</span>', t))

    # 3. Prohibitions, Sin & Boundaries (.mk-warn) — up to 4 distinct per block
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

    # 4. Covenant Duty & Active Responses (.mk-duty) — up to 4 distinct per block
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

    # 5. Core Doctrinal Anchors (.mk-term) — up to 5 distinct per block (keep airy!)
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

    # 6. Genuine Reasoning & Contrast Hinges (.mk-logic)
    s = _apply_plain(s, lambda t: _RE_LOGIC.sub(lambda m: f'<span class="mk-logic">{m.group(0)}</span>', t))

    return s


# Protect verbatim quotes, scripts, SVGs, footers, source notes, collapsed qa-meta from prose marking
_PROTECT_BLOCKS = [
    re.compile(r'<script\b[^>]*>.*?<\/script>', re.S | re.I),
    re.compile(r'<style\b[^>]*>.*?</style>', re.S | re.I),
    re.compile(r'<svg\b[^>]*>.*?</svg>', re.S | re.I),
    re.compile(r'<section\b[^>]*class="[^"]*srcnotes[^"]*"[^>]*>.*?</section>', re.S | re.I),
    re.compile(r'<details\b[^>]*class="[^"]*(?:src-fold|qa-meta)[^"]*"[^>]*>.*?</details>', re.S | re.I),
    re.compile(r'<div\b[^>]*class="[^"]*(?:dbody|qbox|mark-strip|bottom-info|foot)[^"]*"[^>]*>.*?</div>', re.S | re.I),
    re.compile(r'<blockquote\b[^>]*>.*?</blockquote>', re.S | re.I),
    re.compile(r'<footer\b[^>]*>.*?</footer>', re.S | re.I),
]

_PROSE_EL = re.compile(r'(<(?:p|li)\b[^>]*>)(.*?)(</(?:p|li)>)', re.S | re.I)
_SKIP_CLS = re.compile(r'class="[^"]*(?:muted|srcln|mm-note|foot|sn-|icm-|toc-)[^"]*"', re.I)


def mark_page_prose(body):
    """Enrich virtually EVERY substantive <p> and <li> commentary block across pages with
    unified 6-layer semantic marks, while strictly protecting verbatim creeds/confessions,
    scripts/SVGs, source notes, footers, captions, and interactive controls."""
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
        if _cjk_len(inner) < 14:
            return m.group(0)
        return op + mark_ws(inner, 'prose') + cl

    s = _PROSE_EL.sub(rep, s)

    for i in range(len(saved) - 1, -1, -1):
        s = s.replace(f'@@MK_PROTECT_{i}@@', saved[i])
    return s
