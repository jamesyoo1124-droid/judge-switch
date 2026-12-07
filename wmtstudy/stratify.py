"""Regenerate Online Appendix 1, page 1. Run from wmtstudy after oracle.py and order_test.py."""
import pandas as pd
from pathlib import Path
keys=['direction','A','B']
cases=pd.read_csv('oracle.csv').merge(pd.read_csv('order_results.csv'),on=keys+['total','archive'],validate='one_to_one')
pairs=pd.concat([pd.read_csv(p) for p in sorted(Path('results').glob('*_pairs.csv'))])
cases=cases.merge(pairs.loc[pairs['mode']=='main',keys+['status']],on=keys,validate='one_to_one')
assert len(cases)==759 and set(cases.status)=={'eligible','different'}
assert (cases.loc[cases.status=='different','yes']==1).all()
cols=['archive','policy','uniform_mean','oracle']
cases['less']=(cases.policy<cases.archive).astype(int)
cases['more']=(cases.policy>cases.archive).astype(int)
cases[cols]=cases[cols].div(cases.total,axis=0)*100
for by in [['status','yes'],['direction','yes']]:
 g=cases.groupby(by)
 print(pd.concat([g.size().rename('n'),g[cols].mean().round(2),g[['less','more']].sum()],axis=1).to_string())
