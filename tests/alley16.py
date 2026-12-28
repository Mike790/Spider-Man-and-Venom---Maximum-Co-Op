"""Controller-only Alleyway route followed by injected missing-cue regressions."""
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
def fmt(*a):return ' '.join('%04x'%w(i) for i in a)
def info():
 return fmt(0xa0e,0xa0,0xa82,0x1e24,0x1f3a,0x9a8,0x4e,0x54)+' | '+' | '.join(fmt(*[b+i for i in (0,4,6,8,10,12,0x18,0x25,0x41)]) for b in (p,q))

def play(at,t,roof=False):
    def xy(a):return (word(a+6)+word(a+10),word(a+10))
    alley=word(0xa0e)==8
    x,y=xy(at)
    if word(0xa0e)==2 and 1415<x-256<1510 and word(0x4e)>1200 and y<290:return 160
    enemies=[a for a in range(0xc97,0x161b,116) if word(a)&1 and (word(a+4)==0x8048 if roof else word(a+4)>=(0x8034 if word(0xa0e)==10 else 0x8040)) and 0<word(a+65)<0x8000]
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

def actors():
 return ' '.join(f'{a:x}:'+fmt(a+4,a+37,a+65,a+0x2f,a+6).replace(' ','.') for a in range(0xc23,0x161b,116) if w(a)&1)
def report():
 return fmt(0x4e,0x1c56,0xa82,0x9c6,0x1f56,0x1e24,0xb60,0x1e65,0xb7c,0x1e81,0x996,0x1c58,0xa10,0xb16,0x1c68)+' '+actors()
h,cpu,d=map(int,sys.argv[3:6])
start(8,h,1,cpu)
phase=None
first=False
for t in range(16500):
 k1=play(p,t+d*cpu)
 k2=play(q,t+d)
 if w(0x1c56)==0x2e and 0x210<=w(0x4e)<=0x230 and t%600<55:k1=k2=129
 run(1,k1,k2)
 if w(0x1e26):continue
 state=w(0x1c5e)
 if state!=phase:
  phase=state
  print(t,hex(phase),fmt(0x1c56,0x9c6,0xb16,0x1e24,0x990,0x1f03e,0x1f0b8,0xa0),flush=True)
 a=w(0x9c6)
 if not first and phase==0xfe13 and 0xc97<=a<0x161b and w(a+4)==0x82a:
  first=True
  first_state=save()
 if w(0xa10):break
 if phase==0xfe34:
  print('Final assist',t,report(),flush=True)
  break
print('end',t,fmt(0xa10,0x1c5e,0x1c56,0x1e24,0x990,0x1f03e),flush=True)

assert phase==0xfe34 and first and w(0x1e24)
second=save()
restore(first_state)
# Reproduce an orphaned busy bit after the first helper exits.
wr(0x1c5e,0)
for i in range(540):
 run()
 if not w(0xb16):break
assert i<539
wr(0x1c5e,0xfe13)
wr(0xb16,0xffff)
print('Orphan',i,fmt(0x9c6,0xa0,0x1f0b8))
seen_second=False
for i in range(1000):
 run()
 a=w(0x9c6)
 if 0xc97<=a<0x161b and w(a+4)==0x828:seen_second=True
 if w(0xa10):break
print('Recovered',i,fmt(0x1c5e,0xa10,0x9c6,0xb16))
assert seen_second and w(0xa10)==0x4000
restore(second)
# Only controller input up to the second request and on the normal path.
# Test four failures from this in-run snapshot. Suppress the callback
# for 'missed' until the native assist has finished and deleted its slot.
s=save()
for fault in ('normal','hidden','changed','missed','stall'):
 restore(s)
 seen=False
 altered=False
 for i in range(900):
  a=w(0x9c6)
  if 0xc97<=a<0x161b and w(a+4)==0x828:
   seen=True
   if w(a+37)==4 and w(a+45)<=11 and not altered:
    if fault=='hidden':
     wr(a+24,0)
     wr(a+26,0)
    if fault=='changed':wr(a+24,0x4b0)
    if fault=='missed':wr(0x1c5e,0)
    altered=True
   if fault=='stall' and altered:wr(a+45,11)
  if fault=='missed' and altered and not w(0xb16):
   wr(0x1c5e,0xfe34)
  run(1)
  if w(0xa10):break
 print(fault,i,fmt(0x1c5e,0xa10,0x9c6,0xb16,0xb7c,0x1e24),flush=True)
 assert seen and altered and w(0xa10)==0x4000
 if fault in ('normal','hidden','changed'):assert 280<=i<=335
 if fault=='missed':assert 430<i<520
 if fault=='stall':assert 530<i<590
 for tick in range(1700):
  run(1,8 if tick%39==8 else 0)
  if w(0xa0e)==10 and w(0x1e24) and w(0xa0)>=35 and not w(0xa10):break
 assert tick<1699 and w(p+65)>0 and w(q+65)>0
 for ready in range(800):
  run()
  if w(p+37)==w(q+37)==0x28:break
 assert ready<799
 before=w(p+6)
 run(16,128,64)
 assert w(p+6)>before and w(0x1e24) and not w(0xa10)
 print('Hall',tick,fmt(0xa0e,0xb7c,0x1e81,0x990,0x1f03e),flush=True)
print('PASS',h,cpu,d)
