"""Snes9x power-on regression. Arguments after ROM are first hero and campaign (0/1)."""
import sys
from smoke import start, run, status, word, ram

hero, mode = map(int, sys.argv[3:5])
assert ram and hero in (0, 1) and mode in (0, 1)
print('First hero, All Stages',hero,mode)
start(2,hero,mode)
p,q=0xb3b,0x1e40

def check_pair():
    assert word(0x1e24)==1
    assert word(p+4)==0x2000+2*hero and word(q+4)==0x2002-2*hero

def play(at,t,roof=False):
    def xy(a):return (word(a+6)+word(a+10),word(a+10))
    alley=word(0xa0e)==8
    x,y=xy(at)
    if word(0xa0e)==2 and 1415<x-256<1510 and word(0x4e)>1200 and y<290:return 160
    enemies=[a for a in range(0xc97,0x161b,116) if word(a)&1 and (word(a+4)==0x8048 if roof else word(a+4)>=0x8040) and 0<word(a+65)<0x8000]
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
for t in range(14000):
    if word(0xa0e)!=2:
        print(t,hex(word(0xa0e)),flush=True)
        if word(0xa0e)==4 or word(0x1e12)!=0xc0de:break
    if t%500==0:
        print(t,*[word(i) for i in [0x4e,0xb41,0x1e46,0x990,0x1f03e,0xb7c,0x1e81,0x1e24,0x1e1c,0xa10,0xa0]],flush=True)
        run(snap=f'bot{t}')
    run(1,play(0xb3b,t),play(0x1e40,t+2))
assert word(0xa0e)==4, 'Street was not cleared'
for ready in range(720):
    run()
    if word(0x1e24)==1 and word(0xa0e)==4 and not word(0xa10) and word(0xb60)==40 and word(0x1e65)==40:break
else:raise AssertionError('Climb controls never became active')
print('Climb ready',ready)
check_pair()
# Each tuple is (number of displays, port 1, optional port 2).
# Port 2 uses the same button mask unless a third element is specified.
# This test is timed for the Snes9x revision listed in TESTING.md.
# Same masks on both ports. Give both heroes time to reach each ledge.
route = [
    (8,0),(20,17),(158,144),(48,640),(150,16),
    (26,64),(57,576),(505,16),(22,128),(53,640),
    (325,16),(24,64),(53,576),(342,16),(22,128),
    (54,640),(180,16)
]
for index,step in enumerate(route):
    n,a,*other=step
    b=other[0] if other else a
    run(n,a,b,snap=f'climb-{index}')
    print(index,*(f'{word(i):04x}' for i in [0xa0e,0x4e,0x54,0xb41,0xb43,0xb60,0xb7c,0x1e46,0x1e48,0x1e65,0x1e81,0xa10]))
    if index==9:
        anchors=[word(0xba9),word(0x1eae)]
        print('swing anchors',list(map(hex,anchors)))
        assert all(a in (0x168f,0x16b9,0x16e3) for a in anchors) and anchors[0]!=anchors[1]
if mode:
    assert word(0xa0e)==0x3a
else:
    assert word(0xa0e)==4 and word(0xa10)==0x4000
for stage in ((0x3a,6) if mode else (6,)):
    for frame in range(2400):
        if word(0xa0e)==stage and word(0xa10)==0 and word(0x1e24)==1:break
        run(1,128,128)
    else:raise AssertionError(f'Failed to reach {stage:02x}')
    status(frame)
    check_pair()
    run(1,128,128,snap='arrival-%02x'%stage)
run(105,128,128,snap="rooftop")
status(105)

from smoke import *
w=word
p,q=0xb3b,0x1e40
def save():
    s=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(s,len(s))&1
    return s.raw
def restore(s):
    assert core.retro_unserialize(s,len(s))&1
def report():
    raw=save().split(b'REG:000016:')[1][:16]
    sp=int.from_bytes(raw[8:10],'big')
    return (raw.hex(),bytes(c.string_at(ram+sp+1,16)).hex())

Path("roof04.sav").write_bytes(save())
for t in range(5000):
    if word(0xa10) or word(0xa0e)!=6:break
    run(1,play(p,t,True),play(q,t+2,True),'boss'+str(t) if t%100==0 else None)
status(t)
print('Rooftop exit',hex(word(0xa10)))
assert word(0xa0e)==6 and word(0xa10)==0x4000
for i in range(2200):
    if word(0xa0e)==8 and not word(0xa10) and word(0x1e24)==1:break
    run(1,8 if i%39==8 else 0)
else:raise AssertionError('Alleyway did not load')
status(i)
run(120,128,128,'alley')
status(120)
before=word(p+6),word(q+6)
run(90,64,128,'alley-active')
status(210)
check_pair()
assert word(0xa0e)==8 and word(p+37) and word(q+37)
assert word(p+6)<before[0] and word(q+6)>before[1]
print('Entry HP, lives',word(p+65),word(q+65),word(0x990),word(0x1f03e))
assert all(0 < word(addr) < 0x8000 for addr in (p+65,q+65,0x990,0x1f03e))
print('PASS through Alleyway entrance',hero,mode)
Path("alley04.sav").write_bytes(save())
for t in range(16000):
    if word(0xa10) or word(0xa0e)!=8:break
    if t%1000==0:
        status(t)
        print('hp',word(p+65),word(q+65),word(0x990),word(0x1f03e),hex(word(0x4e)),hex(word(0x1c56)))
    # Stagger the second pad for the Alleyway fight. The Spider-Man
    # Standard run synchronizes punches for the final wave.
    delay=3 if (hero or mode) else (2 if t<9000 else 0)
    run(1,play(p,t),play(q,t+delay),f'alley{t}' if t%1000==0 else None)
print('Alleyway exit',t,hex(word(0xa10)))
status(t)
assert word(0xa10)==0x4000
for i in range(2200):
    if word(0xa0e)==10 and not word(0xa10) and word(0x1e24)==1:break
    run(1,8 if i%39==8 else 0)
else:raise AssertionError('The Hall did not load with two heroes')
run(150,128,128,'hall')
status(i)
check_pair()
for i in range(30):
    run(60,128,128,'hall-action')
    status(i)
    if word(p+37)==0x38 and word(q+37)==0x38:break
else:raise AssertionError('Both heroes did not run in The Hall')
check_pair()
assert word(0xa0e)==10 and not word(0xa10)
print('PASS to The Hall',hero,mode)
