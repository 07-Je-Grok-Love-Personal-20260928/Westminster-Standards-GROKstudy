"""Check source preservation, navigation relations, and the placement of source notes."""
import json,re,subprocess,hashlib
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent.parent
def soup(p):return BeautifulSoup(p.read_text(encoding='utf-8-sig'),'html.parser')
C=json.loads((ROOT/'generator/data/cci_struct.json').read_text(encoding='utf8'))
baseline=subprocess.check_output(['git','show','v3.5-20261129:generator/data/cci_struct.json'],cwd=ROOT)
assert json.loads(baseline)==C,'CCI source data changed'
D=json.loads((ROOT/'generator/data/standards.json').read_text(encoding='utf8'))
assert len(D['wcf'])==33 and len(D['wlc'])==196 and len(D['wsc'])==107
files=list((ROOT/'docs').glob('*.html'));assert len(files)==14
for f in files:
 s=soup(f);assert s.select_one('#notes'),'Missing bottom notes: '+f.name
 assert not s.select('[data-srcnote]'),'Unmoved notes: '+f.name
 n=s.select_one('#notes');next=n.find_next_sibling()
 assert next and 'foot' in next.get('class',[]),'Notes are not last: '+f.name
 for m in s.select('.mm'):
  tabs=m.select('.mm-tab');assert len(tabs)==5
  for tab in tabs:
   panel=m.find(id=tab['aria-controls']);assert panel and panel['aria-labelledby']==tab['id']
 assert s.select_one('.toc-levels') and s.select_one('script[src*="reader36.js"]')
 ids=[e['id'] for e in s.select('[id]')];assert len(ids)==len(set(ids)),f.name+' duplicate ids'
for cr in C['creeds']:
 s=soup(ROOT/'docs'/('clean-'+cr['id']+'.html'))
 expected=BeautifulSoup(''.join('<p>'+x+'</p>' for x in cr['body']),'html.parser').get_text()
 assert re.sub(r'\s+','',s.select_one('#cleanText').get_text())==re.sub(r'\s+','',expected),cr['id']
print('14 pages checked; 33/196/107, source data, 3 clean creeds, 5-mode controls and bottom notes preserved')
