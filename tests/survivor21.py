"""Last-life HUD transition with both enemy panels live. Force only the lives counter and shared inventory."""
from smoke import *
from pause_art import check_pause_art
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
run(220);run(4,8);run(60)
menu=save()
def start(stage,hero=1,duo=1):
 restore(menu)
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

h=int(sys.argv[3])
start(24,h)
wr(0xb0e,0)
wr(0xb18,4)
wr(0xa6,w(0xa6)|512)
for i in range(2500):
 run(1,lab(p,i))
 if w(0x174)==0x2220 and w(0x180)==0x22a0 and w(0x18c)==0x10e2 and w(0x1f54)==0:break
assert i<2499 and w(0x1e38)==0
def shot(name):
 run(1,snap=name if '--shots' in sys.argv else None)
shot('pair21')
s=save()
# Pause with two populated panels and an assist, then return to
# exactly this state for the independent last-life scenarios.
key(8)
run(40)
assert w(0x1f0da)==1
timers=w(0x1f44),w(0x1f4e)
assert min(timers)>0
for cpu in (1,0,1):
 if cpu!=w(0x1e1e):key(4)
 run(24)
 assert w(0x194)==(0x10e2 if cpu else 0xe020)
 assert (w(0x1f44),w(0x1f4e))==timers
 assert w(0x302)==0xa200 and w(0x304)==0x2a
 check_pause_art()
 for j in range(5):
  assert w(0x174+4*j)==0x285c+16*j and w(0x176+4*j)==0x33e0+2*j
shot('panels27-paused')
key(8)
for j in range(45):
 run(1)
 if w(0x174)==0x2220 and w(0x180)==0x22a0:break
assert j<44 and not w(0x1f0da) and w(0x304)&255==0xaa
assert [w(a) for a in (0x17a,0x17e,0x186,0x18a)]==[0x3242,0x3244,0x3226,0x3228]
v=core.retro_get_memory_data(3)
if v:
 for dest,bank,ptr in [(0x420,0xf0,w(0x1f082)),(0x520,0xf1,w(0x1f084))]:
  src=(bank&127)*32768+(ptr&32767)
  assert c.string_at(v+dest*2,128)==data[src:src+128],hex(dest)
shot('panels27-resumed')
print('PASS pause with both targets',h)
for out in (2,1):
 restore(s)
 if out==1:
  run(2,4,4)
  run(3)
  assert w(0x1e1e)==2 and w(0x18c)==0x1062
 wr(0x1f03e if out==2 else 0x990,0)
 for tick in range(10):
  run(1)
  if not w(0x1e24):break
 assert w(0x1e1c)==3-out
 assert w(0x17c) in (0xe088,0x1888)
 for j in range(240):
  run(1,lab(p,j+700) if out==2 else 0,lab(p,j+700) if out==1 else 0)
  if j==22:
   assert w(0x17c)==0x1888 and w(0x17e)==0x320a
   shot('solo21'+str(out))
  assert not w(0x304) and all(w(k)==0xe020 for k in range(0x180,0x19c,4)),(j,fmt(0x304,0x17c,0x180,0x18c,0x194))
  assert not w(0x1f54) and not w(0x1f44) and not w(0x1f4e)
 assert w(0x9a8)==2*(h if out==2 else 1-h)
 assert c.string_at(ram+0x490,32)==data[0x154632:0x154652]
 print('removed CPU',out,'survivor',3-out,'handoff frame',tick)
print('PASS survivor HUD',h)
