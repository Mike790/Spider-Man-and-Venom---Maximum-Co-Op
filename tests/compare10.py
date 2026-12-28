"""LakeSnes, compare10.py ORIGINAL_SFC PATCHED_SFC [--cached].
Solo RAM initialized with the mod so either hero can start on Street.
The reference executes the original US ROM during the entire fight.
The local probe serializes cartridge metadata in the first 20 bytes.
"""
from emu import *
import emu as e

original,patched=sys.argv[1:3]
def w(a):return int(e.ram[a])+int(e.ram[a+1])*256
def wr(a,v):e.ram[a:a+2]=[v&255,v>>8]
def start(duo,h):
    boot(patched)
    run(n=1511)
    run(START,n=4)
    run(n=60)
    if not duo:
        run(U,n=3)
        run(n=3)
    if h:
        run(R,n=3)
        run(n=3)
    run(START,n=3)
    run(n=15)
    for i in range(400):run(START if i%24==5 else 0)
    run(n=435)
    run(R,R,n=85)
    run(n=77)
    assert w(0x1e24)==duo and w(0x9a8)==2*h and w(0xd83)==0x80c6
    return save()

def fight(rom,state,duo,side=0):
    boot(rom)
    restore(save()[:20]+state[20:])
    t=0xd7f
    p=0x1e40 if side else 0xb3b
    for a in range(0xc97,0x161b,0x74):
        if a!=t and w(a+4)&0x8000:wr(a,0)
    if duo:wr(0xb41 if side else 0x1e46,0x175)
    wr(p+6,0x1ca)
    wr(t+6,0x1fc)
    wr(t+10,w(p+10))
    wr(t+65,100)
    last=100
    hits=[]
    for i in range(60):
        key=Y if i%6<3 else 0
        run(0 if side else key,key if side else 0)
        if w(t+65)!=last:
            hits.append((i,hex(w(p+24)),last-w(t+65),w(0x1f012 if side else 0x964)))
            last=w(t+65)
    return hits

states={(d,h):Path(f'm{d}{h}.state').read_bytes() if '--cached' in sys.argv else start(d,h)
        for d in range(2) for h in range(2)}
for h in range(2):
    ref=fight(original,states[0,h],0)
    print('Original',h,ref,flush=True)
    assert len(ref)==4
    for d,side in ((0,0),(1,0),(1,1)):
        result=fight(patched,states[d,h^side],d,side)
        print('Patched',h,d,side,result,flush=True)
        assert result==ref
print('PASS native damage, pose, timing and charge progression')
