"""Quick local checks or a fresh replay of the public inputs. Python 3.12."""
import argparse,csv,hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path as P
from fractions import Fraction as F
from statistics import mean
ROOT=P(__file__).resolve().parent
def check(ok,what):
    if not ok: raise ValueError(what)
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def run(d,*args):
    print('Running',d.name,*args,flush=True)
    subprocess.run([sys.executable,*args],cwd=d,check=True,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MPLBACKEND='Agg',PYTHONOPTIMIZE='',PYTHONDONTWRITEBYTECODE='1'))
def quick(d):
    f=d/'first/results';w=d/'wmtstudy'
    # Recompute a displacement threshold from prompt margins without using the paper code.
    rows=read(f/'demo.csv')
    a=[int(x['A_leader'])-int(x['A_rival']) for x in rows]
    b=[int(x['B_leader'])-int(x['B_rival']) for x in rows]
    def worst(t,h):
        lo=max(0,t-h);hi=min(len(a),t+h)
        return sum(b[:lo])+sum(a[lo:])+sum(sorted(b[i]-a[i] for i in range(lo,hi))[:t-lo])
    check(min(worst(t,4) for t in range(len(a)+1))>=0,'width 4')
    check(next((t,worst(t,5)) for t in range(len(a)+1) if worst(t,5)<0)==(421,-20),'width 5')
    print('JuStRank example: no strict loss at width 4. First loss at width 5, step 421, margin -20.')
    s=read(f/'size.csv')
    check((len(s),sum(int(x['possible_100']) for x in s),sum(int(x['ever_100']) for x in s))==(573,400,111),'JuStRank')
    leader=next(x['A_winner'] for x in read(f/'mt_summary.csv') if x['frame']=='matched')
    mt=[F(x['worst']) for x in read(f/'mt_pairs.csv') if x['frame']=='matched' and x['a']==leader]
    check(len(mt)==5 and -F(1,100)<=min(mt)<0,'MT-Bench')
    z=[x for p in (w/'results').glob('*_pairs.csv') for x in read(p) if x['mode']=='main' and x['status']=='eligible']
    check((len(z),sum(int(x['flag1']) for x in z),sum(int(x['random_any1']) for x in z))==(259,79,2291),'WMT24 paths')
    print('Table 9, loss above one point: JuStRank 400/573, MT-Bench 0/1, WMT24 79/259.')
    key=lambda x:(x['direction'],x['A'],x['B'])
    orig=read(w/'oracle.csv');order=read(w/'order_results.csv');v={key(x):x for x in order}
    check(len(orig)==len(order)==len(v)==len(set(map(key,orig)))==759,'pair IDs')
    for x in orig:
        y=v[key(x)]
        check(x['total']==y['total'] and x['archive']==y['archive'],'alignment')
        check(int(x['oracle'])<=min(int(y['policy']),int(x['archive'])),'cost')
    for flag,expected in [('1',(579,'44.86','29.87','15.59')),('0',(180,'97.99','95.75','94.91'))]:
        g=[x for x in orig if x['yes']==flag]
        stats=tuple(format(float(100*mean(F(int((v[key(x)] if c=='policy' else x)[c]),int(x['total'])) for x in g)),'.2f') for c in ('archive','policy','oracle'))
        check((len(g),*stats)==expected,'Table 8')
        print('Possible' if flag=='1' else 'Ruled out',len(g),'archive / initial / minimum (%)',*stats)
    run(w,'partial_check.py')
def compare(a,b):
    check(a.is_file() and digest(a)==digest(b),'Output mismatch: '+str(a))
def full(opt):
    dest=opt.output.resolve()
    dest.mkdir(parents=True,exist_ok=False)
    for n in ['first','wmtstudy']:shutil.copytree(ROOT/n,dest/n)
    for n in ['plots.py','plot4.py']:shutil.copy2(ROOT/n,dest/n)
    f=dest/'first';w=dest/'wmtstudy'
    if opt.cache:
        c=opt.cache.resolve()
        shutil.copytree(c/'first',f/'data')
        shutil.copyfile(c/'source.tgz',w/'wmt/source.tgz')
    run(w,'restore.py','--data')
    for sub in [f,w]:(sub/'results').rename(sub/'expected')
    for n in 'study queues sensitivity mt queue_test validate figure'.split():run(f,n+'.py')
    for n in 'run crosscheck summaries diagnostic extension verify_extension oracle order_test oracle_summary stratify reverse verify_oracle audit_extra'.split():run(w,n+'.py')
    for sub in [f,w]:
        for p in (sub/'expected').iterdir():
            if p.suffix in ('.csv','.json'):compare(sub/'results'/p.name,p)
    for n in ['negative_bounds.csv','weight_intervals.csv','reverse.csv','order_results.csv']:compare(w/n,ROOT/'wmtstudy'/n)
    # Tied optimal document sets and search node counts can differ across solver builds.
    def costs(p):return sorted(tuple(r[k] for k in ['direction','A','B','yes','total','oracle']) for r in read(p))
    check(costs(w/'oracle.csv')==costs(ROOT/'wmtstudy/oracle.csv'),'optimal costs')
    shutil.copyfile(f/'queue.pdf',dest/'queue.pdf')
    for n in ['plots.py','plot4.py']:run(dest,n)
    quick(dest)
    print('Full replay passed. Figures and tables:',dest)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--full',action='store_true',help='Fetch public data and recompute. See README for dependencies and download size.')
    ap.add_argument('--cache',type=P,help='Local inputs for full run: first/*.parquet plus source.tgz')
    ap.add_argument('--output',type=P,default=P('replay-output'),help='A new directory for full replay')
    opt=ap.parse_args()
    if not __debug__:raise SystemExit('Enable Python assertions.')
    if (ROOT/'SHA256.json').exists():
        for n,h in json.loads((ROOT/'SHA256.json').read_text()).items():check(digest(ROOT/n)==h,n)
    run(ROOT/'wmtstudy','restore.py')
    quick(ROOT)
    if opt.full:full(opt)
    else:print('Offline checks passed on derived files. Use --full to recompute from raw scores.')
