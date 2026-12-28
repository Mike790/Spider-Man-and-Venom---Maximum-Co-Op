"""Exercise partner strikes during holds using both controllers."""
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

def grab(at,t):
  tg=[a for a,k in obj() if w(a+65)<0x8000 and not w(a+39)&0x4000]
  if not tg:return 128
  x,y=w(at+6),w(at+10)
  a=min(tg,key=lambda a:abs(x-w(a+6))+2*abs(y-w(a+10)))
  dx=w(a+6)-x;dy=w(a+10)-y
  return (128 if dx>=0 else 64)|(0 if abs(dy)<3 else 16 if dy<0 else 32)|(2 if t%6<3 and t%210<55 else 0)


hero=int(sys.argv[3])
for st in (2,28):
 start(st,hero)
 prev=[0xffff]*2
 found=set()
 for t in range(6000):
  if w(0xa10):break
  if not w(0x1e26):
   for j,ref in enumerate((0x94,0x1f058)):
    act=w(ref)
    target=w(ref+2)
    held=act==p
    linked=target if held else act
    if linked>=0x161b or linked<0xc97:prev[j]=0xffff;continue
    if linked==prev[j] or (j,held) in found:continue
    prev[j]=linked
    s=save()
    hp=w(linked+65)
    for i in range(64):
     k=2 if i%6<3 else 0
     run(1,k if j else 0,0 if j else k)
     if w(0x1e26):continue
     if w(ref)==0xffff or w(linked+65)<hp:
      if w(linked+65)<hp:
       print('hit',st,t,j,held,i,hex(w(linked+4)),hp,w(linked+65),fmt(0x1f0d2,0x1f0d4,ref,ref+2,linked+39,0x1f40,0x1f4a))
       run(3)
       print('after',fmt(ref,ref+2,p+37,q+37,linked+39),flush=True)
       assert w(ref)==w(ref+2)==0xffff
       assert w((p,q)[j]+37)==(0x140 if held else 0xb8)
       found.add((j,held))
      break
    restore(s)
  run(1,grab(p,t),grab(q,t))
 print(st,found)
 if st==2:assert {(0,True),(1,True)}<=found
 if st==28 and not hero:assert (1,False) in found
print("PASS cross-player hits",hero)
