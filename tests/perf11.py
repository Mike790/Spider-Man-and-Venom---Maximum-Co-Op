"""LakeSnes. Run beside perf05.py fixtures with a v0.11 ROM.
Record P2 decisions and drive a physical pad with that sequence.
Snapshot files predate the menu flag, so set it explicitly.
"""
from emu import *
import emu as e
boot(sys.argv[1])
def w(a):return int(e.ram[a])+int(e.ram[a+1])*256
def put(a,v):e.ram[a:a+2]=[v&255,v>>8]
def pad(v):
    return sum((1<<k) for k in range(12) if v&(0x8000>>k))

def replay(src,p1,cpu,keys):
    restore(src)
    put(0x1f3e,1)
    put(0x1e1e,cpu)
    put(0x1e20,0)
    put(0x1e22,0)
    for a in range(0x1f0a8,0x1f0b2,2):put(a,0)
    start=w(0xa0)
    clocks=0
    for i,a in enumerate(p1):
        run(a,0 if cpu else keys[min(i+1,len(keys)-1)],bool(cpu))
        if cpu:
            keys.append(pad(w(0x1f0a8)))
            # Direct cost of the CPU decision and candidate routines.
            for j,(pc,t,*_) in enumerate(e.steps[:-1]):
                if 0xefd600<=pc<0xefda00 or 0xc0e100<=pc<0xc0e800:
                    clocks+=(e.steps[j+1][1]-t)&0xffffffff
    updates=(w(0xa0)-start)&65535
    assert w(0x1e24)==1 and 0<updates<=101
    return updates,clocks
for n,cases in [('load06',[400,500,700,800]),('load0a',[100,200,300,400,500]),('load08',[1400,1500,1600,1700])]:
    total=normal=cycles=0
    for t in cases:
        stem=f'{n}b{t}'
        src=Path(stem+'.state').read_bytes()
        p1=Path(stem+'.keys').read_bytes()[::2]
        keys=[]
        ai,cost=replay(src,p1,1,keys)
        human,_=replay(src,p1,0,keys)
        total+=ai
        normal+=human
        cycles+=cost
        print(n,t,'CPU',ai,'PAD',human,'decision clocks/update',round(cost/ai),flush=True)
    print('TOTAL',n,len(cases)*100,total,normal,round(cycles/total),flush=True)
