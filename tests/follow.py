from emu import *
import emu as e
boot(sys.argv[1])
def w(a):return int(e.ram[a])+256*int(e.ram[a+1])
for n in ('branch0a-0','branch20-64'):
    restore(Path(n+'.state').read_bytes())
    prev=None
    for i in range(4500):
        run(START if n=='branch20-64' and i%39==8 else 0)
        now=tuple(w(a) for a in (0x330,0x1d48,0xa0e,0x1e24,0x9a8,0x1e16,0x1f056))
        if prev!=now: print(n,i,*map(hex,now),flush=True)
        prev=now
        if w(0x1e24) and w(0xa0e) in (14,42,48):break
    run(n=100)
    snap(n+'return')
    assert w(0x1e24)==1 and w(0x9a8)==w(0x1e16) and w(0x1f056)==2-w(0x9a8)
