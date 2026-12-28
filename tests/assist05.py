"""Boot both hero orders. Inject a forced stage exit and assist inventory only."""
from emu import *
import emu as e

def w(a):return int(e.ram[a])+int(e.ram[a+1])*256
def set16(a,v):e.ram[a:a+2]=[v&255,v>>8&255]

boot(sys.argv[1])
run(n=1511)
run(START,n=4)
run(n=60)
hero=int(sys.argv[2])
if hero:run(R,n=3);run(n=3)
run(START,n=3)
run(n=15)
for i in range(400):run(START if i%24==5 else 0)
run(n=435)
assert w(0x1e24) and w(0x1e16)==hero*2
set16(0xa8c,14)
set16(0xa10,0x4000)
for t in range(2500):
    run(START if t%39==8 else 0)
    if w(0xa0e)==14 and w(0xa10)==0 and w(0x1e24) and w(0xb3b)&1:break
else:raise AssertionError("Times Square entry")
run(n=70)
snap(f'initial{hero}')
start=save()
for n in range(0,18,2):
    restore(start)
    set16(0xb0e,n)
    set16(0xb18+n,2)
    run(n=4)
    orig=bytes(e.ram[0x490:0x4b0])
    assert w(0x1e44)==0x2002-hero*2
    assert orig==bytes(e.pal[0x140:0x160])
    bad=live=conflict=cgram=0
    for t in range(625):
        run(RB if t<6 else 0)
        bad+=orig!=bytes(e.ram[0x490:0x4b0])
        cgram+=orig!=bytes(e.pal[0x140:0x160])
        a=w(0x9c6)
        if 0xc97<=a<0x161b:
            live+=1
            if w(a+31)==0xa00:conflict+=1
        if t in (145,199,260,384,620):snap(f'helper-{hero}-{n}-{t}')
    print(hero,n,live,bad,cgram,conflict,hex(w(0x1f56)),hex(w(0x9c6)),flush=True)
    assert live and not (bad or cgram or conflict) and w(0x9c6)==65535
