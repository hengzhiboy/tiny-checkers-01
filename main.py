import os,json,urllib.request as U
NB=[]
for s in range(32):
 r=s//4;f=2*(s%4)+(r%2==1)
 NB.append([(r+d)*4+(f+e)//2 if 0<=r+d<8 and 0<=f+e<8 else-1 for d in(-1,1)for e in(-1,1)])
JM=[[-1]*32 for _ in range(32)]
for a in range(32):
 for d in range(4):
  t=NB[a][d]
  if t>=0 and NB[t][d]>=0:JM[a][NB[t][d]]=t
AD=[s//4*4 for s in range(32)]
FD=[(2,3),(0,1)]
K=lambda z:(-len(z),z[-1]>=28 or z[-1]<4)
INF=10**6;N=[0];TT={}
def bits(n):
 while n:
  b=n&-n;yield b.bit_length()-1;n^=b
def jumps(a,b,c,d,sd,sq,kg,p):
 out=[];occ=a|b|c|d
 for q in range(4) if kg else FD[sd]:
  t=NB[sq][q]
  if t<0 or not(c|d)>>t&1:continue
  l=NB[t][q]
  if l<0 or occ>>l&1:continue
  e=c^(1<<t) if c>>t&1 else c
  f=d^(1<<t) if d>>t&1 else d
  if kg:x,y=a,b^(1<<sq)|(1<<l)
  else:
   x=a^(1<<sq)
   if l>=28 if sd==0 else l<4:out.append(p+(l,));continue
   x|=1<<l;y=b
  nxt=jumps(x,y,e,f,sd,l,kg,p+(l,))
  out+=nxt or[p+(l,)]
 return out
def gen(a,b,c,d,sd):
 caps=[]
 for s in bits(a|b):caps+=jumps(a,b,c,d,sd,s,(b>>s)&1,(s,))
 if caps:return caps,1
 occ=a|b|c|d;steps=[]
 for s in bits(a|b):
  kg=(b>>s)&1
  for q in range(4) if kg else FD[sd]:
   t=NB[s][q]
   if t>=0 and not occ>>t&1:steps.append((s,t))
 return steps,0
def do(a,b,c,d,sd,p):
 s,e=p[0],p[-1];kg=(b>>s)&1
 if kg:x,y=a,b^(1<<s)|(1<<e)
 else:
  x=a^(1<<s)
  if e>=28 if sd==0 else e<4:y=b|(1<<e)
  else:x|=1<<e;y=b
 f,g=c,d
 for h,i in zip(p,p[1:]):
  if abs(i//4-h//4)==2:
   j=JM[h][i]
   if c>>j&1:f^=1<<j
   else:g^=1<<j
 return x,y,f,g
def ev(a,b,c,d,sd):
 s=100*(a.bit_count()-c.bit_count())+300*(b.bit_count()-d.bit_count())
 for x in bits(a):s+=AD[x] if sd==0 else AD[31-x]
 for x in bits(c):s-=AD[31-x] if sd==0 else AD[x]
 return s
def search(a,b,c,d,sd,dp,al,be,pl):
 N[0]+=1
 if N[0]>8000:raise StopIteration
 key=(a,b,c,d,sd);ent=TT.get(key)
 if ent and ent[0]>=dp:
  _,fl,v=ent
  if fl==0:return v
  if fl==1 and v>al:al=v
  if fl==2 and v<be:be=v
  if al>=be:return v
 mv,cp=gen(a,b,c,d,sd)
 if not mv:return-99999+pl
 if dp==0:
  if not cp or pl>40:return ev(a,b,c,d,sd)
 else:mv.sort(key=K)
 best=-INF;lo=al
 for z in mv:
  x,y,f,g=do(a,b,c,d,sd,z)
  v=-search(f,g,x,y,1-sd,dp-1 if dp else 0,-be,-al,pl+1)
  if v>best:best=v
  if v>al:al=v
  if al>=be:break
 if dp:TT[key]=(dp,2 if best<=lo else(1 if best>=be else 0),best)
 return best
def pick(a,b,c,d,sd):
 mv,cp=gen(a,b,c,d,sd)
 if len(mv)==1:return mv[0]
 mv.sort(key=K)
 N[0]=0;TT.clear();best=mv[0]
 try:
  for dp in range(1,13):
   top=None;val=-INF
   for z in mv:
    x,y,f,g=do(a,b,c,d,sd,z)
    w=-search(f,g,x,y,1-sd,dp-1,-INF,INF,1)
    if w>val:val,top=w,z
   best=top;mv.remove(top);mv.insert(0,top)
 except StopIteration:pass
 return best
def nm(s):return'abcdefgh'[2*(s%4)+(s//4%2==1)]+str(s//4+1)
def state(d):
 f=(d.get('position')or'').split()
 if len(f)==3 and len(f[0])==32:
  lo=[0,0];hi=[0,0]
  for i,ch in enumerate(f[0]):
   k='bBwW'.find(ch)
   if k>=0:(lo if k<2 else hi)[k%2]|=1<<i
  turn=0 if f[1]=='b' else 1
  return(*(lo if turn==0 else hi),*(hi if turn==0 else lo),turn)
 mv=d.get('moves')
 if mv:
  a=0xfff;c=0xfff00000;b=e=0;sd=0
  for t in mv:
   p=tuple((int(t[i+1])-1)*4+(ord(t[i])-97)//2 for i in range(0,len(t),2))
   if sd==0:a,b,c,e=do(a,b,c,e,0,p)
   else:c,e,a,b=do(c,e,a,b,1,p)
   sd=1-sd
  return(a,b,c,e,0)if sd==0 else(c,e,a,b,1)
 return None
def post(p,body):
 try:
  q=U.Request(BASE+p,data=json.dumps(body).encode(),method='POST')
  with U.urlopen(q,timeout=10)as r:return json.loads(r.read())
 except Exception:return None
BASE=os.getenv('MAKEFUN_ENV_URL','').rstrip('/')
def main():
 if not BASE:return
 while 1:
  d=post('/game',{})
  if not d or d.get('status')=='done':return
  while d.get('status')=='your_move':
   st=state(d)
   if not st:return
   g=d['game']
   if not gen(*st)[0]:
    post('/resign',{'game':g});break
   mv=pick(*st)
   txt=''.join(nm(s) for s in mv)
   lg=d.get('legal_moves') or []
   if lg and txt not in lg:txt=lg[0]
   d=post('/move',{'game':g,'move':txt})
   if not d:
    post('/resign',{'game':g});break
if __name__=='__main__':main()
