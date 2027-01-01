"""Physical pause commands and repeated returns to setup without loading states."""
from smoke import *
from pause_art import check_pause_art
w=word
p,q=0xb3b,0x1e40
def key(k):
 run(3,k);run(3)


def pads(a,b=0):
 run(7,a,b)
 run(5)
def pause():
 key(8)
 run(48)
 assert w(0x1f0da)==1
 if w(0x1e24):check_pause_art()
 t=w(0xa0)
 run(3)
 assert w(0xa0)==t
def resume():
 t=w(0xa0)
 key(8)
 run(55)
 assert not w(0x1f0da) and w(0xa0)!=t
def play():
 key(8)
 for i in range(940):run(1,8 if i<350 and i%47==4 else 0)
 assert w(0xa0e)==2 and w(0xa0)>40
def reset():
 # No partial chord or second-controller shortcut.
 for a,b in [(3072,0),(1026,0),(2050,0),(0,3074)]:
  pads(a,b)
  assert w(0x1f0da)==1
 pads(3074)
 run(170)
 assert (w(0x1f0da),w(0x1e12),w(0x1e24),w(0x1e1e),w(0xa92))==(0,0,0,1,0x934)
 print('Menu ready after reset',flush=True)

run(220);key(8);run(60)
for hero in range(2):
 if hero:key(128)
 play()
 assert w(0x9a8)==2*hero and w(0x1e1e)==1 and w(0x18c)==0x10e2
 pads(3074)
 assert w(0x1e24) and not w(0x1f0da)
 if hero:pads(4)
 initial=1+hero*2
 assert w(0x1e1e)==initial
 pause()
 for mode in [initial^1,initial,initial^1]:
  run(21,4)
  assert w(0x1e1e)==mode and w(0x194)==(0x10e2 if mode&1 else 0xe020)
  assert w(0x18c)==(0x1062 if mode&2 else 0xe020)
  run(5)
 resume()
 assert w(0x1e1e)==initial^1
 pads(0,4)
 assert w(0x1e1e)==initial
 pause()
 pads(0,4)
 assert w(0x1e1e)==initial^1
 reset()
for mode in (16,32):
 key(mode)
 play()
 assert not w(0x1e24)
 pause()
 pads(4)
 assert not w(0x1e1e)
 reset()
core.retro_set_controller_port_device(1,0)
play()
pause()
pads(4)
resume()
assert w(0x1e1e)==0
pause()
pads(4)
resume()
assert w(0x1e1e)==1
print('PASS pause commands, both orders, solo, original, port 2 disconnected')
