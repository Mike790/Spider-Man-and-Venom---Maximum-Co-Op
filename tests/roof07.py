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
if len(sys.argv)>4 and '--delay' not in sys.argv:
    n=int(sys.argv[4],16)
    assert n in (6,0x26)
    stage(n,hero)
    run(170,128,128)
    s=save()
    count=0
    for a in actors():
        restore(s)
        if not (0x8034<=w(a+4)<0x807a or 0x8084<=w(a+4)<0x816c):continue
        before=w(0x1c68)
        wr(a+8,w(0xa76))
        for t in range(320):
            run()
            if not w(a)&1:break
        print('Fall',hex(n),hex(w(a+4)),t,before,w(0x1c68))
        assert not w(a)&1 and w(0x1c68)<before
        count+=1
    assert count
    sys.exit(0)
stage(28,hero)
entry=save()
for a in (p,q):
    for x,move in [(0x143,128),(0x288,64)]:
        restore(entry)
        wr(a+6,x)
        wr(a+8,0x190)
        wr(0x4e,max(0x100,x-0x40))
        run(28,move if a==p else 0,move if a==q else 0)
        print('edge',hex(a),hex(x),info(a))
        assert 0x15a<w(a+6)<0x272
restore(entry)
for t in range(600):
    run()
    bosses={w(a+4):a for a in actors() if 0x8034<=w(a+4)<0x807a}
    if 0x804e in bosses and 0x805c in bosses and all(w(a+8)==0x190 for a in bosses.values()):break
else:raise AssertionError('Both bosses must reach the rooftop')
print('Both landed',t,*(info(a) for a in bosses.values()))
s=save()
for x in (0x12c,0x29c):
    restore(s)
    a=bosses[0x804e]
    wr(a+6,x)
    wr(a+8,0x18f)
    wr(a+0xc,0xfffc if x<0x200 else 4)
    run(5)
    print('guard',hex(x),info(a))
    assert 0x154<=w(a+6)<=0x278 and w(a+8)<=0x190 and w(a+65)
for kind,a in bosses.items():
    restore(s)
    wr(a+8,0x280)
    run(6)
    print('fall',hex(kind),info(a))
    assert w(a+65)==0 or not w(a)&1
    for t in range(350):
        run()
        if not w(a)&1 or w(a+4)!=kind:break
    else:raise AssertionError('Defeated boss never released')
    print('Released',t,hex(w(0x1c68)))
    assert w(0x1c68)<2
restore(entry)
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

seen=set()
latches=set()
missed=0
for t in range(7000):
    if w(0xa10) or w(0xa0e)!=28:break
    tick=w(0xa0)
    live=[a for a in actors() if 0x8034<=w(a+4)<0x807a]
    for a in live:
        assert w(a+8)<0x1b0 or w(a+8)>=0x8000 or not w(a+65) or w(a+0x43)<0x8000
        if w(a+4)==0x8072 and w(a+0x29)==0xfc09 and w(a+65):
            owner=w(0x1d000+a)
            at=p if owner==1 else q
            assert owner in (1,2) and w(a+10)==w(at+10) and w(a+8)<=w(at+8)
            latches.add(owner)
        if w(a+4) not in seen:
            print('Encounter',t,info(a))
            seen.add(w(a+4))
    run(1,play(p,t),play(q,t+(int(sys.argv[-1]) if '--delay' in sys.argv else 2+hero)))
    missed+=tick==w(0xa0)
print('Carrion ports',sorted(latches),'unchanged ticks',missed)
assert hero+1 in latches
print('Exit',t,hex(w(0xa10)),hex(w(0xa0e)),w(0x990),w(0x1f03e),flush=True)
assert {0x805c,0x804e,0x803c,0x8072,0x8068}<=seen and w(0xa10)==0x4000
assert w(0x990) and w(0x1f03e)
print('PASS Rooftop 2',hero)
