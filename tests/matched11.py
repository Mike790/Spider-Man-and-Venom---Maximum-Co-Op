"""Compare a cold-boot CPU Street run with a pad replay from the same position."""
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
def pad(v):return sum(1<<k for k in range(12) if v&(0x8000>>k))
hero,mode=map(int,sys.argv[3:5])
start(2,hero,mode,cpu=True)
assert w(0x1e1e)==1
initial=save()
def play(at,t,roof=False):
    def xy(a):return (word(a+6)+word(a+10),word(a+10))
    alley=word(0xa0e)==8
    x,y=xy(at)
    if word(0xa0e)==2 and 1415<x-256<1510 and word(0x4e)>1200 and y<290:return 160
    enemies=[a for a in range(0xc97,0x161b,116) if word(a)&1 and (word(a+4)==0x8048 if roof else word(a+4)>=(0x8034 if word(0xa0e)==10 else 0x8040)) and 0<word(a+65)<0x8000]
    if not enemies:return 64 if (word(0xa0e)==2 or (alley and t<7000)) and word(0x1c56)==0x45 else 128
    def distance(a):
        u,v=xy(a)
        return abs(u-x)+abs(v-y)*2
    target=min(enemies,key=distance)
    u,v=xy(target);dx=u-x;dy=v-y;ad=abs(dx)
    turn=bool(word(at)&0x4000)!=(dx<0)
    key=(64 if dx<0 else 128) if ad>(40 if roof else 45) or turn else 0
    if abs(dy)>6:key|=32 if dy>0 else 16
    if ad<(67 if roof else 53) and abs(dy)<(20 if roof else 16) and t%6<3:key|=2
    return key

def state():
    return (w(0xa0),w(0x4e),w(p+6),w(p+10),w(p+37),w(q+6),w(q+10),w(q+37),w(0x990),w(0x1f03e))
keys=[]
states=[]
for cpu in (1,0):
    restore(initial)
    if not cpu:
        wr(0x1e1e,0)
        wr(0x1e20,w(0x1f0a8))
    begin=w(0xa0)
    worst=lost=match=0
    for i in range(4800):
        a,b=(play(p,i),0) if cpu else keys[i]
        old=w(0xa0)
        run(1,a,b)
        if cpu:
            keys.append((a,pad(w(0x1f0a8))))
            states.append(state())
        if state()==states[i]:match+=1
        lost=lost+1 if w(0xa0)==old else 0
        worst=max(worst,lost)
        assert worst<=12 and w(0x1e24) and w(0xa0e)==2
    print(hero,mode,'CPU' if cpu else 'PAD',i+1,(w(0xa0)-begin)&65535,'matched',match,'longest hold',worst,'end',state())
