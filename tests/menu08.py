"""Menu selection, assisted 1 HP KOs and original campaign choice tests."""
from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1
run(1510);run(4,8);run(60,snap='title8')
s=save()
def key(k,name=None):
 run(3,k);run(3,snap=name)
def go():
 key(8)
 run(12)
 for i in range(400):run(1,8 if i%24==5 else 0)
 run(435)
def wr(a,v):c.c_uint16.from_address(ram+a).value=v
original=None
for cursor in (0,1,2):
 for unlimited in (0,1):
  restore(s)
  key(128)
  if cursor==2:key(512)
  if unlimited:
   key(32);key(32);key(128,'unlim8')
   for i in range(3-cursor):key(16)
  elif cursor!=1:key(16 if not cursor else 32)
  run(1,snap=f'menu{cursor}{unlimited}')
  go()
  print(cursor,unlimited,hex(w(0x1e12)),w(0x1e38),w(0x1e24),w(0x9a8),w(0x1e1a),hex(w(p+4)),w(0x990))
  assert w(0x1e38)==unlimited and w(0x1e24)==(cursor==1)
  assert w(0x1e1a)==0 and w(p+4)==(0x2000 if cursor==2 else 0x2002)
  if cursor==2 and not unlimited:original=save()
  wr(p+65,1)
  if cursor==1:wr(q+65,1)
  run(90,128,128)
  for t in range(1800):
   run()
   if w(p+65)>1 and (cursor!=1 or w(q+65)>1):break
  print(t,w(0x990),w(0x1f03e),w(p+65),w(q+65),w(0x1e38))

  assert t<1799 and w(0x990)==2+unlimited
  if cursor==1:assert w(0x1f03e)==2+unlimited
def u(a,n=2):
 i=((a>>16)&127)*32768+(a&32767)
 return int.from_bytes(data[i:i+n],'little')
for stage in (10,18,32):
 for direction in (0,64):
    restore(original)
    wr(0xa0e,stage)
    ptr=u(0x84c196+stage//2*3,3)
    wr(0xa8c,u(ptr+30));wr(0xa12,u(0x84c27d+stage))
    wr(0xa10,0x4000)
    for i in range(3000):
        held=direction if w(0x1ccc)==0 and w(0x1cce)==512 and w(0x1cf6)==0 else 0
        run(1,(8 if i%39==8 else 0)|held)
        if w(0xa10)==0 and w(p)&1 and i>100 and w(0xa0e)<0x42:
            run(80,snap=f'choice{stage}-{direction}')
            print(stage,direction,i,*[hex(w(a)) for a in (0xa0e,0xa8c,0x1e18,0x1e16,0x9a8,p+4,0x1e24,0x1e38)])
            assert w(0xa0e)=={10:(12,16),18:(20,20),32:(34,38)}[stage][bool(direction)]
            if stage==32 and direction:
                # Two prerecorded Spider-Man scenes precede the Venom stage.
                for t in range(3000):
                    run(1,8 if t%120%39==8 else 0)
                    if w(0xa0e)==0x30 and w(p)&1 and w(p+4)==0x2002:break
                else:raise AssertionError('Venom did not return')
            assert w(p+4)==(0x2002 if direction else 0x2000)
            break
    else:raise AssertionError('Choice timed out')

print('PASS menu, life debits and story choices')
