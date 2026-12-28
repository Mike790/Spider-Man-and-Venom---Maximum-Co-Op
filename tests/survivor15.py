"""Last-life knockout tests using assisted stock and HP setup."""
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
hero,cpu=map(int,sys.argv[3:])
for st in (50,52):
 start(st,hero,1,cpu)
 run(1900 if st==50 else 170)
 battle=save()
 for port in (0,1):
  restore(battle)
  a=(p,q)[port]
  wr((0x990,0x1f03e)[port],1)
  wr(a+65,1)
  for i in range(3500):
   k=(128 if i<90 else 0)|(2048 if i%31==0 else 0)
   run(1,k,k)
   if w(0x1e1c) or w(0xa10):break
  print(st,port,i,fmt(0x1e1c,0x990,0x1f03e,0x992,0xb28,0x9a8,0xa82,0x1e24,0xa10))
  assert w(0x1e1c)==2-port
  run(80)
  assert not w(0xa10) and not w(0xb28) and not w(0x992) and not w(0x1e24) and not w(0xa82)&32
  assert w(0x9a8)==(hero if port else 1-hero)*2
print("PASS last life",hero,cpu)
