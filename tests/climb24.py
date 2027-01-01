"""Controller-only Climb HUD regression. CORE ROM VENOM_FIRST [--shots]."""
from smoke import c, core, data, run, sys, word as w
from pause_art import check_pause_art

hero = int(sys.argv[3])
v = core.retro_get_memory_data(3)

def key(k):
    run(3,k)
    run(3)

def shot(name):
    return name if '--shots' in sys.argv else None

def check():
    assert w(0x1e24) and w(0xa0e)==4
    assert w(0x132) in (0x33fa,0x33fb) and w(0x16a) in (0x33fa,0x33fb)
    if v:
        assert c.string_at(v+0x1ea*32,64)==data[0x37d240:0x37d280]
        assert c.string_at(v+0x1fa*32,64)==data[0x37d280:0x37d2c0]

run(220)
key(8)
run(60)
if hero:
    key(128)
key(2048)
key(8)
for i in range(1600):
    run(1,8 if i<330 and i%39==8 else 0)
    if w(0xa0)>=12 and w(0xb3b)&1:
        break
seen = set()
for t in range(620):
    if t<350:
        k = 17 if t%60<3 else 16
    elif t<510:
        k = 17 if (t-350)%60<3 else 144
    elif t<590:
        k = 640 if (t-350)%100<50 else 144
    else:
        # Release and immediately swing back while both lines retract.
        k = 1 if t==590 else 576
    run(1,k,snap=shot('climb24-swing') if t==580 else None)
    check()
    for addr in (0x168f,0x16b9,0x16e3):
        if w(addr)&0x8000:
            top = w(addr+28)
            assert top in (0x220,0x240,0x4e0), (t,addr,top)
            assert w(addr+30)==top+256
            seen.add(addr)
assert len(seen)==3
key(8)
run(48,snap=shot('climb24-pause'))
assert w(0x1f0da)==1 and w(0x302)==0xa200 and w(0x304)==0x2a
assert [w(0x176+i*4) for i in range(5)]==list(range(0x33e0,0x33ea,2))
check_pause_art()
for cpu in (0,1):
    key(4)
    check()
    assert w(0x1e1e)==cpu and w(0x194)==(0x10e2 if cpu else 0xe020)
key(8)
run(62)
check()
assert not w(0x1f0da) and w(0x18e)==0x33ea
print('PASS Climb',hero,'three lines, pause, CPU toggles and resume')
