"""Assisted stage entry and boundary injections, then input-only combat from entry."""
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
slots=range(0xc97,0x161b,116)
def actors():return [a for a in slots if w(a)&1]
def info(a):return f'{a:x}:'+','.join(f'{w(a+k):x}' for k in [4,6,8,10,0x25,0x27,0x41])
def stage(n=28,h=0):
 start(2,h,0)
 wr(0xa8c,n);wr(0xa10,0x4000)
 for i in range(2500):
    run(1,8 if i%39==8 else 0)
    if w(0xa0e)==n and w(0xa10)==0 and w(0x1e24) and w(p)&1:break
 else:raise AssertionError(hex(w(0xa0e)))
 run(80)

hero=int(sys.argv[3])
stage(28,hero)
def kphase(t):return t%54
def play(at,t):
    def xy(a):return (word(a+6)+word(a+10),word(a+10))
    x,y=xy(at)
    enemies=[a for a in range(0xc97,0x161b,116) if word(a)&1 and 0x8034<=word(a+4)<0x807a and 0<word(a+65)<0x8000]
    if not enemies:return 128
    def distance(a):
        u,v=xy(a)
        return abs(u-x)+abs(v-y)*2
    target=min(enemies,key=distance)
    u,v=xy(target);dx=u-x;dy=v-y;ad=abs(dx)
    turn=bool(word(at)&0x4000)!=(dx<0)
    key=(64 if dx<0 else 128) if ad>45 or turn else 0
    if abs(dy)>6:key|=32 if dy>0 else 16
    if ad<53 and abs(dy)<16 and t%6<3:key|=2
    if word(target+4)==0x8072 and ad<65:
        if kphase(t)<5:key|=1
        if 10<kphase(t)<32 and t%6<3:key|=2
    return key

for t in range(4500):
    run(1,play(p,t),play(q,t+3))
    for at,ref in [(p,0x94),(q,0x1f058)]:
        a=w(ref)
        if w(at+37)==0x180 and a in slots and w(a)&1 and w(a+4)==0x804e:
            print('grab',t,hex(at),info(a),hex(w(ref+2)))
            assert w(ref+2)==p
            state=save()
            for remove in (False,True):
                restore(state)
                if remove:wr(a,0)
                else:wr(a+8,0x280)
                before=(w(0x990),w(0x1f03e))
                for i in range(60):
                    key=2 if i%6<3 else 0
                    run(1,key,key)
                    if w(at+37)==0x68:break
                print("removed" if remove else "fell",i,info(at),hex(w(ref)),hex(w(ref+2)))
                assert w(ref)==w(ref+2)==0xffff
                assert w(at+8)<=0x190 and w(at+37)==0x68
                assert before==(w(0x990),w(0x1f03e))
            print("PASS recovery on port",1 if at==p else 2)
            sys.exit()
raise AssertionError("No grab")
