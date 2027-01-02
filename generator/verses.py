# -*- coding: utf-8 -*-
"""v5.0 verse store: per-book lazy JSON for scripture popovers.
Supports:
- Full 66-book Chinese Revised Union Version 2010 (和合本修订版 2010 / RCUV) from /workspace/rcuv_raw
- Full 66-book Chinese Union Version 1919 (和合本 1919 / CUV) from /workspace/cuvdata/data/books
- Single-verse, multi-verse, single-chapter (e.g. 创3), and multi-chapter (e.g. 创1-3) references!
Outputs:
- docs/assets/verses/<BOOK>.json     (RCUV 2010 primary + CUV fallback + refs index)
- docs/assets/verses_cuv/<BOOK>.json (CUV 1919 full referenced chapters/verses for offline switching)
"""
import json, os, re, glob, html as H
import bible

HERE = os.path.dirname(os.path.abspath(__file__))
CUVC = os.path.join(HERE, 'data', 'cuv_cache.json')
RCUVC = os.path.join(HERE, 'data', 'rcuv_cache.json')
VC = os.path.join(HERE, 'data', 'vcount.json')
FULL = '/workspace/cuvdata/data/books'
RCUV_RAW = '/workspace/rcuv_raw'

_cuv = json.load(open(CUVC, encoding='utf-8')) if os.path.exists(CUVC) else {}
_rcuv = json.load(open(RCUVC, encoding='utf-8')) if os.path.exists(RCUVC) else {}
_vc = json.load(open(VC, encoding='utf-8')) if os.path.exists(VC) else {}
_full = None
_rcuv_loaded = set()

_RE_H = re.compile(r'<h[1-6][^>]*>.*?</h[1-6]>', re.S | re.I)
_RE_XREF = re.compile(r'[（(]#[^|）)]*|[）)]')
_RE_FN_START = re.compile(r'\(\s*\[\s*\d+\.\d+\s*\]')
_RE_TAG = re.compile(r'<[^>]+>')

def _strip_footnotes(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        m = _RE_FN_START.search(s, i)
        if not m:
            out.append(s[i:])
            break
        out.append(s[i:m.start()])
        depth = 1
        j = m.start() + 1
        while j < n and depth > 0:
            if s[j] in '(（':
                depth += 1
            elif s[j] in ')）':
                depth -= 1
            j += 1
        if depth > 0:
            dot2 = s.find('」。', m.end())
            dot1 = s.find('。', m.end())
            if dot2 != -1 and (dot1 == -1 or dot2 - dot1 < 40):
                j = dot2 + 2
            elif dot1 != -1:
                j = dot1 + 1
            else:
                j = n
        i = j
    return ''.join(out)

def _clean_rcuv(s):
    if not s:
        return ''
    s = _RE_H.sub('', s)
    s = _RE_XREF.sub('', s)
    s = _strip_footnotes(s)
    s = s.replace('<br/>', ' ').replace('<br>', ' ').replace('<br />', ' ')
    s = _RE_TAG.sub('', s)
    s = H.unescape(s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def _load_rcuv_book(code):
    if code in _rcuv_loaded or not os.path.isdir(RCUV_RAW):
        return
    _rcuv_loaded.add(code)
    for f in glob.glob(os.path.join(RCUV_RAW, f'{code}.*.json')):
        try:
            d = json.load(open(f, encoding='utf-8'))
            for r in d.get('record', []):
                ch = int(r['chap'])
                sec = int(r['sec'])
                txt = _clean_rcuv(r.get('bible_text', ''))
                if txt:
                    vid = f'{code}.{ch}.{sec}'
                    _rcuv[vid] = txt
                    ck = f'{code}.{ch}'
                    if sec > _vc.get(ck, 0):
                        _vc[ck] = sec
        except Exception:
            pass

def _load_full():
    global _full
    if _full is None:
        _full = {}
        if os.path.isdir(FULL):
            for f in glob.glob(FULL + '/*.jsonl'):
                for l in open(f, encoding='utf-8'):
                    d = json.loads(l)
                    c = {'MAR': 'MRK'}.get(d['book_code'], d['book_code'])
                    _full[f"{c}.{d['chapter']}.{d['verse']}"] = d['text']
                    k = f"{c}.{d['chapter']}"
                    _vc[k] = max(_vc.get(k, 0), d['verse'])
    return _full

def vcount(code, ch):
    _load_rcuv_book(code)
    k = f'{code}.{ch}'
    if k not in _vc and os.path.isdir(FULL):
        _load_full()
    return _vc.get(k, 0)

def rcuv(vid):
    code = vid.split('.')[0]
    _load_rcuv_book(code)
    return _rcuv.get(vid)

def cuv(vid):
    if vid not in _cuv and os.path.isdir(FULL):
        t = _load_full().get(vid)
        if t:
            _cuv[vid] = t
    return _cuv.get(vid)

UNRES = []

class Page:
    def __init__(self, fn):
        self.fn = fn
        self.refs = {}
        self.n = 0
        self.rcuv_n = 0
        self.cuv_n = 0
        self.ch_n = 0

    def on_ref(self, code, cvn):
        _load_rcuv_book(code)
        if bible.is_chapter_ref(cvn):
            chs = bible.chapters_of(cvn)
            ids = []
            for ch in chs:
                vc = vcount(code, ch)
                if vc <= 0:
                    UNRES.append((self.fn, bible.CN.get(code, code), cvn))
                    return None
                for v in range(1, vc + 1):
                    vid = f'{code}.{ch}.{v}'
                    if rcuv(vid) or cuv(vid):
                        ids.append(vid)
            if not ids:
                UNRES.append((self.fn, bible.CN.get(code, code), cvn))
                return None
            k = bible.key(code, cvn)
            self.n += 1
            self.ch_n += 1
            if k not in self.refs:
                rc = all(rcuv(i) for i in ids)
                if rc:
                    self.rcuv_n += 1
                else:
                    self.cuv_n += 1
                label = f"{bible.CN[code]} 第{chs[0]}章" if len(chs) == 1 else f"{bible.CN[code]} 第{chs[0]}–{chs[-1]}章"
                # store as [title, is_rcuv, ids, chs]
                self.refs[k] = [label, 1 if rc else 0, ids, chs]
            return k

        try:
            ids = bible.verses_of(code, cvn, vcount)
        except Exception:
            ids = []
        if (
            not ids
            or len(ids) > 120
            or any(int(i.split('.')[2]) > vcount(i.split('.')[0], int(i.split('.')[1])) for i in ids)
            or not all(rcuv(i) or cuv(i) for i in ids)
        ):
            UNRES.append((self.fn, bible.CN.get(code, code), cvn))
            return None
        k = bible.key(code, cvn)
        self.n += 1
        if k not in self.refs:
            rc = all(rcuv(i) for i in ids)
            if rc:
                self.rcuv_n += 1
            else:
                self.cuv_n += 1
            self.refs[k] = [bible.CN[code] + ' ' + cvn, 1 if rc else 0, ids, None]
        return k

def link(fn, body):
    pg = Page(fn)
    body = bible.link_html(body, pg.on_ref)
    name = fn[:-5]
    d = os.path.join(HERE, '..', 'docs', 'assets', 'verses')
    d_cuv = os.path.join(HERE, '..', 'docs', 'assets', 'verses_cuv')
    os.makedirs(d, exist_ok=True)
    os.makedirs(d_cuv, exist_ok=True)
    reg = os.path.join(HERE, 'data', 'verse_refs.json')
    R = json.load(open(reg, encoding='utf-8')) if os.path.exists(reg) else {}
    touched = set()
    for k, entry in pg.refs.items():
        b = k.split('.')[0]
        if k not in R.setdefault(b, {}) or R[b][k] != entry:
            R[b][k] = entry
            touched.add(b)
    for b in touched:
        out = {'refs': {}, 'R': {}, 'C': {}}
        out_cuv = {}
        for k, entry in R[b].items():
            t, r, ids = entry[0], entry[1], entry[2]
            chs = entry[3] if len(entry) > 3 else None
            if chs:
                out['refs'][k] = [t, r, {'ch': chs}]
            else:
                out['refs'][k] = [t, r, [i.split('.', 1)[1].replace('.', ':') for i in ids]]
            for i in ids:
                vv = i.split('.', 1)[1]
                rt = rcuv(i)
                ct = cuv(i)
                if rt:
                    out['R'][vv] = rt
                elif ct:
                    out['C'][vv] = ct
                if ct:
                    out_cuv[vv] = ct
                elif rt:
                    out_cuv[vv] = rt
        json.dump(out, open(os.path.join(d, b + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        json.dump(out_cuv, open(os.path.join(d_cuv, b + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(R, open(reg, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    save()
    rep = os.path.join(HERE, 'data', 'verse_report.json')
    r = json.load(open(rep, encoding='utf-8')) if os.path.exists(rep) else {}
    r[name] = {
        'refs': pg.n,
        'unique': len(pg.refs),
        'chapter_refs': pg.ch_n,
        'rcuv': pg.rcuv_n,
        'cuv': pg.cuv_n,
        'unresolved': [u[1] + u[2] for u in UNRES if u[0] == fn],
    }
    json.dump(r, open(rep, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return body

def save():
    json.dump(dict(sorted(_cuv.items())), open(CUVC, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(dict(sorted(_vc.items())), open(VC, 'w', encoding='utf-8'), separators=(',', ':'))
