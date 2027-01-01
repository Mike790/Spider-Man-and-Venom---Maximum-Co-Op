"""Lab route and gun scene. CORE ROM VENOM_FIRST CPU ALL_STAGES [--direct [--near-ko]]."""
import sys
from smoke import run, word as w

p, q = 0x0b3b, 0x1e40
hero, cpu, mode = map(int, sys.argv[3:6])
assert all(v in (0, 1) for v in (hero, cpu, mode))

def key(k):
    run(3, k)
    run(3)

def x(actor):
    return w(actor+6) + w(actor+10) - 256

def fight(at, t, lab):
    # Same target and attack rules as the campaign21 driver.
    targets = [a for a in range(0xc97, 0x161b, 116)
               if w(a)&1 and 0x8034 <= w(a+4) < 0x816c
               and not 0x807a <= w(a+4) < 0x8084
               and w(a+65) < 0x8000 and not (w(a+2)|w(a+39))&0x4000]
    if not targets:
        return (64 if lab else 128) | (t%180 < (6 if lab else 4))
    def dist(a):
        return abs(x(a)-x(at)) + 2*abs(w(a+10)-w(at+10))
    target = min(targets, key=dist)
    dx, dy = x(target)-x(at), w(target+10)-w(at+10)
    k = 0
    if abs(dx)>42 or bool(w(at)&0x4000) != (dx<0):
        k = 128 if dx>0 else 64
    if abs(dy)>6:
        k |= 16 if dy<0 else 32
    if lab and abs(dx)>115 and t%120<12:
        k |= 1
    if abs(dx)<65 and abs(dy)<20 and t%6<3:
        k |= 2
    if (abs(w(at+8)-w(target+8))>36 or t%400<4) and t%90<5:
        k |= 1
    return k

def skip(i):
    run(1, 8 if i%47 == 4 else 0)

run(220)
key(8)
run(60)
if hero:
    key(128)
if mode:
    key(512)
for _ in range(12):
    key(2048)
key(8)
for i in range(1600):
    run(1, 8 if i<330 and i%39==8 else 0)
    if w(0xa0)>=12 and w(p)&1:
        break
assert w(0xa0e)==0x1a and w(0x1e24)
if not cpu:
    run(1, 0, 4)
if '--direct' not in sys.argv:
    run(33)
    assert w(0x1e1e)==cpu
    jump = 65 if hero else 77
    for i in range(160):
        k = 0 if 6<=i<10 else 64
        if jump<=i<jump+10:
            k |= 1
        run(1, k, 0 if cpu else k)
        if i==30:
            initial = w(0x4e)
        if i==60:
            assert initial-w(0x4e)==120
        if w(0xa10):
            break
    assert w(0xa0e)==0x36 and w(0xa96)==0x1a and not w(0x1f32)
    screen = [x(a)-w(0x4e) for a in (p,q)]
    assert all(32<=v<=224 for v in screen), screen
    print('Lab entry', hero, cpu, mode, 'camera step 4, screen X', screen)
    cleared = False
    for t in range(4200):
        if w(0xa0e)==0x36:
            if w(0xa10)==0x4000:
                cleared = True
            if not w(0xa10) and w(0x1e24):
                run(1, fight(p,t,False), 0 if cpu else fight(q,t+2,False))
                continue
        elif w(0xa0e)==0x1a and w(0x1e24):
            break
        skip(t)
    assert cleared and w(0xa0e)==0x1a and w(0x1e24)
    run(20)
    assert x(p)==w(0xa9c) and x(q)-x(p)==40
    assert w(p+8)==w(q+8) and w(p+10)==w(q+10)
    run(115, snap='lab22-return' if '--shot' in sys.argv else None)
    assert all(32<=x(a)-w(0x4e)<=224 for a in (p,q))
    assert w(0x1e1e)==cpu and w(p+4)==0x2000+2*hero and w(q+4)==0x2002-2*hero
    assert not mode or w(0x1f30)&1
    print('Lab return', t, 'world X', x(p), x(q), 'CPU', w(0x1e1e))
    if hero and not cpu:
        # Let Spider-Man take point before the robot fight. This also
        # checks that an independent second controller works on return.
        run(90, 0, 64)
        assert x(q) < x(p)
parked = 0
colors = [set(), set()]
near_ko = '--near-ko' in sys.argv
if near_ko:
    assert '--direct' in sys.argv and cpu and not hero
    from smoke import c, ram
    def seed(addr, value):
        c.c_uint16.from_address(ram+addr).value = value
for t in range(8500):
    if near_ko and t == 3500:
        # Snes9x stress case. Let the next crusher blow KO Venom,
        # with one respawn left. Leave Muzzoid and P1 untouched.
        assert w(0xd0f)==0x816a and w(0xd4c)==15
        seed(q+65, 1)
        seed(0x1f03e, 2)
    if near_ko and t in (3610,3705,3712):
        assert (w(q+65),w(0xd4c)) == {3610:(0,3),3705:(48,1),3712:(48,0)}[t]
    if w(0x1f3a) and w(0xa82)&32:
        parked += 1
        if parked>2:
            assert all(w(k)>>8>=224 for k in range(0xfc,0x19c,4)), t
            assert not w(0x304) and not w(0x1f54)
    elif w(0x1e24):
        for j,o in enumerate((0x174,0x180)):
            if w(o)>>8!=34 or w(0x1f42+10*j)!=0x16a or w(0x1f54)&(5<<j):
                continue
            hp = w(0x1f46+10*j)
            if hp==0xffff:
                continue
            green = w(0x1f084+6*j)==0xa000+33*128
            assert green==(hp>=48), (t,j,hp,green)
            colors[j].add('green' if green else 'red')
    shot = None
    if '--shot' in sys.argv:
        if parked==300:
            shot = 'lab23-scene'
        elif not parked and t==2600:
            shot = 'lab23-fight'
    if w(0xa10) or w(0xa0e)!=0x1a:
        break
    run(1, fight(p,t,True), 0 if cpu else fight(q,t+2,True),snap=shot)
assert w(0xa10)==0x4000 and w(0xa0e)==0x1a
assert parked>300, parked
if '--direct' in sys.argv and not hero and cpu:
    assert all(s=={'red','green'} for s in colors)
print('Gun scene displays',parked,'Muzzoid bars',colors)
for i in range(1500):
    assert w(0xa0e)!=0x36
    if w(0xa0e)==0x1c and w(0x1e24) and not w(0xa10):
        break
    skip(i)
assert w(0xa0e)==0x1c and w(0x1e24)
print('PASS Rooftop 2 after', t, 'Lab displays')
