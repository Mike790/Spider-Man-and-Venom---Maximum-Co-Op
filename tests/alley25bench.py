"""LakeSnes four-boss stress sample. ROM LOCAL_STATE_PREFIX [--record]."""
from collections import Counter
from pathlib import Path
import sys
import emu as e

def w(a):
    return int(e.ram[a])+256*int(e.ram[a+1])

def wr(a,x):
    e.ram[a:a+2]=[x&255,x>>8]

def enemies():
    return [a for a in range(0xc97,0x161b,116)
            if w(a)&1 and 0x8034<=w(a+4)<0x816c and not 0x807a<=w(a+4)<0x8084]

def step(at,t):
    x=w(at+6)+w(at+10)
    y=w(at+10)
    targets=[a for a in enemies() if w(a+65)<0x8000 and not w(a+2)&0x4000 and not w(a+39)&0x4000]
    if not targets:
        return 129 if t%180<4 else 128
    a=min(targets,key=lambda a:abs(w(a+6)+w(a+10)-x)+2*abs(w(a+10)-y))
    dx=w(a+6)+w(a+10)-x
    dy=w(a+10)-y
    k=(128 if dx>0 else 64) if abs(dx)>42 or bool(w(at)&0x4000)!=(dx<0) else 0
    if abs(dy)>6:
        k|=16 if dy<0 else 32
    if abs(dx)<65 and abs(dy)<20 and t%6<3:
        k|=2
    if (abs(w(at+8)-w(a+8))>36 or t%400<4) and t%90<5:
        k|=1
    return k

def pressure():
    # Reconstruct visible 8-pixel fetches per row of 8/16 OBJ mode.
    rows=[0]*224
    oam=e.oam.tobytes()
    for i in range(128):
        bits=oam[512+i//4]>>(2*(i%4))
        x=oam[4*i]-256*(bits&1)
        y=oam[4*i+1]
        size=16 if bits&2 else 8
        width=sum(-8<x+j<256 for j in range(0,size,8))
        if width:
            for row in range(y,y+size):
                if row%256<224:
                    rows[row%256]+=width
    return sum(r>34 for r in rows),sum(max(0,r-34) for r in rows)

e.boot(sys.argv[1])
record='--record' in sys.argv
total=Counter()
for n in range(12):
    path=Path(sys.argv[2]+str(n))
    e.restore(path.with_suffix('.state').read_bytes())
    tape=path.with_suffix('.keys')
    keys=bytearray(100) if record else tape.read_bytes()
    assert len(keys)==100
    for i in range(100):
        # Delay the scripted assists and keep all six fighters in play.
        wr(0xb16,0xffff)
        for a in [0xb3b,0x1e40]+enemies():
            if w(a+65)<20:
                wr(a+65,48)
        if record:
            keys[i]=step(0xb3b,n*100+i)
        before=w(0xa0)
        out=e.run(keys[i])
        assert w(0xa0e)==8 and sum(0x80a4<=w(a+4)<=0x80c2 for a in enemies())==4
        rows,excess=pressure()
        total.update(stall=int(w(0xa0)==before),full=int(w(0x72)>=128),
                     over=out[4],range_over=out[3],rows=rows,excess=excess)
    if record:
        tape.write_bytes(keys)
print(total)
