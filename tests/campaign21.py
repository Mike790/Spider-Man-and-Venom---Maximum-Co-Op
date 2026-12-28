"""Controller-only Standard campaign. No memory writes, state loads or level select."""
from smoke import *
w=word
p,q=0xb3b,0x1e40
def key(k):
 run(3,k);run(3)
ai=int(sys.argv[3])
run(220);run(4,8);run(60)
key(32);key(32);key(128);key(16);key(16)
key(8)
for i in range(1200):
 run(1,8 if i<330 and i%39==8 else 0)
 if w(0xa0)>=12 and w(p)&1:break
def fmt(*a):return ' '.join('%04x'%w(i) for i in a)
def play(at,t,roof=False):
    def xy(a):return (word(a+6)+word(a+10),word(a+10))
    alley=word(0xa0e)==8
    x,y=xy(at)
    if word(0xa0e)==2 and 1415<x-256<1510 and word(0x4e)>1200 and y<290:return 160
    enemies=[a for a in range(0xc97,0x161b,116) if word(a)&1 and (word(a+4)==0x8048 if roof else word(a+4)>=(0x8034 if word(0xa0e)==10 else 0x8040)) and 0<word(a+65)<0x8000]
    if not ai and not enemies and alley and t>6900 and word(0x1c56)==0x45:
        return (64 if t%1200<800 else 128)|(1 if t%90<6 else 0)
    if not enemies and alley and t>6900 and word(0x1c56)==0x45:
        return 160 if t%400<100 else 128
    if not enemies:return 64 if (word(0xa0e)==2 or (alley and t<7000)) and word(0x1c56)==0x45 else 128
    def distance(a):
        u,v=xy(a)
        return abs(u-x)+abs(v-y)*2
    target=min(enemies,key=distance)
    u,v=xy(target);dx=u-x;dy=v-y;ad=abs(dx)
    turn=bool(word(at)&0x4000)!=(dx<0)
    key=(64 if dx<0 else 128) if ad>(40 if roof else 45) or turn else 0
    if abs(dy)>6:key|=32 if dy>0 else 16
    if ad<(67 if roof else 53) and abs(dy)<(20 if roof else 16) and t%6<3:key|=2
    return key

def obj():
 return [(a,w(a+4)) for a in range(0xc97,0x161b,116) if w(a)&1 and 0x8034<=w(a+4)<0x816c and not 0x807a<=w(a+4)<0x8084]
def step(at,t):
 x=w(at+6)+w(at+10)
 y=w(at+10)
 targets=[a for a,k in obj() if w(a+65)<0x8000 and not w(a+2)&0x4000 and not w(a+39)&0x4000]
 if not targets:return 129 if t%180<4 else 128
 def dist(a):return abs(w(a+6)+w(a+10)-x)+2*abs(w(a+10)-y)
 a=min(targets,key=dist)
 dx=w(a+6)+w(a+10)-x
 dy=w(a+10)-y
 k=(128 if dx>0 else 64) if abs(dx)>42 or bool(w(at)&0x4000)!=(dx<0) else 0
 if abs(dy)>6:k|=16 if dy<0 else 32
 if abs(dx)<65 and abs(dy)<20 and t%6<3:k|=2
 if (abs(w(at+8)-w(a+8))>36 or t%400<4) and t%90<5:k|=1
 return k
def summary():
 return fmt(0xa0e,0xa0,0x4e,0x54,0x1c5e,0x1c56,0x1c68,0xa82,0x1e24,0x1f3a,0xb60,0x1e65,0xb16,0xa10)+' '+' '.join(f'{k:x}/{w(a+37):x}/{w(a+65):x}/{w(a+6):x}'for a,k in obj())

def drive(at,t):
 st=w(0xa0e)
 if st in (2,8):
  if st==8 and w(0x1c56)==0x2e and 0x210<=w(0x4e)<=0x230 and t%600<55:return 129
  return play(at,t)
 if st==4 and tick>=600:return climb(at,tick-600)
 if st==4:return 17 if t%60<3 else 16
 if ai and st==0x14 and t>=9000:
  if t%800<125:return 65 if t%50<5 else 64
  if t%800<215:return 129 if t%50<5 else 128
  return step(at,t)|(1 if t%100<5 else 0)
 if st==12:return 0
 if st>=0x1e and st<=0x22:
  living=[a for a,k in obj() if w(a+65)<0x8000 and not w(a+39)&0x4000]
  if living:
   edge=[w(a+6)+w(a+10)-256-w(0x4e) for a in living]
   if st==0x22 and all(d<8 or d>248 for d in edge) and t%420<245:
    x=w(at+6)+w(at+10)-256-w(0x4e)
    return (128 if x<118 else 64 if x>138 else 0)|(1 if t%85<7 else 0)
   if min(edge)>260 and t%420<130:return 64
   if max(edge)<-4 and t%420<130:return 128
 if ai and st==0x30 and t>=3600 and t%600<210:
  return 129 if t%65<4 else 128
 if st in (0x10,0x1e) and not obj():return 65 if t%180<5 else 64
 if st==0x22 and not obj():return 145 if t%180<5 else 144
 if st in (0x16,0x18,0x1a):return lab(at,t)
 return step(at,t)
def climb(at,t):
 x,y=w(at+6),w(at+8)
 if t>=1480:t+=110
 if t>=1920:return 144 if t<1970 else 640 if t<2025 else 16
 if t>=1590:return 80 if t<1640 else 576 if t<1695 else 144 if x<0x178 else 16
 if t>=1100:return 144 if t<1150 else 640 if t<1210 else 16
 if t<160:return 17 if t%60<3 else 144
 if t>=520:return 80 if t<575 else 576 if t<635 else 144 if x<0x178 else 16
 if x<0x250 or y>0x6a4 and x<0x350:
  if w(at+37)<0x50:return 145 if t%45<4 else 144
  return 640 if t%100<50 else 144
 return 16
def lab(at,t):
 x=w(at+6)+w(at+10)
 y=w(at+10)
 targets=[a for a,k in obj() if w(a+65)<0x8000 and not w(a+2)&0x4000 and not w(a+39)&0x4000]
 if not targets:
  if w(0xa0e)==0x1a or w(0x1c56)==0x2e and w(0xa0e) in (0x16,0x18):return 65 if t%180<6 else 64
  return 145 if t%180<6 else 144
 def dist(a):return abs(w(a+6)+w(a+10)-x)+2*abs(w(a+10)-y)
 a=min(targets,key=dist)
 dx=w(a+6)+w(a+10)-x
 dy=w(a+10)-y
 k=(128 if dx>0 else 64) if abs(dx)>42 or bool(w(at)&0x4000)!=(dx<0) else 0
 if abs(dy)>6:k|=16 if dy<0 else 32
 if abs(dx)>115 and t%120<12:k|=1
 if abs(dx)<65 and abs(dy)<20 and t%6<3:k|=2
 if (abs(w(at+8)-w(a+8))>36 or t%400<4) and t%90<5:k|=1
 return k

old=None
cleared=set()
seen=set()
poses=set()
held=[0,0]
for i in range(180000):
 st=w(0xa0e)
 if st!=old:
  old=st;t=0;print("ENTER",i,summary(),flush=True)
 if w(0x1e12)==0 and w(0x1e1e)==1 and w(0x1e38)==0:
  print('MENU',i,flush=True);break
 if w(0xa10)==0x4000 and st in seen:cleared.add(st)
 assert not w(0xa10)&0x8000,('game over',i,summary())
 if w(0x1e24) and i:assert w(0x1e1e)==ai,('CPU',i,summary())
 tick=t
 if t%1600==0:
  print(i,t,summary(),flush=True)
 if w(0xa10) or not w(0x1e24):a,b=(8 if t%47==4 else 0),0
 else:
  assert w(0x1e38)==1
  if st==30 and not w(0x1e26) and not w(0xa82)&32:assert w(0x692)==0x2529
  seen.add(st)
  a,b=drive(p,t),drive(q,t+2)
  if not w(0x1e26):
   for j,o in enumerate((p,q)):
    pose=w(o+24)
    if (pose and ((j==1 and pose<0xf2) or (j==0 and 0x102<=pose<0x200))) and (st,j,pose) not in poses:
     poses.add((st,j,pose))
     print('POSE',i,t,hex(st),j,hex(pose),hex(w(o+37)),flush=True)
    held[j]=held[j]+1 if 0x120<=w(o+37)<=0x180 else 0
    assert held[j]<280,('HOLD',i,j,summary())
 run(1,a,0 if ai else b|(4 if i==0 else 0))
 t+=1
 if t>35000:raise AssertionError(summary())
else:raise AssertionError(summary())
assert {2,4,6,8,10,14,20,22,24,26,28,30,32,34,38,44,48,50,52}<=seen
print('clear flags',sorted(cleared),'unexpected poses',poses)
assert not poses,poses
assert {2,4,6,8,10,14,20,22,24,26,28,30,32,34,38,44,48,50,52}<=cleared,cleared
run(16)
key(128)
assert w(0x1e16)==2
print('PASS campaign',sorted(seen),'menu accepts changes')
