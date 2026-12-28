"""Assisted Street setup. Usage: combo10.py CORE ROM FIRST_HERO."""
from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1


hero=int(sys.argv[3])
def wr(a,v):c.c_uint16.from_address(ram+a).value=v
def arena():
    t=0xd7f
    for a in range(0xc97,0x161b,0x74):
        if a!=t and w(a+4)&0x8000:wr(a,0)
    for a in (p,q):wr(a+6,0x1ca)
    wr(t+6,0x1fc)
    wr(t+10,w(p+10))
    wr(t+65,100)
    return t
start(2,hero,0)
run(85,128,128)
run(76)
t=arena()
assert w(t+4)==0x80c6
s=save()
for a,b,delay in [(1,0,0),(0,1,0),(1,1,0),(1,1,4)]:
    restore(s)
    if not a:wr(p+6,0x175)
    if not b:wr(q+6,0x175)
    last=100
    result=[]
    for i in range(61):
        run(1,2*a if i%6<3 else 0,2*b if i>=delay and (i-delay)%6<3 else 0)
        if w(t+65)!=last:
            result.append((i,last-w(t+65)))
            last=w(t+65)
    print(a,b,delay,result,w(0x964),w(0x1f012))
    if a and b:
        if delay==0:
            assert result==[(3,10),(15,5),(25,4),(33,6),(43,10)]
        else:
            assert sum(d for _,d in result)==35 and len(result)==7
    else:
        venom=hero if a else 1-hero
        assert result==([(3,6),(15,3),(33,6),(43,10)] if venom else [(3,4),(15,2),(25,4),(49,8)])
        assert [w(0x964),w(0x1f012)]==[10*a,10*b]

# Exercise both native thresholds independently and together.
for l,r in [(20,21),(24,20),(21,24),(24,21)]:
    restore(s)
    wr(0x964,l)
    wr(0x1f012,r)
    visible=[True,True]
    for i in range(18):
        run()
        for k,(charge,mask,at) in enumerate(((l,0x19f3,0x11e),(r,0x1f0a6,0x156))):
            if charge>=21 and w(0xa0)%(2 if charge>=24 else 4)==0:
                visible[k]=not visible[k]
            assert w(mask)==(65535 if visible[k] else 0)
            assert all(w(at+4*j)==(0x3202 if visible[k] else 0x3212) for j in range(6))
    wr(0x964,0)
    wr(0x1f012,0)
    run(2)
    assert w(0x11e)==w(0x156)==0x3202
    print('Flash thresholds',l,r,'OK')

# Use a stock enemy with its shadow enabled. Freeze AI while inspecting OAM.
restore(s)
wr(t,w(t)|0x80)
wr(t+2,w(t+2)&32767)
wr(t+67,96)
run(6)
def tile(j):
    return c.string_at(core.retro_get_memory_data(3)+32*j,32)
def shadow():
    assert tile(3)+tile(19)==data[0x7885a:0x7889a]
    assert any([w(j+2),w(j+6),w(j+10)]==[0x2003,0x2013,0x6003] and
               w(j)+8==w(j+4)==w(j+8)-8 for j in range(0x19c,0x2f4,4))
shadow()
run(3,8)
run(30)
run(3,8)
run(25)
shadow()
for a in (0x990,0x1f03e):
    restore(s)
    wr(a,0)
    run(16)
    assert not w(0x1e24) and not w(0x1f3e)
    assert w(0x9a8)==2*(1-hero if a==0x990 else hero)
    assert tile(4)+tile(5)+tile(20)+tile(21)==data[0x7885a:0x788da]
    pal=0x154772+16*w(0x9a8)
    assert c.string_at(ram+0x450,32)==c.string_at(ram+0x650,32)==data[pal:pal+32]
print('PASS strikes, power, shadow and survivor',hero)
