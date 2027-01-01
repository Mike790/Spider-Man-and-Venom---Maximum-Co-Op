"""Check settled scroll deltas through the native filter. CORE ROM."""
from alley06 import p, q, restore, run, save, w

def tap(k):
    run(3,k)
    run(3)

def check(menu,level,speed,duo,hero):
    restore(menu)
    if not duo:
        tap(16)
    if hero:
        tap(128)
    for _ in range(level//2-1):
        tap(2048)
    tap(8)
    for i in range(1600):
        run(1,8 if i<330 and i%39==8 else 0)
        if w(0xa0)>=12 and w(p)&1:
            break
    run(35)
    if duo:
        run(2,0,4)
        run(2)
    run(8)
    assert w(0xa0e)==level and w(0x1e24)==duo and w(0x1e1e)==0
    direction=128 if speed>0 else 64
    # Double tap to sprint, then hold through the eight-sample filter.
    run(3,direction,direction)
    run(3)
    run(26,direction,direction)
    start=w(0x4e)
    count=8 if speed>0 else 28
    for i in range(count):
        before=w(0x4e)
        run(1,direction,direction)
        for a in (p,q) if duo else (p,):
            assert w(a+12)==speed%65536,(level,duo,hero,i,hex(w(a+12)))
        assert w(0x4e)-before==speed,(level,duo,hero,i,w(0x4e)-before)
    print(hex(level),duo,hero,count,w(0x4e)-start)

run(220)
tap(8)
run(60)
menu=save()
for level,speed in [(2,4),(0x16,-4),(0x1a,-4)]:
    for duo in (0,1):
        for hero in (0,1):
            check(menu,level,speed,duo,hero)
print('PASS camera, both leads, solo and two pads')
