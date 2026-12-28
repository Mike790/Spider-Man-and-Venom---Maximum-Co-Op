"""Solo swap and restart modes. Inject stage-clear only to repeat the ending."""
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
 if cpu:key(2)
 for _ in range(ids.index(stage)):key(2048)
 key(8)
 for i in range(1200):
  run(1,8 if i<330 and i%39==8 else 0)
  if w(0xa0)>=12 and w(p)&1:break
def fmt(*a):return ' '.join('%04x'%w(i) for i in a)
def info():
 return fmt(0xa0e,0xa0,0xa82,0x1e24,0x1f3a,0x9a8,0x4e,0x54)+' | '+' | '.join(fmt(*[b+i for i in (0,4,6,8,10,12,0x18,0x25,0x41)]) for b in (p,q))
for h in (0,1):
 start(50,h,0)
 run(1885)
 print('solo',h,fmt(0xa82,0x992,0xb28,0xb0e,0x9a8))
 run(5,2048)
 print('swap',fmt(0xa82,0x992,0xb28,0xb0e,0x9a8))
 assert w(0xa82)&32
start(52,0,1)
run(140)
wr(0xa10,0x4000)
for i in range(1200):
 run(1,8 if i%60==5 else 0)
 if not w(0x1e12) and w(0x1e1e)==1 and not w(0x1e38):break
else:raise AssertionError('menu timeout')
run(40)
again=save()
for mode in (0,1,2):
 restore(again)
 if mode==0:key(16)
 if mode==2:key(32)
 else:key(128)
 key(8)
 for i in range(1250):
  run(1,8 if i<330 and i%39==8 else 0)
  if w(0xa0)>=12 and w(p)&1 and w(0xa0e)==2 and not w(0xa10):break
 run(40)
 print('mode',mode,info(),fmt(0x1e12,0x1e14,0x990,0x978,0x97a,0x1f026,0x1f028))
 assert w(0xa0e)==2 and w(0x1e24)==int(mode==1) and w(0x9a8)==(0 if mode==2 else 2)
 assert w(0x990)==3 and not any(w(a) for a in (0x978,0x97a,0x1f026,0x1f028))
print("PASS solo and replay")
