"""Venom-first, Standard. Capture trial 8 in 0.3, then replay 17 matched blocks."""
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

import struct
root=Path("street-fixtures")/"venom"
hero,mode,i=1,0,8
digest=hashlib.sha256(data).hexdigest()
print("ROM",digest)
if sys.argv[3]=='capture':
    assert digest.startswith("0fcc5212b3cd3fb3")
    root.mkdir(exist_ok=True,parents=True)
    start(2,hero,mode)
    for t in range(11500):
        if t%500==0:run()
        if crowd()>=3 and w(0x4e)>1050:break
        run(1,play(p,t),play(q,t+2))
    assert t==4180 and w(0x4e)==1408
    packet=bytearray()
    rng=random.Random(i)
    for j in range(1700):
        if j%100==0:(root/f"{j}.sav").write_bytes(save())
        a,b=key(p,t+j+i//6),key(q,t+j+i%5)
        packet+=struct.pack("<HH",a,b)
        run(1,a,b)
    (root/"trial.pads").write_bytes(packet)
packet=(root/"trial.pads").read_bytes()
assert len(packet)==6800
total=0
for j in range(0,1700,100):
    initial=(root/f"{j}.sav").read_bytes()
    regs=initial.split(b'REG:000016:')[1][:16]
    pc=regs[0]<<16|int.from_bytes(regs[14:16],'big')
    # These blocks also include three starts inside unchanged HUD
    # or coordinate code. Their caller and return paths are fixed.
    assert pc in (0xffa7,0xc0a3b4,0xc0a459,0x82c0c3,0x82ad47,0x82ad48) or 0x829512<=pc<=0x82955a
    restore(initial)
    assert w(0x1e26)==w(0x1e34)==0 and w(0x1e24)==1
    start_count=w(0xa0)
    for a,b in struct.iter_unpack('<HH',packet[j*4:j*4+400]):
        run(1,a,b)
    updates=(w(0xa0)-start_count)&65535
    assert 0<updates<=100 and w(0xa0e)==2 and w(0x1e12)==0xc0de
    print("start",j,hex(pc),"updates",updates,"unchanged",100-updates)
    total+=updates
print("TOTAL",total,1700-total)
