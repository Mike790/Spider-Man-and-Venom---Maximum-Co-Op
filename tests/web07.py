"""Cold boot. Only joypad inputs, including pause while a shot is attached."""
from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1

slots=range(0xc97,0x161b,116)
hero=int(sys.argv[3])
start(2,hero,0)
run(85,128,128)
run(76)
s=save()
v=core.retro_get_memory_data(3)
def sheet(at):
    return c.string_at(v+at*2,128)+c.string_at(v+at*2+512,128)
def shots():
    return [a for a in slots if w(a)&1 and w(a+4) in (0x806,0x808)]
for mask,delay in [(1,0),(2,0),(3,0),(3,12),(3,-12)]:
    restore(s)
    seen=set()
    for t in range(32):
        run(1,256 if mask&1 and 0<=t+min(delay,0)<3 else 0,
              256 if mask&2 and 0<=t-max(delay,0)<3 else 0)
        seen.update(w(a+4) for a in shots())
    print('Hero',hero,'mask',mask,'delay',delay,'types',sorted(map(hex,seen)),
          'remaining',list(map(hex,shots())),flush=True)
    if mask==3:assert seen=={0x806,0x808}
    assert len(shots())==1
    a=shots()[0]
    target=w(a+0x49)
    assert target in slots and w(target+0x4b)==a
    addr=w(a+0x1f)
    assert addr in (0x2a0,0x1ec0)
    before=sheet(addr)
    assert any(before)
    run(3,8)
    run(30)
    tick=w(0xa0)
    run(8)
    assert w(0xa0)==tick
    run(3,8)
    run(36)
    assert w(0xa0)!=tick and shots()==[a] and sheet(addr)==before
    run(180)
    assert not shots() and w(0x99c)==w(0x1f04a)==0xffff
print('PASS web replacement, pause and release')
restore(s)
run(3,256,256)
run(20)
a=shots()[0]
enemy=w(a+0x49)
for t in range(1800):
    def attack(hero,t):
        dx=w(enemy+6)+w(enemy+10)-w(hero+6)-w(hero+10)
        dy=w(enemy+10)-w(hero+10)
        key=(64 if dx<0 else 128) if abs(dx)>45 or bool(w(hero)&0x4000)!=(dx<0) else 0
        if abs(dy)>6:key|=32 if dy>0 else 16
        if abs(dx)<53 and abs(dy)<16 and t%6<3:key|=2
        return key
    run(1,attack(p,t),attack(q,t+2))
    if not w(enemy+65) or not w(enemy)&1:break
else:raise AssertionError('Target survived')
print('KO',t,hex(enemy))
run(120)
assert not shots()
run(3,8)
run(36)
tick=w(0xa0)
run(3,8)
run(45)
assert w(0xa0)!=tick and not shots()
print('PASS no floating web after KO and resume')
