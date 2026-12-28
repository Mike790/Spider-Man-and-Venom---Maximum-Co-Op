"""Stock Snes9x stress replay. Use the Python and core versions in TESTING.md."""
from smoke import *
import random

w=word
p,q=0xb3b,0x1e40
def save():
    b=c.create_string_buffer(core.retro_serialize_size())
    assert core.retro_serialize(b,len(b)) & 1
    return b.raw

def restore(b):
    assert core.retro_unserialize(b,len(b)) & 1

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

def crowd():
    return sum(1 for a in range(0xc97,0x161b,116)
               if w(a)&1 and w(a+4)>=0x8040 and 0<w(a+65)<0x8000)

def key(a,k):
    mask=play(a,k)
    if i%6==0:return mask
    if i%6==1:return mask|(2 if k%7<3 else 0)
    if i%6==2:return (mask&~2)|((256 if k%80<10 else 2) if k%6<3 else 0)
    if i%6==3:return mask|(1 if k%55<4 else 0)
    if i%6==4:return mask|(512 if k%80<18 else 0)
    return mask|(rng.choice([1,2,256,512]) if rng.random()<0.08 else 0)

hero,mode,trials=map(int,sys.argv[3:6])
assert ram and hero in (0,1) and mode in (0,1)
cpu='--cpu' in sys.argv
start(2,hero,mode,cpu=cpu)
if cpu:assert w(0x1e1e)==1
for t in range(11500):
    if t%500==0:run()
    if crowd()>=3 and w(0x4e)>1050:break
    run(1,play(p,t),0 if cpu else play(q,t+2))
else:raise AssertionError('Street crowd not reached')
print('ROM',hashlib.sha256(data).hexdigest(),'hero',hero,'mode',mode,'step',t,'camera',w(0x4e))
s=save()
total=lost=locks=worst=heavy=heavy_lost=hits=multi=0
for i in range(trials):
    restore(s)
    rng=random.Random(i)
    stop=lag=peak=window=0
    for j in range(1700):
        before=w(0xa0)
        u,v=key(p,t+j+i//6),0 if cpu else key(q,t+j+i%5)
        live=[(a,w(a+65)) for a in range(0xc97,0x161b,116)
              if w(a)&1 and w(a+4)>=0x8040 and 0<w(a+65)<0x8000]
        run(1,u,v)
        paused=w(0xa0)==before
        lag+=paused
        window+=paused
        if j%100==99:
            peak=max(peak,window)
            window=0
        if len(live)>=3:
            heavy+=1
            heavy_lost+=paused
        damage=sum(1 for a,hp in live if w(a)&1 and w(a+65)<hp)
        hits+=damage
        multi+=damage>=2
        stop=stop+1 if paused else 0
        worst=max(worst,stop)
        if w(0xa10) in (0x4000,0x8000):break
        if stop>12 or w(0x1e12)!=0xc0de or w(0xa0e)!=2:
            print('LOCK',i,j,hex(w(0xa0)),hex(w(0x1e26)),hex(w(0x1e34)),flush=True)
            locks+=1
            break
    total+=j+1
    lost+=lag
    print('trial',i,'displays',j+1,'unchanged',lag,'peak100',peak,flush=True)
print('SUMMARY',hero,mode,trials,total,lost,heavy,heavy_lost,worst,hits,multi,locks,flush=True)
assert not locks
