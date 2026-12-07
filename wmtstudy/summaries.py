from pathlib import Path as P
import pandas as pd,numpy as np,math,json
D=P('results')
def read(kind):return pd.concat([pd.read_csv(p) for p in sorted(D.glob('*_'+kind+'.csv'))],ignore_index=True)
allp=read('pairs');p=allp.query('status=="eligible"');a=p.query('mode=="main"');b=p.query('mode=="equal_doc"');pilot=read('pilot')
def blocks(d):return list(d.groupby('direction'))+[('pooled',d)]
def mc(d,k):
 x=d['random_'+k]/2048
 return dict(hits=int(d['random_'+k].sum()),paths=len(x)*2048,pct=100*x.mean(),mcse_pp=100*math.sqrt((x*(1-x)/2047).sum())/len(x),pairs_any=int((x>0).sum()),forward=int(d['forward_'+k].sum()),reverse=int(d['reverse_'+k].sum()))
out={}
for lp,d in blocks(a):
 e=b if lp=='pooled' else b[b.direction==lp];h=pilot if lp=='pooled' else pilot[pilot.direction==lp]
 both=d.merge(e,on=['direction','A','B','leader_A']);t=pd.crosstab(both.flag1_x,both.flag1_y).reindex(index=[0,1],columns=[0,1],fill_value=0).values.tolist()
 out[lp]=dict(n=len(d),flag0=int(d.flag0.sum()),flag1=int(d.flag1.sum()),equal_n=len(e),equal_1=int(e.flag1.sum()),equal_0=int(e.flag0.sum()),same_leader_n=len(both),same_cross=t,mc={k:mc(d,k) for k in ['any0','half0','any1','half1']},pilot=dict(n=len(h),yes=int(h.yes.sum()),no=int((1-h.yes).sum()),unresolved=[int(h['open'+str(q)].sum()) for q in [25,50,75]],mean_d=h.dfrac.mean(),mean_s=h.sfrac.mean(),median_d=h.dfrac.median(),median_s=h.sfrac.median(),full=int((h.dfrac==1).sum()),by_outcome=[dict(yes=int(k),n=len(g),mean_s=g.sfrac.mean(),median_s=g.sfrac.median()) for k,g in h.groupby('yes')]))
print(json.dumps(out,indent=1));(D/'summary.json').write_text(json.dumps(out,indent=2))
