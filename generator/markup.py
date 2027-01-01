# -*- coding: utf-8 -*-
"""v4.0: Unified multi-mode semantic visual marking engine for Westminster Standards
(WSC, WLC, WCF, WS overview, Recite, Memory, and all commentary pages).
100% character-preserving & tag-safe: never alters a single text character, never breaks
<sup class="fn">, <a>, or <span class="vr"> scripture links.
Responds cleanly to html[data-mark="full"|"logic"|"memory"|"off"] and html.cloze."""
import re

WS_TERMS = sorted(set([
    '旧新约圣经','圣经','神的话语','自然之光','特殊启示','普遍启示','正典','以经解经',
    '三位一体','三个位格','同一本体','永恒的预旨','神的预旨','神的旨意','神的主权',
    '创造之工','护理之工','神的护理','次因','神的形像',
    '生命之约','行为之约','恩典之约','救赎之约','圣约','预表','救赎历史',
    '原始的罪','原罪','本罪','全然败坏','堕落',
    '中保','救赎主','耶稣基督','基督','道成肉身','神人二性','先知','祭司','君王',
    '三重职分','三职','降卑','升高','代赎','挽回祭','宝血','十字架','复活','升天',
    '有效恩召','有效呼召','重生','与基督联合','称义','收养','成圣','归算',
    '主动顺服','被动顺服','得救的信心','信心','悔改得生','悔改','善行',
    '圣徒坚忍','坚忍','救恩的确据','确据',
    '道德律','十诫','礼仪律','司法律','律法三用','律法','福音',
    '基督徒自由','良心自由','规范原则','安息日','主日',
    '圣灵','天父','圣子','公义','圣洁','真理','慈爱','怜悯','恩典','智慧','权能','永恒','不变',
    '有形教会','无形教会','教会','圣徒相通','天国的钥匙','教会惩戒',
    '蒙恩之道','圣道','圣礼','洗礼','圣餐','属灵临在','祷告','主祷文',
    '末日审判','审判','永生','荣耀','永刑','天国','神的国',
    '预定','拣选','越过','普遍恩典','人生的首要目的','荣耀神','因祂而喜乐','以神为乐',
]), key=len, reverse=True)

WS_LOGIC = sorted(set([
    '总而言之','换言之','一方面','另一方面',
    '因此','所以','因为','因着','以致','故此','借着','凭着','唯独','唯有','只有',
    '并非','不是','而是','乃是','不仅','不但','而且','并且','然而','但是',
    '首先','其次','最后','第一','第二','第三','第四','第五','第六','第七','第八','第九','第十',
    '一、','二、','三、','四、','五、','六、','七、','八、','九、','十、',
]), key=len, reverse=True)

WS_Q_LOGIC = sorted(set([
    '是什么','要求什么','禁止什么','教导什么','吩咐什么','有何益处','有何区别','有哪些','为何','为什么','如何','怎样','什么意思',
]), key=len, reverse=True)

WS_DUTY = sorted(set([
    '分别为圣','归荣耀给神','荣耀','喜乐','信靠','顺服','敬拜','遵守','祈求','感恩',
    '仰望','依靠','治死','领受','爱神','爱人','禁止','吩咐','要求','教导',
    '拯救','代求','统管','成全','保守','洁净','更新','光照','感动','赦免','接纳','赐予','显明','启示','见证','传扬','守约',
]), key=len, reverse=True)

WS_NEG = sorted(set([
    '化质说','同质说','阿米念主义','阿米念派','抗辩派','反律主义','律法主义','重洗派','炼狱','弥撒献祭','拜偶像','假神','迷信','不信','背道',
]), key=len, reverse=True)

_RE_TERM = re.compile('|'.join(map(re.escape, WS_TERMS)))
_RE_LOGIC = re.compile('|'.join(map(re.escape, WS_LOGIC)))
_RE_QLOGIC = re.compile('|'.join(map(re.escape, WS_Q_LOGIC)))
_RE_DUTY = re.compile('|'.join(map(re.escape, WS_DUTY)))
_RE_NEG = re.compile('|'.join(map(re.escape, WS_NEG)))

_RE_DEF = re.compile(r'(就是|乃是|是指|这就是|总纲是|首要目的是|唯一准则是)([^。；！？<>]{4,36})')
_RE_TURN = re.compile(r'((?:不是|并非)[^。；！？<>，]{1,18}[，,]?\s*(?:而是|乃是))([^。；！？<>]{3,30})')

_TAG_SPLIT = re.compile(r'(<[^>]+>)')
_OPEN_TAG = re.compile(r'^<(span|mark|a|sup|b|strong|code)(?:\s|>|$)')
_CLOSE_TAG = re.compile(r'^</(span|mark|a|sup|b|strong|code)>')

def _apply_plain(html_str, fn):
    """Apply fn(text_chunk) only to text segments outside any nested span/mark/a/sup/b."""
    parts = _TAG_SPLIT.split(html_str)
    depth = 0
    out = []
    for p in parts:
        if not p:
            continue
        if p.startswith('<'):
            if _OPEN_TAG.match(p):
                depth += 1
            elif _CLOSE_TAG.match(p):
                depth = max(0, depth - 1)
            out.append(p)
        else:
            out.append(fn(p) if depth == 0 else p)
    return ''.join(out)

def _mark_leading_core(html_str):
    """For short/medium catechism answers without an explicit definition verb, highlight
    the concise opening core clause before the first sentence-level break if it's plain."""
    if 'mk-core' in html_str or 'mk-key' in html_str:
        return html_str
    parts = _TAG_SPLIT.split(html_str)
    for idx, p in enumerate(parts):
        if not p or p.startswith('<'):
            continue
        m = re.match(r'^([一二三四五六七八九十]+、)?([^。；！？，]{5,28})', p)
        if m:
            lead = m.group(1) or ''
            core = m.group(2)
            if len(core) >= 5:
                parts[idx] = f'{lead}<span class="mk-core">{core}</span>' + p[m.end():]
                return ''.join(parts)
        break
    return html_str

def mark_ws(html_str, kind='ans'):
    """Apply rich, layered, character-preserving semantic markings to Westminster source text.
    kind: 'ans' (WSC/WLC answers), 'ques' (WSC/WLC questions), 'wcf' (WCF paragraphs)."""
    if not html_str or len(html_str) < 2:
        return html_str

    if kind == 'ques':
        seen_t = set()
        def q_terms(txt):
            def rep(m):
                w = m.group(0)
                if w in seen_t: return w
                seen_t.add(w)
                return f'<span class="mk-term">{w}</span>'
            return _RE_TERM.sub(rep, txt)
        s = _apply_plain(html_str, q_terms)
        s = _apply_plain(s, lambda txt: _RE_QLOGIC.sub(lambda m: f'<span class="mk-logic">{m.group(0)}</span>', txt))
        return s

    # 1. Contrast/turn structures (不是...而是 / 并非...乃是) -> mk-key (max 2 per block)
    turn_cnt = [0]
    def do_turn(txt):
        def rep(m):
            if turn_cnt[0] >= 2: return m.group(0)
            turn_cnt[0] += 1
            return f'<span class="mk-key">{m.group(1)}{m.group(2)}</span>'
        return _RE_TURN.sub(rep, txt)
    s = _apply_plain(html_str, do_turn)

    # 2. Core definitions (就是 / 乃是 / 是指 / 这就是) -> mk-core (max 2 per block)
    def_cnt = [0]
    def do_def(txt):
        def rep(m):
            if def_cnt[0] >= 2: return m.group(0)
            def_cnt[0] += 1
            return f'<span class="mk-logic">{m.group(1)}</span><span class="mk-core">{m.group(2)}</span>'
        return _RE_DEF.sub(rep, txt)
    s = _apply_plain(s, do_def)

    # 3. For catechism answers without explicit definition clause, highlight opening core clause
    if kind == 'ans':
        s = _mark_leading_core(s)

    # 4. Rejected / negative terms -> c-neg (first occurrence)
    seen_neg = set()
    def do_neg(txt):
        def rep(m):
            w = m.group(0)
            if w in seen_neg: return w
            seen_neg.add(w)
            return f'<span class="c-neg">{w}</span>'
        return _RE_NEG.sub(rep, txt)
    s = _apply_plain(s, do_neg)

    # 5. Doctrinal anchor terms -> mk-term (first occurrence per Q&A/section, up to 7)
    seen_t = set()
    def do_term(txt):
        def rep(m):
            w = m.group(0)
            if w in seen_t or len(seen_t) >= 7: return w
            seen_t.add(w)
            return f'<span class="mk-term">{w}</span>'
        return _RE_TERM.sub(rep, txt)
    s = _apply_plain(s, do_term)

    # 6. Logical connectors & enumerations -> mk-logic
    s = _apply_plain(s, lambda txt: _RE_LOGIC.sub(lambda m: f'<span class="mk-logic">{m.group(0)}</span>', txt))

    # 7. Core duty / action verbs -> mk-duty (first occurrence, up to 4)
    seen_d = set()
    def do_duty(txt):
        def rep(m):
            w = m.group(0)
            if w in seen_d or len(seen_d) >= 4: return w
            seen_d.add(w)
            return f'<span class="mk-duty">{w}</span>'
        return _RE_DUTY.sub(rep, txt)
    s = _apply_plain(s, do_duty)

    return s

_PROSE_EL = re.compile(r'(<(?:p|li)(?:\s+class="(?!muted|srcln)[^"]*")?\s*>)(.*?)(</(?:p|li)>)', re.S)

def mark_page_prose(body):
    """Enrich plain <p> and <li> commentary blocks on overview/topic pages with unified semantic marks,
    skipping blocks that already contain mk-*/c-term/u-key, script/svg/template, or data-srcnote."""
    def rep(m):
        op, inner, cl = m.group(1), m.group(2), m.group(3)
        if 'data-srcnote' in op or '<script' in inner or '<svg' in inner or '<input' in inner or '<button' in inner or '<select' in inner:
            return m.group(0)
        if 'mk-core' in inner or 'mk-term' in inner or 'mk-logic' in inner or 'c-term' in inner:
            return m.group(0)
        if len(re.sub(r'<[^>]+>', '', inner).strip()) < 10:
            return m.group(0)
        return op + mark_ws(inner, 'wcf') + cl
    return _PROSE_EL.sub(rep, body)
