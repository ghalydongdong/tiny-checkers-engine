import json,os,urllib.request
U=os.environ["MAKEFUN_ENV_URL"]
RC=[(i//4,(i%4)*2+(i//4)%2)for i in range(32)]
IX={p:i for i,p in enumerate(RC)}
NB=[[IX.get((r+dr,c+dc),-1)for dr,dc in((-1,-1),(-1,1),(1,-1),(1,1))]for r,c in RC]
SQ=["abcdefgh"[c]+str(r+1)for r,c in RC]
ADV=(6,0,2,5,9,14,20,0)
KC=tuple(6 if 2<=r<=5 and 2<=c<=5 else 0 for r,c in RC)
TT={}
N=[0]
LIM=[16000]
INF=10**9
def dirs(p):
 return(2,3)if p=="b"else(0,1)if p=="w"else(0,1,2,3)
def cap(b,s,p,path,out):
 for d in dirs(p):
  m=NB[s][d]
  if m<0:continue
  l=NB[m][d]
  if l<0:continue
  q=b[m]
  if q=="."or q.lower()==p.lower()or b[l]!=".":continue
  b[s]=".";b[m]=".";b[l]=p
  r=RC[l][0]
  if(p=="b"and r==7)or(p=="w"and r==0):
   b[l]=p.upper();out.append(path+(l,))
  else:
   n=len(out);cap(b,l,p,path+(l,),out)
   if len(out)==n:out.append(path+(l,))
  b[s]=p;b[m]=q;b[l]="."
def gen(b,sd):
 out=[]
 for s in range(32):
  p=b[s]
  if p!="."and p.lower()==sd:cap(b,s,p,(s,),out)
 if out:return out
 for s in range(32):
  p=b[s]
  if p!="."and p.lower()==sd:
   for d in dirs(p):
    t=NB[s][d]
    if t>=0 and b[t]==".":out.append((s,t))
 return out
def do(b,mv):
 b=list(b);p=b[mv[0]];cp=False
 for a,c in zip(mv,mv[1:]):
  ra,ca=RC[a];rc,cc=RC[c]
  if abs(ra-rc)==2:b[IX[((ra+rc)//2,(ca+cc)//2)]]=".";cp=True
  b[a]="."
 r=RC[mv[-1]][0]
 if p=="b"and r==7:p="B"
 if p=="w"and r==0:p="W"
 b[mv[-1]]=p
 return b,cp
def ev(b):
 s=0;n=0
 for i,p in enumerate(b):
  if p==".":continue
  n+=1;r=RC[i][0]
  if p=="b":s+=100+ADV[r]
  elif p=="w":s-=100+ADV[7-r]
  elif p=="B":s+=165+KC[i]
  else:s-=165+KC[i]
 if n<=12:s+=s//4
 return s
def srch(b,sd,d,a,be,ply,hc):
 N[0]+=1
 if N[0]>LIM[0]:raise TimeoutError
 if hc>=40:return 0
 mv=gen(b,sd)
 if not mv:return-100000+ply
 iscap=abs(RC[mv[0][1]][0]-RC[mv[0][0]][0])==2
 if d<=0 and not iscap:
  v=ev(b);return v if sd=="b"else-v
 key=("".join(b),sd);ent=TT.get(key);bm=None
 if ent and ent[0]>=d:
  if ent[2]==0:return ent[1]
  if ent[2]==1:a=max(a,ent[1])
  else:be=min(be,ent[1])
  if a>=be:return ent[1]
  bm=ent[3]
 def ok(m):
  if m==bm:return-9
  if abs(RC[m[1]][0]-RC[m[0]][0])==2:
   ra,ca=RC[m[0]];rc,cc=RC[m[1]]
   v=b[IX[((ra+rc)//2,(ca+cc)//2)]]
   return-2 if v.isupper()else-1
  return 0
 mv.sort(key=ok)
 a0=a;best=-INF;bmv=mv[0]
 fc=1
 for m in mv:
  nb,cp=do(b,m)
  nx="w" if sd=="b" else "b";nh=0 if cp else hc+1
  if fc:
   v=-srch(nb,nx,d-1,-be,-a,ply+1,nh);fc=0
  else:
   v=-srch(nb,nx,d-1,-a-1,-a,ply+1,nh)
   if a<v<be:v=-srch(nb,nx,d-1,-be,-a,ply+1,nh)
  if v>best:best=v;bmv=m
  if v>a:a=v
  if a>=be:break
 TT[key]=(d,best,1 if best>=be else 2 if best<=a0 else 0,bmv)
 return best
def choose(b,sd,hc):
 mv=gen(b,sd)
 if len(mv)==1:return mv[0]
 if len(TT)>400000:TT.clear()
 best=mv[0];N[0]=0
 LIM[0]=18000+(24-sum(1 for p in b if p!="."))*700
 for d in range(2,30):
  try:srch(b,sd,d,-INF,INF,0,hc)
  except TimeoutError:break
  ent=TT.get(("".join(b),sd))
  if ent:best=ent[3]
 return best
def post(p,body):
 r=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 return json.load(urllib.request.urlopen(r))
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  f=g["position"].split()
  m=choose(list(f[0]),f[1],int(f[2]))
  ms="".join(SQ[i] for i in m)
  if ms not in g["legal_moves"]:ms=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":ms})
