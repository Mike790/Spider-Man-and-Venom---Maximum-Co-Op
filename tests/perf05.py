from emu import *
import emu as e
boot(sys.argv[1])
def w(a):return int(e.ram[a])+int(e.ram[a+1])*256
def set16(a,v):e.ram[a:a+2]=[v&255,v>>8&255]
word=w
p,q=0xb3b,0x1e40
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

def play2(at,t,n):
 if n=='load0a':return boss(at,t,0x804a)
 if n=='load06':return boss(at,t,0x8048)
 return play(at,t)
def boss(at,t,kind):
    roof=True
    def xy(a):return (word(a+6)+word(a+10),word(a+10))
    alley=word(0xa0e)==8
    x,y=xy(at)
    if word(0xa0e)==2 and 1415<x-256<1510 and word(0x4e)>1200 and y<290:return 160
    enemies=[a for a in range(0xc97,0x161b,116) if word(a)&1 and (word(a+4)==kind if roof else word(a+4)>=0x8040) and 0<word(a+65)<0x8000]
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

cases=[('load06',i) for i in (400,500,700,800)]+[('load0a',i) for i in (100,200,300,400,500)]+[('load08',i) for i in (1400,1500,1600,1700)]
for n,i in cases:
    state=Path(f'{n}b{i}.state').read_bytes()
    tape=Path(f'{n}b{i}.keys')
    if '--record' in sys.argv:
        restore(state)
        keys=[]
        for t in range(i,i+100):
            a,b=play2(p,t,n),play2(q,t+2,n)
            keys.extend([a,b])
            run(a,b)
        tape.write_bytes(bytes(keys))
    keys=tape.read_bytes()
    restore(state)
    if "--duo" in sys.argv:
        set16(0x1f3e,1) # Portrait residency for 0.4 captures
        set16(0x1e1e,0) # Old title cursor is now the CPU flag. Use both pads.
    start=w(0xa0)
    assert not w(0x1e26)
    busy=over=tiles=full=slow=0
    for a,b in zip(keys[::2],keys[1::2]):
        f=run(a,b,True)
        over+=f[3];tiles+=f[4];full+=w(0x72)>=128
        clk0=e.steps[0][1]
        wait=next((clk for pc,clk,*_ in e.steps if pc==0x82ad43),None)
        busy+=1 if wait is None else min(1,((wait-clk0)&0xffffffff)/357366)
        slow+=sum(pc==0x82c12c for pc,*_ in e.steps)
    assert 0<((w(0xa0)-start)&65535)<=101 and w(0xa0e)==int(n[4:],16)
    print(n,i,(w(0xa0)-start)&65535,round(busy,1),over,tiles,full,slow,flush=True)
