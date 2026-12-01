"""Portable cached build; Python 3.12+, Shapely. Existing diagram cache avoids browser rendering."""
from pathlib import Path
import subprocess,sys,os
ROOT=Path(__file__).resolve().parent.parent
assert sys.version_info>=(3,12),'Use Python 3.12 or newer'
os.environ['PYTHONUTF8']='1'
for name in ['build_docs.py','build_pages.py','prerender_mermaid.py']:
 subprocess.run([sys.executable,str(ROOT/'generator'/name)],cwd=ROOT,check=True)
for f in (ROOT/'docs').rglob('*'):
 if f.is_file() and f.suffix in {'.html','.css','.js','.json','.vtt','.txt'}:f.write_bytes(f.read_bytes().replace(b'\r\n',b'\n'))
print('Packaged docs/ with LF text assets')
