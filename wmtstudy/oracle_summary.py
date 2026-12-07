import pandas as pd,numpy as np,glob
v=pd.read_csv('oracle.csv').merge(pd.read_csv('order_results.csv'),validate='one_to_one')
assert len(v)==759 and (v.oracle<=v.policy).all() and (v.oracle<=v.uniform_mean).all()
s=pd.concat([pd.read_csv(p) for p in glob.glob('results/*_pairs.csv')]).query("mode=='main' and status=='eligible'")
for c in ['oracle','archive','policy','uniform_mean']:v[c]*=100/v.total
for k,x in [('all',v),('matched',v.merge(s[['direction','A','B']]))]:
 for yes,d in x.groupby('yes'):
  print(k,yes,len(d),d[['oracle','archive','policy','uniform_mean']].mean().round(6).to_dict(),'MCSE',100*np.sqrt((d.uniform_var/d.total**2/256).sum())/len(d))
print(v.groupby(['direction','yes'])[['oracle','archive','policy','uniform_mean']].mean())
