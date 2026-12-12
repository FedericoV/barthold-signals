import numpy as np,csv,json,math,itertools
from scipy.stats import norm
def read(f):return list(csv.reader(open(f+'.csv')))[1:]
data=np.array([list(map(int,row[2:])) for row in read('counts')]).reshape(2,7,3)
assert (data[:,0]==data[:,1:3].sum(1)).all()
rng=np.random.default_rng(730)
def ci(d,v):
 return [math.exp(d),math.exp(d-1.96*v),math.exp(d+1.96*v)]
results=[];es=[];ps=[];se=[]
for n,*r in read('adjusted'):
 k,l,u,a,b,c=np.log(list(map(float,r)))
 sk,sa=(u-l)/3.92,(c-b)/3.92
 d=k-a;v=math.hypot(sk,sa)
 es.append(d);se.append([sk,sa]);ps.append(2*norm.sf(abs(d/v)))
 results.append([n,*ci(d,v),ps[-1],1/math.exp(d)])
for i,row in enumerate(results):row.append(min(1,max(ps[i],2*min(ps))))
cov=[]
for rho in [-.5,0,.5,.9]:
 v=math.sqrt(sum(a*a+b*b-2*rho*a*b for a,b in zip(*se)))
 cov.append([rho,*ci(es[0]-es[1],v)])
std=[];share=[]
for title,rows in [('Raw',[0]),('Age',[1,2]),('Female / male',[3,4]),('Aversion • extra',[5,6])]:
 x=data[:,rows,:];w=x.sum((0,2))/x.sum()
 est=[];sims=[]
 for y in x:
  p=y/y.sum(1,keepdims=True)
  est.append(w@p)
  sims.append(sum(z*rng.multinomial(t,pr,10000)/t for z,t,pr in zip(w,y.sum(1),p)))
 diff=(est[0]-est[1])*100
 lo,hi=np.percentile((sims[0]-sims[1])*100,[2.5,97.5],axis=0)
 for i,n in enumerate(['Implant','Mixed','Oral']):
  share.append([title,n,est[0][i]*100,est[1][i]*100,diff[i],lo[i],hi[i]])
for i,n in enumerate(['Implant','Mixed']):
 def odds(x):return x[0,i]*x[1,2]/(x[1,i]*x[0,2])
 a,b=data[:,5:7];m=data[0,0]-a.sum(0)
 vals=[odds(a+np.array([u,m-u])) for u in map(np.array,itertools.product(*(range(j+1) for j in m)))]
 std.append([n,odds(a),min(vals),max(vals),odds(b)])
# Exploratory cross-site prediction: binary oral-centered status.
transport=[];pred=[]
for site,a,b in [('Kenya → US',data[0,5:],data[1,5:]),('US → Kenya',data[1,5:],data[0,5:])]:
 def rate(t):return t[:,2]/t.sum(1)
 def loss(q):
  return ((b[:,2]*(1-q)**2+b[:,:2].sum(1)*q**2).sum()/b.sum())
 q=rate(a);baseline=a[:,2].sum()/a.sum();local=b[:,2].sum()/b.sum()
 transport.append([site,loss(baseline),loss(q),loss(local),loss(rate(b))])
 for j,n in enumerate(['Averse','Other response']):
  pred.append([site,n,q[j]*100,rate(b)[j]*100,(rate(b)[j]-q[j])*100])
out=dict(ratios=results,cov=cov,standard=share,raw=std,transport=transport,pred=pred)
json.dump(out,open('results.json','w'),indent=1)
for k,v in out.items():print(k,[[a if isinstance(a,str) else round(a,4) for a in row] for row in v if k!='standard' or row[1]=='Oral'])
# Difference-in-differences on the probability scale, independent cells.
av=data[:,5:7,:]
prob=av[:,:,2]/av.sum(2)
riskdiff=prob[:,0]-prob[:,1]
dd=riskdiff[0]-riskdiff[1]
sd=np.sqrt((prob*(1-prob)/av.sum(2)).sum())
out['absolute']=[float(100*x) for x in [*riskdiff,dd,dd-1.96*sd,dd+1.96*sd]]
print(out['absolute'])
json.dump(out,open('results.json','w'),indent=1)
# Check transfer performance under independent multinomial sampling, refitting within each sample.
boot=[]
for y in av:
 boot.append(np.array([rng.multinomial(row.sum(),row/row.sum(),10000) for row in y]).transpose(1,0,2))
out['predictive_check']=[]
for tag,a,b in [('Kenya → US',boot[0],boot[1]),('US → Kenya',boot[1],boot[0])]:
 def score(q):
  return ((b[:,:,2]*(1-q)**2+b[:,:,:2].sum(2)*q**2).sum(1)/b[0].sum())
 gain=score(a[:,:,2].sum(1,keepdims=True)/a[0].sum())-score(a[:,:,2]/a.sum(2))
 out['predictive_check'].append([tag,*np.percentile(gain,[2.5,50,97.5])])
print(out['predictive_check'])
json.dump(out,open('results.json','w'),indent=1)
