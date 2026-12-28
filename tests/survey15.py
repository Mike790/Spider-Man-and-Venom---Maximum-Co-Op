"""Assisted stage survey. Reduce ordinary enemy and boss HP for transition tests."""
from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1


ids = (*range(2,0x24,2),0x26,0x2c,0x2a,*range(0x30,0x42,2))

def wr(a,v):c.c_uint16.from_address(ram+a).value=v
def key(k):
 run(3,k);run(3)
run(1510);run(4,8);run(60)
menu=save()
def start(stage,hero=1,duo=1,cpu=0):
 restore(menu)
 key(32);key(32);key(128);key(16);key(16)
 if not duo:key(16)
 if hero:key(128)
 if cpu:key(2)
 for _ in range(ids.index(stage)):key(2048)
 key(8)
 for i in range(1200):
  run(1,8 if i<330 and i%39==8 else 0)
  if w(0xa0)>=12 and w(p)&1:break
def fmt(*a):return ' '.join('%04x'%w(i) for i in a)
def info():
 return fmt(0xa0e,0xa0,0xa82,0x1e24,0x1f3a,0x9a8,0x4e,0x54)+' | '+' | '.join(fmt(*[b+i for i in (0,4,6,8,10,12,0x18,0x25,0x41)]) for b in (p,q))

def obj():
 return [(a,w(a+4)) for a in range(0xc97,0x161b,116) if w(a)&1 and 0x8034<=w(a+4)<0x816c and not 0x807a<=w(a+4)<0x8084]
def step(at,t):
 x=w(at+6)+w(at+10)
 y=w(at+10)
 targets=[a for a,k in obj() if w(a+65)<0x8000 and not w(a+2)&0x4000 and not w(a+39)&0x4000]
 if not targets:
  if w(0xa0e) in (0x16,0x18,0x1a):
   if w(0xa0e)==0x1a or w(0x1c56)==0x2e:return 65 if t%180<6 else 64
   return 145 if t%180<6 else 144
  return 129 if t%180<4 else 128
 def dist(a):return abs(w(a+6)+w(a+10)-x)+2*abs(w(a+10)-y)
 a=min(targets,key=dist)
 dx=w(a+6)+w(a+10)-x
 dy=w(a+10)-y
 k=(128 if dx>0 else 64) if abs(dx)>42 or bool(w(at)&0x4000)!=(dx<0) else 0
 if abs(dy)>6:k|=16 if dy<0 else 32
 if w(0xa0e) in (0x16,0x18,0x1a) and abs(dx)>115 and t%120<12:k|=1
 if abs(dx)<65 and abs(dy)<20 and t%6<3:k|=2
 if (abs(w(at+8)-w(a+8))>36 or t%400<4) and t%90<5:k|=1
 return k
def summary():
 return fmt(0xa0e,0xa0,0x4e,0x54,0x1c5e,0x1c56,0x1c68,0xa82,0x1e24,0x1f3a,0xb60,0x1e65,0xb16,0xa10)+' '+' '.join(f'{k:x}/{w(a+37):x}/{w(a+65):x}/{w(a+6):x}'for a,k in obj())
h,duo,seed,cap=map(int,sys.argv[3:7])
for st in map(lambda x:int(x,16),sys.argv[7:]):
 start(st,h,duo)
 prev=None
 for t in range(cap):
  if not w(0x1e26):
   for a,k in obj():
    if 1<w(a+65)<0x300:wr(a+65,1)
   keynow=(w(0x1c5e),w(0x1c56),w(0xa82),w(0x1e24))
   if t%1500==0 or prev!=keynow:
    print(t,summary(),flush=True)
    prev=keynow
   if w(0xa10) or w(0xa0e)!=st:break
  run(1,step(p,t),step(q,t+seed) if duo else 0)
 print('END',t,summary(),flush=True)
 assert w(0xa10)==0x4000 and w(0xa0e)==st,hex(st)
print('PASS survey')
