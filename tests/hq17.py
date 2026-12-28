"""Seed assist inventory during the HQ script. P1 input only through the clear."""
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
run(220);run(4,8);run(60)
menu=save()
def start(stage,hero=1,duo=1):
 restore(menu)
 if not duo:key(16)
 if hero:key(128)
 key(32);key(32);key(128);key(16);key(16)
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

h,n=map(int,sys.argv[3:])
start(24,h)
wr(0xb0e,n);wr(0xb18+n,4);wr(0xa6,w(0xa6)|512)
def buf(addr):return c.string_at(ram+addr,32)
def src(ptr,size=32):return data[((ptr>>1)&0x3f8000)+(ptr&32767):((ptr>>1)&0x3f8000)+(ptr&32767)+size]
def namebase(n):return int.from_bytes(src(0x80f4d5+3*(n+2*h if n==16 else n)//2)[:3],'little')
v=core.retro_get_memory_data(3)
def matches(addr,bank,ptr,size,offset=0):
 return c.string_at(v+addr*2,size)==src((bank<<16|w(ptr))+offset,size)
from collections import Counter
tally=Counter()
expected=src(namebase(n))
panels=[set(),set()]
checks=0
parked=False
for i in range(6500):
 run(1,lab(p,i))
 if w(0xa10):break
 if w(0x1f3a):parked=True
 if not parked or not w(0x1e24) or w(0x1e26) or w(0x1f3a) or w(0xa6)&512 or w(0xaca)&16:continue
 if not w(0x1f56):continue
 pal=w(0x1f56)
 assert w(0x1e1e)==1
 assert buf(0x650+32*2)==src(0xaac792-32*h)
 assert buf(0x650)==src(0xaac772+32*h)
 assert buf(0x650+(pal>>4))==expected,(i,h,n,hex(pal))
 assert (w(0x16e)&0xe00)==pal,(i,hex(w(0x16e)),hex(pal))
 checks+=1
 for j,(o,face,name) in enumerate([(0x174,0x400,0x420),(0x180,0x200,0x260)]):
  if (w(o)&0xff00)!=0x2200 or w(0x1f54)&(5<<j):continue
  ptr=0x1f080+j*6
  tests=[matches(face,0xaa,ptr,64),matches(face+256,0xaa,ptr,64,64),matches(name,0xf0,ptr+2,128),matches(name+256,0xf1,ptr+4,128)]
  assert all(tests),(i,j,tests)
  # RecordHit can run ahead of OAM during a long frame. In that
  # interval the old portrait and its palette are still on screen.
  if w(0x1f46+10*j)==0xffff:continue
  a=w(0x1f40+10*j)
  attr=w(a+100) if w(a)&64 else w(a)
  assert w(o+2)&0xe00==attr&0xe00,(i,hex(attr),hex(w(o+2)))
  assert w(o+6)&0xe00==w(o+10)&0xe00==0x200
  panels[j].add(w(0x1f42+j*10))
  tally[j]+=1
assert checks>2000 and w(0xa10)==0x4000 and min(map(len,panels))>=3,(checks,i,panels)
print('PASS HQ',h,n,checks,'assist checks',tally,'portrait and bar checks',panels)
