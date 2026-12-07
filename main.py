# Checkers engine: alpha-beta+TT+PVS, fixed node budget.
import json,os,sys,urllib.request as U
SQ=[];ST=[];JU=[];D=((1,-1),(1,1),(-1,-1),(-1,1))
idx=lambda a,b: a*4+(b-a%2)//2 if 0<=a<8 and 0<=b<8 else-1
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;SQ.append(chr(97+f)+str(r+1))
 ST.append([idx(r+dr,f+df)for dr,df in D]);JU.append([(idx(r+dr,f+df),idx(r+2*dr,f+2*df))for dr,df in D])
DR=(((0,1),range(4)),((2,3),range(4)));PR=(15<<28,15);MV=[];KV=[]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;c=6-abs(2*f-7)//2-abs(2*r-7)//2
 MV.append(100+4*r+2*c+7*(r==0)-4*(f in(0,7)));KV.append(165+3*c)
V=((MV,KV),(MV[::-1],KV[::-1]));INF=10**9;TT={};N=[0,0]
def jumps(m,o,k,f,i,c,g,out,s,kg):
 occ=m|o
 for d in DR[f][kg]:
  mid,land=JU[i][d]
  if land>=0 and o>>mid&1 and not occ>>land&1:
   x=m^(1<<i)^(1<<land);y=o^(1<<mid);z=k&~(1<<mid);g2=g+V[1-f][k>>mid&1][mid]
   if kg:z^=(1<<i)^(1<<land)
   if not kg and PR[f]>>land&1:out.append((-g2-60,g2+V[f][1][land]-V[f][0][s],x,y,z|1<<land,c*32+land))
   else:
    n0=len(out);jumps(x,y,z,f,land,c*32+land,g2,out,s,kg)
    if len(out)==n0:out.append((-g2,g2+V[f][kg][land]-V[f][kg][s],x,y,z,c*32+land))
def gen(m,o,k,f):
 caps=[];mm=m;occ=m|o
 while mm:
  l=mm&-mm;i=l.bit_length()-1;mm^=l;jumps(m,o,k,f,i,32+i,0,caps,i,k>>i&1)
 if caps:caps.sort();return caps
 q=[];mm=m
 while mm:
  l=mm&-mm;i=l.bit_length()-1;mm^=l;kg=k>>i&1
  for d in DR[f][kg]:
   j=ST[i][d]
   if j>=0 and not occ>>j&1:
    z=k^(l^(1<<j))if kg else k|(1<<j)if PR[f]>>j&1 else k
    dl=V[f][kg or PR[f]>>j&1][j]-V[f][kg][i];q.append((-dl,dl,m^l^(1<<j),o,z,(32+i)*32+j))
 q.sort();return q
def S(m,o,k,f,dep,a,b,nc,ply,score):
 N[0]+=1
 if N[0]>N[1]:raise EOFError
 if nc>=40:return 0
 key=m|o<<32|k<<64|f<<96|(nc if nc>20 else 0)<<97;hit=TT.get(key)
 if hit and hit[0]>=dep:
  if hit[2]==0:return hit[1]
  a,b=(max(a,hit[1]),b)if hit[2]==1 else(a,min(b,hit[1]))
  if a>=b:return hit[1]
 ms=gen(m,o,k,f)
 if not ms:return-100000+ply
 cap=ms[0][0]<=-100
 if dep<=0 and not cap:
  return score+max(0,10-(m|o).bit_count())*4*(1 if score>0 else-1)if score else score
 if hit:ms.sort(key=lambda x:x[5]!=hit[3])
 a0=a;best=-INF;bc=ms[0][5]
 for idx,(_,dl,x,y,z,code)in enumerate(ms):
  nd=dep if cap or len(ms)==1 else dep-1;nn=0 if cap else nc+1;sc=-score-dl
  if idx and a+1<b:
   v=-S(y,x,z,1-f,nd,-a-1,-a,nn,ply+1,sc)
   if a<v<b:v=-S(y,x,z,1-f,nd,-b,-a,nn,ply+1,sc)
  else:v=-S(y,x,z,1-f,nd,-b,-a,nn,ply+1,sc)
  if v>best:best,bc=v,code
  a=max(a,v)
  if a>=b:break
 TT[key]=(dep,best,2 if best<=a0 else 1 if best>=b else 0,bc);return best
def choose(pos,legal):
 if len(legal)==1:return legal[0]
 board,side,nc=pos.split();m=o=k=0
 for i,ch in enumerate(board):
  if ch!='.':
   k|=1<<i if ch.isupper()else 0
   m,o=(m|1<<i,o)if ch.lower()==side else(m,o|1<<i)
 f=side=='w';N[0]=0;N[1]=9e4 if(m|o).bit_count()>8 else 16e4
 if len(TT)>4e5:TT.clear()
 ms=gen(m,o,k,f);best=ms[0]
 score=sum(V[f][k>>i&1][i]for i in range(32)if m>>i&1)-sum(V[1-f][k>>i&1][i]for i in range(32)if o>>i&1)
 for dep in range(4,40):
  a=-INF;scored=[]
  try:
   for idx,mv in enumerate(ms):
    _,dl,x,y,z,code=mv;nn=0 if mv[0]<=-100 else int(nc)+1;sc=-score-dl
    if idx:
     v=-S(y,x,z,1-f,dep-1,-a-1,-a,nn,1,sc)
     if v>a:v=-S(y,x,z,1-f,dep-1,-INF,-a,nn,1,sc)
    else:v=-S(y,x,z,1-f,dep-1,-INF,INF,nn,1,sc)
    scored.append((v,mv));a=max(a,v)
  except EOFError:break
  scored.sort(reverse=True);best=scored[0][1];ms=[mv for _,mv in scored]
  if abs(scored[0][0])>9e4 or N[0]*3>N[1]:break
 code=best[5];sq=[]
 while code>1:sq.append(SQ[code%32]);code//=32
 move=''.join(sq[::-1]);return move if move in legal else legal[0]
post=lambda u,p,b:json.load(U.urlopen(U.Request(u+p,data=json.dumps(b).encode(),headers={'content-type':'application/json'})))
if __name__=='__main__':
 u=os.getenv('MAKEFUN_ENV_URL')or sys.exit(1)
 while True:
  g=post(u,'/game',{})
  if g['status']=='done':break
  while g['status']=='your_move':
   try:mv=choose(g['position'],g['legal_moves'])
   except:mv=g['legal_moves'][0]
   g=post(u,'/move',{'game':g['game'],'move':mv})
  print(g['game'],g['outcome'],file=sys.stderr)
