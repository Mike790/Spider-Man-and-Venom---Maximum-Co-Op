"""Snes9x menu, CPU ownership, pause, forced handoffs and traversal."""
from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1

def wr(a,v):c.c_uint16.from_address(ram+a).value=v
def key(k):
    run(3,k)
    run(3)
def finish():
    run(3,8)
    run(15)
    for i in range(400):run(1,8 if i%24==5 else 0)
    run(435)

hero=int(sys.argv[3])
run(1510)
run(4,8)
run(60)
if hero:key(128)
menu=save()
for which in ('pad','cpu','solo','original'):
    restore(menu)
    key(2)
    assert w(0x1e34)==1
    if which=='pad':key(2)
    if which=='solo':key(16)
    if which=='original':key(32)
    if which=='cpu':
        key(512)
        key(32)
        key(32)
        key(128)
        key(16)
        key(16)
        run(1,snap='cpu-menu'+str(hero))
    finish()
    print('menu',hero,which,w(0x1e1e),w(0x1e24),w(0x1e38),w(0x9a8))
    assert w(0x1e1e)==(which=='cpu')
    assert w(0x1e24)==(which in ('pad','cpu'))
    assert w(0x1e38)==(which=='cpu')
    if which=='pad':
        before=w(q+6)
        run(12,128,64)
        assert w(q+6)<before
    if which=='cpu':
        assert w(0x1e1a)==1 and w(0x9a8)==hero*2
        initial=save()

def score(base):return sum(w(base+2*i)*10**i for i in range(6))
for pad2 in (0,64|2):
    restore(initial)
    run(85,128,pad2)
    run(370,0,pad2,'autoplay'+str(hero))
    result=score(0x978),score(0x1f026),w(q+6),w(q+10),w(q+37)
    print('autonomous',pad2,result)
    assert not result[0] and result[1]>0
    if not pad2:baseline=result
    else:assert result==baseline

key(8)
run(26)
paused=w(0xa0),w(0x1f0a8)
run(40,128,64)
assert paused==(w(0xa0),w(0x1f0a8))
key(8)
run(60)
assert w(0xa0)!=paused[0]

for out in (0x990,0x1f03e):
    restore(initial)
    wr(0x1e38,0)
    wr(out,0)
    run(18)
    assert w(0x1e24)==0 and w(0x1e1c)==(2 if out==0x990 else 1)
    before=w(p+6)
    run(15,128,64)
    print('handoff',w(0x1e1c),before,w(p+6))
    assert w(p+6)>before

restore(initial)
wr(0xa8c,4)
wr(0xa10,0x4000)
for t in range(2000):
    run(1,8 if t%39==8 else 0)
    if w(0xa0e)==4 and not w(0xa10) and w(0x1e24) and w(p+37)==40 and w(q+37)==40:break
else:raise AssertionError('Climb entry')
assert w(0x1e1e)==1
run(8)
run(20,17)
run(158,144)
print('grip',hex(w(p+37)),hex(w(q+37)),hex(w(p+8)),hex(w(q+8)))
assert w(p+37)==w(q+37)==0xf0
run(42,640)
assert w(p+0x6e) and w(q+0x6e) and w(p+0x6e)!=w(q+0x6e)
print('PASS CPU',hero)
