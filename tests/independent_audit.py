import json, pathlib, subprocess, random, math, hashlib, base64, re, zipfile
p=pathlib.Path(__file__).resolve().parents[1] / 'index.html'; s=p.read_text(); engine=s[s.index('function solveVolumes('):s.index('function allocationTable(')]; rng=random.Random(91); cases=[]
def material(c,t,mw=100,avail=1e8,keep=0):return dict(name='M',stock=str(c),target=str(t),mw=str(mw),available=str(avail),keep=str(keep))
def sample(r,v,b='total',rules=None,pre=None,targets=None,weight=1):return dict(name='S',ratios=list(map(str,r)),v=str(v),basis=b,rules=rules or [],pre=pre or [],targets=targets or [],weight=str(weight))
def case(name,ms,ts,expected=None,**kw):
 d=dict(materials=ms,samples=ts,mode='mass',reserve='0',preExtra='0',preExtraMode='percent',allocation='manual',distribution='equal');d.update(kw);cases.append(dict(name=name,s=d,expected=expected))
for mode in ['mass','volume','mol']:
 for i in range(100):
  c=[rng.randint(1,40) for _ in range(3)]; mw=[rng.randint(50,500) for _ in c]; r=[rng.randint(1,200) for _ in c]; total=rng.randint(10,1000); u=[c[j] if mode=='mass' else 1 if mode=='volume' else c[j]/mw[j] for j in range(3)]; a=[r[j]/u[j] for j in range(3)]; v=[total*x/sum(a) for x in a]; case(mode+str(i),[material(2*x,x,m) for x,m in zip(c,mw)],[sample(r,total)],dict(volumes=[v],stocks=[x/2 for x in v]),mode=mode)
for kind in ['mass','volume','mol']:
 for basis in ['before','after']:
  for i in range(50):
   c=[rng.randint(1,40) for _ in range(2)]; mw=[rng.randint(50,500) for _ in c]; q=rng.randint(1,90); a=rng.randint(1,500); u=[c[j] if kind=='mass' else 1 if kind=='volume' else c[j]/mw[j] for j in range(2)]; b=a*u[0]/u[1]*q/(100 if basis=='before' else 100-q); case(kind+basis+str(i),[material(2*x,x,m) for x,m in zip(c,mw)],[sample([1,0],a,'0',[dict(kind='ratio'),dict(kind=kind,basis=basis,rate=str(q),refs=[0])])],dict(volumes=[[a,b]],stocks=[a/2,b/2]))
ms=[material(30,10,avail=500,keep=100),material(4,4,avail=100),material(4,4,avail=100)]
case('shared premix fixed extra',ms,[sample([200,3,1],400,'0',pre=[1,2]),sample([200,3,1],400,'0',pre=[1,2],targets=['20','',''])],dict(volumes=[[400,15,5],[400,30,10]],stocks=[400,60,20],groups=1),preExtra='20',preExtraMode='volume')
for dist,vs in [('equal',[200,200,200]),('weighted',[150,300,150]),('stock',[400,200,400/3])]:
 case('auto '+dist,[ms[0]],[sample([1],1,'0',targets=[str(c)],weight=w) for c,w in zip([10,20,30],[1,2,1])],dict(volumes=[[v] for v in vs],stocks=[400]),allocation='auto',distribution=dist)
case('direct',[material(10,10),material(4,4)],[sample([1,0],100,'total',[dict(kind='ratio'),dict(kind='direct',rate='20')])],dict(volumes=[[80,20]],stocks=[80,20]))
for name,m,t in [('negative volume',material(10,10),sample([1],-1,'0')),('zero concentration',material(10,0),sample([1],10,'0')),('above stock',material(10,11),sample([1],10,'0')),('blank stock',material('',1),sample([1],10,'0'))]:case(name,[m],[t],dict(reject=True))
case('insufficient stock',[material(10,10,avail=50,keep=10)],[sample([1],45,'0')],dict(error=True))
case('positive addition on zero reference',[material(10,10),material(10,10),material(10,10)],[sample([1,0,0],100,'0',[dict(kind='ratio'),dict(kind='ratio'),dict(kind='mass',rate='10',basis='before',refs=[1])])],dict(reject=True))
case('aggregate overflow',[material(1,1,avail=1e308)],[sample([1],1e308,'0'),sample([1],1e308,'0')],dict(reject=True))
case('tiny stock shortage',[material(1,1,avail=0)],[sample([1],1e-10,'0')],dict(error=True))
# Shared premix B/C, mass ratio A:B=10:2, C added at 20 wt% of B.
# B/C working concentrations fixed; A working concentration differs by sample.
for i in range(120):
 a=rng.randint(20,400); b=rng.randint(20,400); ca=rng.randint(2,20); cb=rng.randint(2,10); cc=rng.randint(2,10); extra=rng.randint(0,50); reserve=rng.randint(0,25)
 va=[a,b]; vb=[a*ca/5/cb,b*ca*2/5/cb]; vc=[v*cb*.2/cc for v in vb]; need=sum(vb)+sum(vc); frac=sum(vb)/need; made=need+extra
 ms=[material(ca*2,ca),material(cb*2,cb),material(cc*2,cc)]
 ts=[sample([10,2,0],v,'0',[dict(kind='ratio'),dict(kind='ratio'),dict(kind='mass',rate='20',basis='before',refs=[1])],pre=[1,2],targets=[str(c),'','']) for v,c in zip(va,[ca,2*ca])]
 factor=1+reserve/100
 case('composite'+str(i),ms,ts,dict(volumes=[[x,y,z] for x,y,z in zip(va,vb,vc)],stocks=[(a/2+b)*factor,made*frac/2*factor,made*(1-frac)/2*factor],groups=1),preExtra=str(extra),preExtraMode='volume',reserve=str(reserve))
# Auto allocation with fixed premix surplus and dilution reserve; B is limiting.
for i in range(80):
 cap=rng.randint(100,500); extra=rng.randint(0,40); reserve=rng.randint(0,20); factor=1+reserve/100
 # A:B:C volume ratio 4:2:1, A basis; B stock is twice working concentration.
 # two samples: B need = k, C need = k/2; B share of extra = 2/3.
 k=2*cap/factor-2*extra/3
 ms=[material(20,10),material(8,4,avail=cap+10,keep=10),material(6,3)]
 ts=[sample([4,2,1],1,'0',pre=[1,2]) for _ in range(2)]
 case('auto composite'+str(i),ms,ts,dict(volumes=[[k,k/2,k/4]]*2,stocks=[k*factor,cap,cap/2],groups=1),mode='volume',allocation='auto',preExtra=str(extra),preExtraMode='volume',reserve=str(reserve))
js=engine+'''\nconst blankRule=()=>({kind:'ratio',rate:'0',basis:'before',refs:[]});const cases=JSON.parse(require('fs').readFileSync(0,'utf8'));let pass=0,fail=[];const near=(a,b)=>Number.isFinite(a)&&Math.abs(a-b)<=1e-9*Math.max(Math.abs(b),1e-12);for(const {name,s,expected:e} of cases){let o;try{o=calculate(s)}catch(x){if(e.reject){pass++;continue}fail.push({name,error:x.message});continue}let ok=!e.reject;if(e.error)ok=ok&&o.errors.length>0;else ok=ok&&!o.errors.length;if(e.volumes)ok=ok&&e.volumes.every((v,i)=>v.every((x,j)=>near(o.samples[i].volumes[j],x)));if(e.stocks)ok=ok&&e.stocks.every((x,j)=>near(o.stocks[j].stock,x));if(e.groups)ok=ok&&o.groups.length===e.groups;if(ok)pass++;else fail.push({name,volumes:o.samples.map(t=>t.volumes),stocks:o.stocks.map(t=>t.stock),errors:o.errors})}console.log(JSON.stringify({total:cases.length,pass,fail},null,2));'''
result=subprocess.run(['node','-e',js],input=json.dumps(cases),text=True,capture_output=True,check=True);print(result.stdout)
if json.loads(result.stdout)["fail"]: raise SystemExit(1)
