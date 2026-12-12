import csv,json,itertools,random,math
header,*rows=list(csv.reader(open('inputs.csv')))
x=[list(map(float,r[1:])) for r in rows]
def solve(x,skip=-1,hell=False):
 def norm(v):
  y=[a for j,a in enumerate(v) if j!=skip]
  return [a/sum(y) for a in y]
 def dist(a,b):
  if hell:return math.sqrt(sum((math.sqrt(i)-math.sqrt(j))**2 for i,j in zip(a,b))/2)
  return sum(abs(i-j) for i,j in zip(a,b))/2
 z=list(map(norm,x))
 d=[[dist(a,b) for b in z[3:]] for a in z[:3]]
 return sorted((100*sum(d[i][j] for i,j in enumerate(p))/3,''.join('IJO'[j] for j in p)) for p in itertools.permutations(range(3))),d
rank,d=solve(x)
checks=[]
for j,name in enumerate(['Hellinger']+['Omit '+v for v in header[1:]]):
 r,_=solve(x,j-1,j==0)
 checks.append([name,r[0][1],round(r[0][0],2),round(r[1][0]-r[0][0],2)])
rng=random.Random(47)
counts=[]
for e in [.5,2]:
 n=0
 for _ in range(10000):
  z=[[max(0,v+rng.uniform(-e,e)) for v in row] for row in x]
  n+=solve(z)[0][0][1]=='IJO'
 counts.append([e,n,10000-n])
results={'Assignments':[['US order','Mean TV × 100']]+[[s,round(v,3)] for v,s in rank],
'Pair distances':[['Kenya','US I','US J','US O']]+[[s]+[round(100*a,2) for a in row] for s,row in zip('IJO',d)],
'Sensitivity':[['Specification','Winner','Distance × 100','Lead']]+checks,
'Rounding stress':[['± points','IJO wins','Other wins']]+counts}
curve=[]
for k in range(101):
 r,_=solve([[a*k/100]+v for a,*v in x])
 curve.append([k,r[0][1],round(r[0][0],2),round(r[1][0]-r[0][0],2)])
json.dump(dict(tables=results,curve=curve),open('results.json','w'),indent=1)
print(results)
