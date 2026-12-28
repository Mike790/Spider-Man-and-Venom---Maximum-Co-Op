"""Exercise both physical Select buttons and the two AI instances."""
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
def fmt(*a):return ' '.join('%04x'%w(i) for i in a)
def info():
 return fmt(0xa0e,0xa0,0xa82,0x1e24,0x1f3a,0x9a8,0x4e,0x54)+' | '+' | '.join(fmt(*[b+i for i in (0,4,6,8,10,12,0x18,0x25,0x41)]) for b in (p,q))

def score(slot):return sum(w(slot+2*i)*10**i for i in range(6))
for hero in (0,1):
 start(2,hero)
 run(105,128,128)
 initial=save()
 for flags in (1,2,3):
  restore(initial)
  k1,k2=(4 if flags&2 else 0),(4 if flags&1 else 0)
  assert not w(0x1e1e)
  run(1,k1,k2)
  run(124,k1,k2)
  assert w(0x1e1e)==flags
  run(250)
  scores=score(0x978),score(0x1f026)
  print('flags',flags,'scores',scores,'badges',fmt(0x18c,0x194))
  assert (scores[0]>0)==bool(flags&2) and (scores[1]>0)==bool(flags&1)
  assert w(0x18c)==(0x1062 if flags&2 else 0xe020)
  assert w(0x194)==(0x10e2 if flags&1 else 0xe020)
  key(8)
  run(20)
  a=w(0xa0)
  run(35)
  assert a==w(0xa0)
  key(8)
  run(42)
  assert w(0xa0)!=a and w(0x1e1e)==flags
  run(4,k1,k2)
  run(4)
  assert w(0x1e1e)==0 and w(0x18c)==w(0x194)==0xe020
 restore(initial)
 for a,b,flags in [(4,0,2),(4,4,3),(0,4,3),(4,0,1),(4,4,0)]:
  run(12,a,b)
  assert w(0x1e1e)==flags
 start(2,hero,0)
 run(20,4,4)
 assert not w(0x1e1e)
 start(30,hero)
 run(360)
 # Park's scripted opening uses the partner's palette. Verify both
 # the live and fade-source slots once the duo is back.
 print('Park',hero,fmt(0x1e24,0x492,0x692,0x694,0x696))
 assert w(0x1e24) and w(0x692)==0x2529
print('PASS independent CPU toggles, pause, solo and Park')
