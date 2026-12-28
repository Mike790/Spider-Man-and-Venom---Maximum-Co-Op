"""Snes9x stage, partner and camera regressions. Only Climb exit uses RAM writes."""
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
 if not duo:key(16)
 if hero:key(128)
 for _ in range(ids.index(stage)):key(2048)
 key(8)
 for i in range(1200):
  run(1,8 if i<330 and i%39==8 else 0)
  if w(0xa0)>=12 and w(p)&1:break
 if cpu and w(0x1e24):run(1,0,4)

hero=int(sys.argv[3])
def check_pair():
 assert w(0x1e24)==1 and not w(0x1f3a)
 assert w(0x9a8)==hero*2 and w(0x1f056)==2-hero*2
 assert w(p+4)==0x2000+2*hero and w(q+4)==0x2002-2*hero

for cpu in (0,1):
 start(24,hero,1,cpu)
 assert w(0x1f3a) and not w(0x1e24)
 for t in range(900):
  run()
  if w(0x1e24):break
 if cpu:run(1,0,4)
 check_pair()
 assert 500<t<899 and not w(0xa82)&32
 x=w(q+6)
 speeds=[]
 for i in range(22):
  run()
  speeds.append(w(q+12))
 advance=w(q+6)-x
 assert advance>=56 and speeds.count(4)>=12
 assert w(0x134)==0x10a0 and w(0x1f3e)
 before=w(q+6)
 run(20,0,64)
 assert (w(q+6)>before if cpu else w(q+6)<before)
 print('HQ',hero,cpu,'return',t,'advance',advance,'P2 input delta',w(q+6)-before)

start(12,hero)
assert w(0x9a8)==2*hero
assert w(p+24)==(0x184 if hero else 0xa0)
swings=set()
for t in range(2100):
 run()
 if w(0xa0e)==12 and w(p+37)==0x90 and not w(0xa10):
  swings.add(w(p+24))
 if w(0xa0e)==14 and w(0x1e24) and w(0xa0)>40:break
assert t<2099 and len(swings)>=6
assert all((0x118<=a<=0x130 if hero else 0x26<=a<=0x3c) for a in swings)
check_pair()
print('Chase swing poses',sorted(map(hex,swings)),'Times Square duo',t)

start(10,hero)
v,s=(p,q) if hero else (q,p)
run(90)
assert w(v+24)==0x18e and w(s+24)==0xa8
poses=set()
for i in range(480):
 run()
 poses.add(w(v+24))
 if w(v+37)==40:break
assert 0x150 in poses and not any(0<a<0xf2 for a in poses)
print('Hall recovery',sorted(map(hex,poses)))

for duo in (0,1):
 start(2,hero,duo)
 run(50)
 samples=[]
 for i in range(44):
  k=0 if i==2 else 128
  prev=w(0x4e)
  run(1,k,k)
  samples.append(w(0x4e)-prev)
 assert samples[32:38]==[4]*6
 print('Camera',1+duo,'players',samples[32:38])

start(4,hero)
run(60)
# Stage both heroes at the roof trigger. Let the native wall script execute.
for a in (p,q):
 wr(a+6,0x180)
 wr(a+8,0x165)
 wr(a+10,0x100)
 wr(a+37,0xf0)
wr(0x54,0x100)
wall=set()
for i in range(100):
 run(1,16,16)
 if w(0xa10):break
 wall.add(w(p+24))
assert w(0xa10)==0x4000
assert wall==({0xf2,0xf4,0xf6} if hero else {2,4,6})
print('Assisted roof exit',sorted(map(hex,wall)))

for st in (2,6,10,28):
 start(st,hero,1,1)
 last=direction=0
 turns=[]
 presses=[]
 for i in range(1200):
  run(1,128 if i<100 else 0)
  if not w(0x1e24):break
  now=w(0x1f0a8)
  if now&0x4000 and not last&0x4000:presses.append(i)
  if now&768 and now&768!=direction:
   turns.append(i)
   direction=now&768
  last=now
 def gap(t):return min([j-i for i,j in zip(t,t[1:])] or [999])
 print('CPU',hex(st),i,'attack presses',len(presses),gap(presses),'heading changes',len(turns),gap(turns))
 assert len(presses)>3 and gap(presses)>=5 and gap(turns)>=9
print('PASS',hero)
