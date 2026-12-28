"""Opening, CPU defaults and Select controls using joypad input only."""
from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1



def key(k):
 run(3,k);run(3)

cold=save()
run(340,8)
assert w(0x1e1e)==1 and w(0x1e12)==0 and w(0x1e38)==0x1000
run(5)
assert w(0x1e1e)==1 and w(0x1e12)==0 and w(0x1e38)==0
for t in (150,170,215,450,571,750,980,1250,1510):
 restore(cold)
 run(t)
 if t<1250:assert w(0x1f0d8)==0x1701
 run(1,8)
 for j in range(120):
  run()
  if w(0x1e1e)==1 and w(0x1e38)==0:break
 assert j<30 and w(0x1f0d8)==0 and w(0xa92)==0x934
 print('logo',t,j,hex(w(0x1f0d8)),hex(w(0xa92)))
setup=save()
key(8)
for i in range(1200):
 run(1,8 if i<350 and i%45==4 else 0)
 if w(0x1e24) and w(0xa0)>90:break
assert i<1199 and w(0x1e1e)==1 and w(0x194)==0x10e2 and w(0x18c)==0xe020
for left,right,mask in ((0,4,0),(4,0,2),(0,4,3),(4,0,1)):
 run(12,left,right)
 run(4)
 assert w(0x1e1e)==mask
 assert w(0x18c)==(0x1062 if mask&2 else 0xe020)
 assert w(0x194)==(0x10e2 if mask&1 else 0xe020)
 print(w(0x1e1e),hex(w(0x18c)),hex(w(0x194)))
restore(setup)
core.retro_set_controller_port_device(1,0)
key(8)
for i in range(2400):
 run(1,(8 if i%45==4 else 0) if i<350 else 128)
 if w(0x1e24) and any(w(k) for k in range(0x1f026,0x1f032,2)):break
assert i<2399 and w(0x1e1e)==1
print("CPU scored with port 2 disconnected",i)
print('PASS opening skips, CPU defaults and Select on each pad')
