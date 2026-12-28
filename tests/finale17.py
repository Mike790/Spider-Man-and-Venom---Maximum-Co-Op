"""Controller-only test of both Carnage fights, ending and menu restart."""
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

def key(k):
 run(3,k);run(3)
# Check that audio continues well past the transition without saving audio.
vol=[]
@c.CFUNCTYPE(c.c_size_t,P,c.c_size_t)
def levels(data,n):
 samples=c.cast(data,c.POINTER(c.c_int16))
 if n:vol.append((sum(samples[j]**2 for j in range(0,2*n,8))/((n+3)//4))**0.5)
 return n
core.retro_set_audio_sample_batch(levels)
def meter(n):
 vol.clear()
 run(n)
 return int(sum(vol)/max(1,len(vol)))
run(220);run(4,8);run(60)
menu=save()
def start(stage,hero=1,duo=1):
 restore(menu)
 key(32);key(32);key(128);key(16);key(16)
 if not duo:key(16)
 if hero:key(128)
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
h,cpu,skip=map(int,sys.argv[3:])
assert cpu in (0,1,2)
start(50,h)
enabled=False
seen=set()
clears=set()
roll=0
for i in range(26500):
 stage=w(0xa0e)
 if not w(0x1e26):
  if w(0x1e12)==0 and w(0x1e1e)==1 and w(0x1e38)==0:
   print(i,'menu',summary());break
  if w(0xa10)==0x4000 and stage in seen and stage not in clears:
   clears.add(stage)
   print('Clear',i,summary(),flush=True)
  if stage==52 and w(0x1d72)==0xff52:roll=max(roll,w(0xab6))
  if stage in (50,52) and not w(0xa10) and w(0x1e24) and not w(0x1f3a) and any(k==(0x806e if stage==50 else 0x8070) for a,k in obj()):
   if stage not in seen:print('Fight',i,summary(),fmt(0x992,0xb28,0x9a8,p+4,q+4))
   if stage in seen:assert w(0x1e1e)==cpu
   seen.add(stage)
   assert not any(w(a) for a in (0x992,0xb28,0x1f040)),(i,summary())
   assert (w(p+4),w(q+4))==(0x2000+h*2,0x2002-h*2),(i,summary(),fmt(p+4,q+4))
 if cpu!=1 and not enabled and w(0x1e24) and not w(0xa10):
  run(1,4 if cpu==2 else 0,4)
  enabled=True
  continue
 if w(0xa10) or w(0x1f3a):
  k=8 if skip and i%47==2 else 0
  if not skip and stage==52 and w(0xa10)==0x4000 and not roll and i%80==2:k=1
  run(1,k)
 else:run(1,step(p,i)|(2048 if i%31==0 else 0),step(q,i+3))
else:raise AssertionError(summary())
print('credits',roll)
assert seen==clears=={50,52} and (skip or roll>=0x3df)
run(30)
assert w(0xa92)==0x934
music=meter(180),meter(180)
print("menu audio",music)
assert min(music)>100
key(2048);key(2048);key(8)
for j in range(950):run(1,8 if j<330 and j%39==8 else 0)
print('relaunch',info(),fmt(0x1e12,0x1e1e,0x990,0x1f03e,0x1e38,0x1f026))
assert w(0xa0e)==6 and w(0x1e24) and w(0x1e1e)==1 and not w(0x1e38)
print('PASS finale',h,cpu,skip)
