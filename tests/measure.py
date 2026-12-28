"""Instrumented NTSC display intervals. Provide original and patched SFC paths."""
import emu as e
from emu import *
from statistics import mean

def word(a):return int(e.ram[a])+int(e.ram[a+1])*256
def begin(path,players):
    boot(path)
    run(n=1511)
    run(START,n=4)
    run(n=60)
    if players==1:run(U,n=3);run(n=3)
    run(START,n=3)
    run(n=15)
    for i in range(400):run(START if i%24==5 else 0)
    run(n=435)
    print('stage, state, active',word(0xa0e),word(0xb60),word(0x1e24),flush=True)
    assert word(0xa0e)==2 and word(0xb60)==40
    if players:assert word(0x1e24)==players-1
    s=save()
    for i in range(10):
        run(B,B)
        if word(0xb60)==80 and (players!=2 or word(0x1e65)==80):break
    print('simultaneous B to state 50 hex, calls',i+1,word(0xb60),word(0x1e65))
    restore(s)
    return s

def sample(frames):
    cycles=run()[5]
    times=[];nmi=[];busy=[];vbytes=[];dma=[];objects=[]
    changes=updates=over=tileover=pad1=pad2=0
    for t,(a,b) in enumerate(frames):
        f=run(a,b,True)
        ticks=(f[5]-cycles)&0xffffffff
        cycles=f[5];times.append(ticks)
        over+=f[3];tileover+=f[4]
        dma.append(f[2])
        vbytes.append(sum(v&65535 for pc,addr,v,j in e.bus if addr>>24 and v>>16 in (24,25)))
        objects.append(sum(int(y<224) for y in e.oam[1:512:4]))
        wait=None
        for pc,clk,*_ in e.steps:
            if pc==0x82a814:start=clk
            if pc==0x82a920:nmi.append((clk-start)&0xffffffff)
            if pc==0x82a8fb:pad1+=1
            if pc==0x82a90d:pad2+=1
            if pc==0x818193:updates+=1
            if pc==0x82ad43 and wait is None:wait=clk
        busy.append(1 if wait is None else ((wait-e.steps[0][1])&0xffffffff)/ticks)
        if t and last!=word(0xb55):changes+=1
        last=word(0xb55)
    print('n,updates,pose changes, polls',len(times),updates,changes,pad1,pad2,
          'mean cycles,prewait %,NMI mean/max us',round(mean(times)),round(100*mean(busy),1),
          round(mean(nmi)/21.47727),round(max(nmi)/21.47727),
          'DMA,VRAM,objects avg/max',[(round(mean(z)),max(z)) for z in [dma,vbytes,objects]],
          'range,time',over,tileover,flush=True)
if __name__=='__main__':
    for n in (0,1,2):
        s=begin(sys.argv[1 if n==0 else 2],n)
        if n==2:Path("entry.state").write_bytes(s)
        sample([(0,0)]*90)
        run(R,R if n==2 else 0,n=72)
        sample([(Y if i%8<3 else 0,Y if n==2 and (i+3)%8<3 else 0) for i in range(300)])
        restore(s)
        run(R,R if n==2 else 0,n=134)
        sample([(Y if i%8<3 else 0,Y if n==2 and (i+3)%8<3 else 0) for i in range(300)])
        snap('crowd'+str(n))
