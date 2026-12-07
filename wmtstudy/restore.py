"""Run in an empty working directory containing the exported PDF attachments.
Optional argument: path to the PDF (requires PyMuPDF). Add --data to fetch
or unpack the original WMT release. No files are executed by this script.
"""
import sys,hashlib,json,tarfile,urllib.request,shutil
from pathlib import Path as P
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(ok,why):
 if not ok:raise ValueError(str(why))
def save(p,b):
 check(p.resolve().is_relative_to(P.cwd().resolve()),p)
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():check(p.read_bytes()==b,'Different file exists: '+str(p))
 else:p.write_bytes(b)
args=[s for s in sys.argv[1:] if s!='--data']
if args:
 import fitz
 with fitz.open(args[0]) as pdf:
  for n in pdf.embfile_names():
   check(P(n).name==n and n not in ('.','..'),n)
   save(P(n),pdf.embfile_get(n))
for parent in ['proof','results','wmt','ready']:
 for f in P('.').glob(parent+'__*'):
  save(P(parent)/f.name.split('__',1)[1],f.read_bytes())
for n,h in json.loads(P('proof/results.json').read_text()).items():check(digest(P(n))==h,n)
print('Report manifest matches. Verify timestamp signatures separately.')
if '--data' not in sys.argv:sys.exit(0)
m=json.loads(P('wmt/manifest.json').read_text())
a=P('wmt/source.tgz')
def valid(n):return (P('wmt')/n).is_file() and digest(P('wmt')/n)==m['files'][n]
if not all(map(valid,m['files'])):
 if not a.exists():
  check(m['url']=='https://data.statmt.org/wmt26/mt-metrics-eval-v2.tgz','unexpected URL')
  with urllib.request.urlopen(m['url']) as r,a.with_suffix('.part').open('wb') as t:shutil.copyfileobj(r,t)
  a.with_suffix('.part').rename(a)
 check(digest(a)==m['sha256'],'Archive changed. Obtain the pinned copy.')
 with tarfile.open(a,'r|gz') as t:
  for e in t:
   if e.name in m['files']:
    check(e.isfile() and e.name.startswith('mt-metrics-eval-v2/wmt24/') and '..' not in P(e.name).parts,e.name)
    save(P('wmt')/e.name,t.extractfile(e).read())
check(all(map(valid,m['files'])),'Missing or altered input')
print('All selected WMT files match.')
